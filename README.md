# Industrial AI Troubleshooting Assistant

ReDI ML & AI final project — Fall 2026  
Ahmed Bayoumi Alsheikh (solo)

This portfolio edition preserves the final course implementation and evaluation evidence while omitting bulky intermediate experiment archives and the original slide deck.

An offline, read-only prototype that investigates CNC measuring-probe faults from recorded controller events. It extracts signal evidence, predicts a suspected fault and can generate a structured troubleshooting report using a local language model. The report supports engineering investigation; it does not confirm a physical root cause or control a machine.

## Problem and approach

The same alarm can be associated with different faults. Movement direction, source and target feedback, and the sequence of recorded events provide diagnostic context. The project compares deterministic rules, direct LLM inference and two tool-calling approaches using the causRCA probe subset and its expert knowledge graph. No model is trained or fine-tuned.

| Mode | Diagnostic decision | Information access |
|---|---|---|
| `baseline` | Python rules | Extracted observations |
| `llm` | LLM | Evidence, expert graph and reference table in the prompt |
| `agent` | LLM | Two read-only tools and reference table |
| `hybrid` | Python rules; LLM explains | Three read-only tools, including rule hypothesis |

All modes share the same evidence extraction. The hybrid rejects an answer that disagrees with the rule-based hypothesis. It is not an independent LLM classifier.

## Setup and demo

Install Python and [uv](https://docs.astral.sh/uv/), then run from the repository root:

```powershell
uv sync --locked
uv run python main.py
uv run python test_learning.py
```

The sample CSV and expert graph are included. For AI modes, load Qwen3 4B Instruct 2507 in LM Studio and start the OpenAI-compatible local server at `http://127.0.0.1:1234/v1`. Verify the loaded model identifier:

```powershell
(Invoke-RestMethod http://127.0.0.1:1234/v1/models).data
$MODEL = 'qwen/qwen3-4b-2507'
uv run python main.py --mode llm --model "$MODEL"
uv run python main.py --mode agent --model "$MODEL"
uv run python main.py --mode hybrid --model "$MODEL"
```

Pass a CSV path as the first positional argument to inspect another recording; optionally use `--graph` to specify another GML path. The default sample requires no argument. `requirements.txt` provides the same direct dependency minimums for an alternative pip environment, not the exact locked environment. Prefer the locked uv setup.

## Data and evaluation

Source: [causRCA v1.0.0](https://doi.org/10.5281/zenodo.15876410), Fraunhofer IWU. The selected digital-twin probe subset contains 34 fault logs in six experiments: 12 work-position sensor, 14 initial-position sensor and 8 stuck cases. The original experiment-level split contains 17 development and 17 test recordings. After analysis of the original test failures, the revised rules were informed by those patterns; **the final results are retrospective, not independent holdout performance**.

Download and extract the upstream dataset and locate `dig_twin/exp_probe`. Place that directory at `data/dataset` or pass its actual path. The full data and per-record scored labels are not included in the repository. See [data/SOURCE.md](data/SOURCE.md).

```powershell
$DATA = 'data/dataset'
$MODEL = 'qwen/qwen3-4b-2507'
uv run python evaluate.py "$DATA" --mode baseline --run-name reproduction
uv run python evaluate.py "$DATA" --mode llm --model "$MODEL" --run-name reproduction
uv run python evaluate.py "$DATA" --mode agent --model "$MODEL" --run-name reproduction
uv run python evaluate.py "$DATA" --mode hybrid --model "$MODEL" --run-name reproduction
```

Use a new run name for each repeated evaluation; the evaluator will not overwrite an existing mode directory. `--one-per-experiment` selects six recordings; `--split development` or `--split test` selects a historical group. Predictions and individual JSON reports are saved progressively; labels are read for scoring after prediction. See [results/README.md](results/README.md).

## Final recorded results — 8 December 2026

| Mode | Correct | Accuracy | Valid responses | Mean runtime | Required tools complete |
|---|---:|---:|---:|---:|---:|
| Baseline | 34/34 | 100% | 34/34 | 6.55 ms | N/A |
| Direct LLM | 30/34 | 88.24% | 34/34 | 57.92 s | N/A |
| Independent Agent | 27/34 | 79.41% | 34/34 | 77.34 s | 34/34 |
| Hybrid | 34/34 | 100% | 34/34 | 87.19 s | 34/34 |

Model: Qwen3 4B Instruct 2507, temperature 0, maximum 1024 output tokens, six API requests at most. Results are from the author's local LM Studio run `final_verified`. Runtime depends on hardware and server configuration. Eight separate normal-operation checks returned `no_alarm` / `unknown`; this is not comprehensive normal-data validation.

Direct LLM accuracy improved from 8/34 with abbreviated instructions to 30/34 after restoring explicit field names and all eight decision rows. Tool access did not outperform direct inference in the final run. Hybrid classification matched the deterministic baseline; its added value is report generation, not independent improvement in classification.

## Example and limitations

[Hybrid report for exp_1/run_1](results/runs/final_verified/all/hybrid/recording_01.json): work-position feedback became true at 117.332 s, became false at 122.248 s and alarm 701124 appeared at 125.364 s. The rule hypothesis is `work_sensor`. These are recorded feedback states, not proof of actual position. The model's report overstates physical arrival in this example. Existing event IDs and a valid response schema do not prove factual correctness or safe recommendations. Comprehensive independent report-quality review and a fresh experiment holdout remain future work.

## Repository structure

- `main.py`, `diagnosis.py`, `ai.py`: runtime, shared evidence and AI modes.
- `evaluate.py`, `test_learning.py`: recorded evaluation and seven offline check groups (no API-loop test).
- `notebooks/`: EDA and graph exploration.
- `data/`: sample, graph, original manifest, historical development metadata and attribution.
- `docs/`: [technical documentation](docs/Technical_Documentation.md), [Software_Architecture](docs/Software_Architecture.pdf).
- `experiments/`: [selected historical summaries and error analysis](experiments/README.md); raw intermediate archives are retained separately.
- `results/`: final evaluation reports and aggregate results.
- [PLAN.md](PLAN.md): original submitted plan, unchanged; [REVISION.md](REVISION.md): implementation history and plan versus actual outcome.

No live machine integration, UI, training or confirmed repair procedure is implemented. Any physical inspection must follow site safety procedures. Dataset attribution and licensing are documented in `data/`. AI tools assisted implementation and documentation; the author ran the recorded local evaluation and is responsible for reviewing the submission.
