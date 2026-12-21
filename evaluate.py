"""Run the fixed experiment split and save predictions before reading labels."""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from main import diagnose, load_knowledge, MODEL

ROOT = Path(__file__).resolve().parent


def actual_fault(description):
    name = description['diagnoses'][0]['name'].lower()
    if 'workpos sensor' in name:
        return 'work_sensor'
    if 'initpos sensor' in name:
        return 'init_sensor'
    if 'stuck' in name:
        return 'stuck'
    raise ValueError('Unexpected label: ' + name)


def evaluate(dataset, mode, split, model, run_name=None, one_per_experiment=False):
    # Use the original experiment-level manifest, not an arbitrary new split.
    manifest = pd.read_csv(ROOT / 'data/split_manifest.csv')
    if split != 'all':
        manifest = manifest[manifest['split'] == split]
    if one_per_experiment:
        manifest = manifest.drop_duplicates('experiment')
    if manifest.empty:
        raise ValueError('No recordings selected')
    records = manifest.to_dict('records')
    knowledge = load_knowledge(dataset / 'probe_expert_graph.gml')
    for record in records:
        path = dataset / record['file'].replace('\\', '/')
        if not path.is_file():
            raise FileNotFoundError(path)
        description_path = path.parent.parent / f"{record['experiment']}_description.json"
        if not description_path.is_file():
            raise FileNotFoundError(description_path)

    # Separate run directories avoid overwriting earlier evidence and metrics.
    if run_name is None:
        run_name = datetime.now(timezone.utc).strftime('run_%Y%m%d_%H%M%S_%f')
    if not run_name or not all(c.isalnum() or c in '-_' for c in run_name):
        raise ValueError('Use letters, numbers, hyphens or underscores for run-name')
    output = ROOT / 'results/runs' / run_name / split / mode
    output.mkdir(parents=True, exist_ok=False)
    settings = {'mode': mode, 'split': split, 'model_requested': model if mode != 'baseline' else None,
                'one_per_experiment': one_per_experiment, 'recordings_selected': len(records),
                'note': 'Retrospective evaluation on known experiments.'}
    if mode != 'baseline':
        settings.update(temperature=0, max_tokens=1024, request_limit=6)
    (output / 'settings.json').write_text(json.dumps(settings, indent=2), encoding='utf-8')

    required = []
    if mode in ['agent', 'hybrid']:
        required = ['analyze_log', 'get_technical_knowledge']
    if mode == 'hybrid':
        required.append('evaluate_fault_patterns')
    rows = []
    for i, record in enumerate(records, start=1):
        path = dataset / record['file'].replace('\\', '/')
        start = time.perf_counter()
        report = diagnose(path, knowledge, mode, model)
        elapsed = time.perf_counter() - start
        trace = report.get('tool_trace', [])
        report_name = f'recording_{i:02d}.json'
        (output / report_name).write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
        rows.append({'experiment': record['experiment'], 'file': record['file'].replace('\\', '/'),
                     'split': record['split'], 'predicted': report['predicted_fault'], 'status': report['status'],
                     'seconds': round(elapsed, 4), 'tool_calls': len(trace),
                     'tools_complete': all(name in trace for name in required) if required else None,
                     'report': report_name})
        # Save after each recording so completed predictions survive interruption.
        pd.DataFrame(rows).to_csv(output / 'predictions.csv', index=False)
        print(f"[{i}/{len(records)}] {path.name}: {report['status']} / {report['predicted_fault']}", flush=True)

    # Read labels only after all predictions and raw reports have been saved.
    for row in rows:
        experiment = row['experiment']
        description = json.loads((dataset / experiment / f'{experiment}_description.json').read_text(encoding='utf-8'))
        row['actual'] = actual_fault(description)
        row['correct'] = row['status'] == 'ok' and row['predicted'] == row['actual']
    df = pd.DataFrame(rows)
    df.to_csv(output / 'scored_local.csv', index=False)
    summary = dict(settings)
    summary.update(recordings=len(df), correct=int(df['correct'].sum()),
                   accuracy=float(df['correct'].mean()), valid_rate=float((df['status'] == 'ok').mean()),
                   mean_seconds=float(df['seconds'].mean()))
    if required:
        summary['tools_complete_count'] = int(df['tools_complete'].sum())
    (output / 'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False), encoding='utf-8')
    print(df.to_string(index=False))
    print(f"Correct: {summary['correct']}/{len(df)}; accuracy: {summary['accuracy']:.1%}")
    print(f"Valid responses: {summary['valid_rate']:.1%}")
    print(f'Saved results: {output.relative_to(ROOT)}')
    return df


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('dataset', type=Path)
    parser.add_argument('--mode', choices=['baseline', 'llm', 'agent', 'hybrid'], default='baseline')
    parser.add_argument('--split', choices=['all', 'development', 'test'], default='all')
    parser.add_argument('--model', default=MODEL)
    parser.add_argument('--run-name', help='Unique run name; generated if omitted')
    parser.add_argument('--one-per-experiment', action='store_true')
    args = parser.parse_args()
    evaluate(args.dataset, args.mode, args.split, args.model, args.run_name, args.one_per_experiment)
