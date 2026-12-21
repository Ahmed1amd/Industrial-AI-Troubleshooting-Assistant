"""Read a probe log, extract observations, and apply deterministic rules."""
import pandas as pd
import networkx as nx

COMMANDS = ['MPA_toWorkPos', 'MPA_toInitPos']
SENSORS = ['MPA_WorkPos', 'MPA_InitPos']
ALARMS = ['MPA_A_701124', 'MPA_A_701125']
FAULTS = ['work_sensor', 'init_sensor', 'stuck', 'unknown']


def load_log(path):
    df = pd.read_csv(path, dtype={'node': str, 'value': str, 'type': str})
    df = df[['time_s', 'node', 'value', 'type']]
    df['time_s'] = pd.to_numeric(df['time_s'], errors='raise')
    if df.isna().any().any() or df['time_s'].isin([float('inf'), -float('inf')]).any():
        raise ValueError('Missing or invalid log values')
    return df.sort_values('time_s', kind='stable')


def load_knowledge(path):
    graph = nx.read_gml(path)
    nodes = []
    edges = []
    for name, attributes in graph.nodes(data=True):
        nodes.append({'name': name, 'description': attributes.get('comment', ''),
                      'io': attributes.get('io', '')})
    for source, target, attributes in graph.edges(data=True):
        edges.append({'source': source, 'target': target,
                      'description': attributes.get('comment', '')})
    return {'nodes': nodes, 'edges': edges}


def snapshot(events):
    states = {}
    for event in events.to_dict('records'):
        states[event['node']] = event['value']
    return states


def extract_evidence(df, knowledge, pre_seconds=2.0):
    # Keep only signals described in the expert graph.
    names = [node['name'] for node in knowledge['nodes']]
    events = df[df['node'].isin(names)]
    alarms = events[(events['node'].isin(ALARMS)) &
                    (events['type'] == 'Alarm') & (events['value'] == 'True')]
    if alarms.empty:
        return {'status': 'no_alarm'}
    alarm = alarms.iloc[0]
    alarm_time = float(alarm['time_s'])
    history = events[events['time_s'] <= alarm_time]
    states = snapshot(history)
    evidence = {'status': 'ok', 'alarm_code': alarm['node'],
                'alarm_time': alarm_time, 'states_at_alarm': states}
    commands = history[history['node'].isin(COMMANDS) & (history['value'] == 'True')]
    if commands.empty:
        evidence['status'] = 'no_movement_command'
        return evidence
    if any(states.get(name) not in ['True', 'False'] for name in COMMANDS + SENSORS):
        evidence['status'] = 'insufficient_data'
        return evidence
    command = commands.iloc[-1]
    if states[COMMANDS[0]] == states[COMMANDS[1]] or states[command['node']] != 'True':
        evidence['status'] = 'ambiguous_command'
        return evidence
    command_time = float(command['time_s'])
    # Snapshot all history; limit only the displayed timeline to the window.
    before = snapshot(history[history['time_s'] < command_time])
    timeline = history[history['time_s'] >= command_time - pre_seconds]
    timeline = timeline[['time_s', 'node', 'value']].to_dict('records')
    for i, event in enumerate(timeline, start=1):
        event['id'] = f'E{i:02d}'
    if command['node'] == COMMANDS[0]:
        source, target = SENSORS[1], SENSORS[0]
    else:
        source, target = SENSORS[0], SENSORS[1]
    evidence.update({'command_time': command_time, 'movement_command': command['node'],
                     'states_before_command': before, 'event_timeline': timeline,
                     'movement_timing': movement_timing(timeline, before, states,
                         source, target, command_time, alarm_time)})
    return evidence


def movement_timing(timeline, before, states, source, target, command_time, alarm_time):
    # Count actual recorded transitions, not repeated values.
    previous = before.copy()
    source_off = target_on = target_loss = None
    for event in timeline:
        if event['time_s'] < command_time:
            continue
        name, value, time = event['node'], event['value'], event['time_s']
        if name == source and previous.get(name) == 'True' and value == 'False' and source_off is None:
            source_off = time
        if name == target and previous.get(name) == 'False' and value == 'True' and target_on is None:
            target_on = time
        if name == target and previous.get(name) == 'True' and value == 'False' and target_loss is None:
            target_loss = time
        previous[name] = value
    timing = {'source_signal': source, 'target_signal': target,
              'source_state_at_alarm': states[source], 'target_state_at_alarm': states[target],
              'command_to_alarm_s': round(alarm_time - command_time, 3)}
    for name, time in [('command_to_source_off_s', source_off),
                       ('command_to_target_on_s', target_on), ('command_to_target_loss_s', target_loss)]:
        timing[name] = None if time is None else round(time - command_time, 3)
    timing['target_on_to_loss_s'] = None
    if target_on is not None and target_loss is not None and target_loss >= target_on:
        timing['target_on_to_loss_s'] = round(target_loss - target_on, 3)
    timing['target_loss_to_alarm_s'] = None if target_loss is None else round(alarm_time - target_loss, 3)
    return timing


def predict_fault(evidence):
    if evidence['status'] != 'ok':
        return 'unknown'
    # Apply the rule table to the source/target feedback at the alarm.
    timing = evidence['movement_timing']
    source = timing['source_state_at_alarm']
    target = timing['target_state_at_alarm']
    if timing['target_signal'] == 'MPA_WorkPos':
        source_sensor, target_sensor = 'init_sensor', 'work_sensor'
    else:
        source_sensor, target_sensor = 'work_sensor', 'init_sensor'
    if source == 'False' and target == 'False':
        return target_sensor
    if source == 'True' and target == 'False':
        return 'stuck'
    if source == 'True' and target == 'True':
        return source_sensor
    return 'unknown'
