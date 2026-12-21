import argparse
import json
from pathlib import Path
from diagnosis import load_log, load_knowledge, extract_evidence, predict_fault
from ai import run_ai, MODEL

ROOT = Path(__file__).resolve().parent


def diagnose(path, knowledge, mode='baseline', model=MODEL):
    # All four modes share the same recorded observations.
    evidence = extract_evidence(load_log(path), knowledge)
    if mode == 'baseline':
        report = {'status': evidence['status'], 'predicted_fault': predict_fault(evidence)}
    else:
        report = run_ai(evidence, knowledge, mode, model)
    report['observations'] = evidence
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('log', nargs='?', default=ROOT / 'data/sample.csv', type=Path)
    parser.add_argument('--graph', default=ROOT / 'data/probe_expert_graph.gml', type=Path)
    parser.add_argument('--mode', choices=['baseline', 'llm', 'agent', 'hybrid'], default='baseline')
    parser.add_argument('--model', default=MODEL)
    args = parser.parse_args()
    print(json.dumps(diagnose(args.log, load_knowledge(args.graph), args.mode, args.model), indent=2, allow_nan=False))
