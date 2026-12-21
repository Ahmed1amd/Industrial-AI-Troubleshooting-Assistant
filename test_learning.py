"""Small offline tests using familiar assert statements. No LLM is simulated."""
import json
from pathlib import Path
import pandas as pd
from diagnosis import load_log, load_knowledge, extract_evidence, predict_fault
from ai import parse_answer, run_ai

ROOT = Path(__file__).resolve().parent
knowledge = load_knowledge(ROOT / 'data/probe_expert_graph.gml')
df = load_log(ROOT / 'data/sample.csv')
evidence = extract_evidence(df, knowledge)
assert evidence['status'] == 'ok'
assert predict_fault(evidence) == 'work_sensor'
assert evidence['alarm_time'] == 125.364
assert evidence['movement_timing']['command_to_alarm_s'] == 9.060
assert all(event['time_s'] <= evidence['alarm_time'] for event in evidence['event_timeline'])
assert 'predicted_fault' not in evidence
json.dumps(evidence, allow_nan=False)
print('PASS: sample evidence and baseline')

missing = extract_evidence(df[df['type'] != 'Alarm'], knowledge)
assert missing['status'] == 'no_alarm'
assert predict_fault(missing) == 'unknown'
assert run_ai(missing, knowledge, 'hybrid')['status'] == 'insufficient_data'
print('PASS: missing alarm, no model request')

row = df.iloc[0].copy()
row['time_s'] = evidence['alarm_time'] - 0.001
row['node'], row['value'], row['type'] = 'MPA_toInitPos', 'True', 'Binary'
conflict = pd.concat([df, row.to_frame().T], ignore_index=True).sort_values('time_s', kind='stable')
assert extract_evidence(conflict, knowledge)['status'] == 'ambiguous_command'
print('PASS: conflicting commands')

incomplete = df[df['node'] != 'MPA_InitPos']
assert extract_evidence(incomplete, knowledge)['status'] == 'insufficient_data'
print('PASS: missing sensor')

# Test all 8 rows of the diagnostic table, without a model.
for target, source_value, target_value, expected in [
    ('MPA_WorkPos', 'False', 'False', 'work_sensor'),
    ('MPA_InitPos', 'False', 'False', 'init_sensor'),
    ('MPA_WorkPos', 'True', 'False', 'stuck'),
    ('MPA_InitPos', 'True', 'False', 'stuck'),
    ('MPA_WorkPos', 'True', 'True', 'init_sensor'),
    ('MPA_InitPos', 'True', 'True', 'work_sensor'),
    ('MPA_WorkPos', 'False', 'True', 'unknown'),
    ('MPA_InitPos', 'False', 'True', 'unknown')]:
    case = {'status': 'ok', 'movement_timing': {'target_signal': target,
            'source_state_at_alarm': source_value, 'target_state_at_alarm': target_value}}
    assert predict_fault(case) == expected
print('PASS: all eight rule rows')

answer = {'predicted_fault': 'work_sensor', 'explanation': 'Example only.',
          'evidence': [evidence['event_timeline'][0]['id']],
          'recommended_checks': ['Review log.'], 'uncertainty': 'Not confirmed.'}
assert parse_answer(json.dumps(answer), evidence) == answer
print('PASS: valid JSON answer')

wrong = answer.copy()
wrong['evidence'] = ['E99999']
try:
    parse_answer(json.dumps(wrong), evidence)
except ValueError:
    print('PASS: invented evidence rejected')
else:
    raise AssertionError('Invalid response accepted')

print('Offline checks finished. No actual LLM or API loop was tested.')
