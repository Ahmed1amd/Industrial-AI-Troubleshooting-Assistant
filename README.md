
# Industrial AI Troubleshooting Assistant

Final project – Machine Learning & AI  
ReDI School of Digital Integration | Fall 2026  
Ahmed Bayoumi Alsheikh

## About the project

I developed this project to explore how AI can support industrial troubleshooting by combining my experience in industrial automation with software engineering and artificial intelligence.

The project focuses on CNC measuring-probe faults using recorded industrial controller events. It analyzes machine logs, extracts relevant signal information, identifies possible faults, and generates structured troubleshooting reports using a local LLM.

The assistant processes recorded machine data and uses a locally hosted LLM.

## Problem and approach

The same machine alarm can be caused by different faults. Instead of relying only on the alarm message, the assistant also considers movement direction, sensor feedback, signal states, and the sequence of events.

I implemented and compared four different approaches:

| Mode | Diagnostic decision | Information access |
|---|---|---|
| Baseline | Python rules | Extracted observations |
| Direct LLM | LLM | Evidence, expert graph and reference table in the prompt |
| AI Agent | LLM | Two read-only tools and reference table |
| Hybrid Agent | Python rules + LLM explanation | Three read-only tools, including the rule-based hypothesis |

All four approaches use the same evidence extraction pipeline.

In the hybrid approach, Python rules determine the suspected fault, while the LLM generates a troubleshooting report and explains the result.

No model training or fine-tuning was performed.

## Technologies

- Python
- Large Language Models (LLMs)
- AI Agents and Tool Calling
- Knowledge Graphs
- Rule-based Fault Diagnosis
- LM Studio
- Qwen3 4B Instruct 2507
- Pandas
- NetworkX
- Jupyter Notebook
- Git and GitHub

## Software architecture

The project consists of five main Python files:

| File | Purpose |
|---|---|
| `main.py` | Main entry point and mode selection |
| `diagnosis.py` | Data loading, evidence extraction and rule-based diagnosis |
| `ai.py` | LLM integration, agent tools and response validation |
| `evaluate.py` | Evaluation and comparison of the four approaches |
| `test_learning.py` | Offline tests and validation checks |

More details are available in the [Software Architecture](docs/Software_Architecture.pdf) and [Technical Documentation](docs/Technical_Documentation.md).

## Setup and demo

Install Python and [uv](https://docs.astral.sh/uv/), then run the following commands from the repository root:

```powershell
uv sync --locked
uv run python main.py
uv run python test_learning.py
```

A sample CSV file and the expert knowledge graph are included in the repository.

### Running the AI modes

Install LM Studio, load Qwen3 4B Instruct 2507, and start the local OpenAI-compatible server:

```text
http://127.0.0.1:1234/v1
```

Check the loaded model identifier:

```powershell
(Invoke-RestMethod http://127.0.0.1:1234/v1/models).data
```

Run the different AI modes:

```powershell
$MODEL = 'qwen/qwen3-4b-2507'

uv run python main.py --mode llm --model "$MODEL"
uv run python main.py --mode agent --model "$MODEL"
uv run python main.py --mode hybrid --model "$MODEL"
```

To investigate another recording, pass its CSV path as the first positional argument. A different knowledge graph can also be specified using `--graph`.

The repository includes `requirements.txt` as an alternative for pip users, but the locked uv environment is recommended for reproducibility.

## Dataset

I used the publicly available [causRCA v1.0.0 dataset](https://doi.org/10.5281/zenodo.15876410) from Fraunhofer IWU.

The selected CNC measuring-probe subset includes 34 fault recordings from six experiments:

| Fault type | Recordings |
|---|---:|
| Work-position sensor | 12 |
| Initial-position sensor | 14 |
| Stuck movement | 8 |
| Total | 34 |

The original experiment-level split consisted of 17 development recordings and 17 test recordings.

The rules were later improved based on the observed test failures. Therefore, the final evaluation is retrospective and should not be considered independent holdout performance.

The complete dataset is not included in this repository. See [Dataset Source](data/SOURCE.md) for download instructions, attribution and licensing.

## Evaluation

Download the original dataset and locate the `dig_twin/exp_probe` directory.

Place it at `data/dataset`, or specify its actual path when running the evaluation.

```powershell
$DATA = 'data/dataset'
$MODEL = 'qwen/qwen3-4b-2507'

uv run python evaluate.py "$DATA" --mode baseline --run-name reproduction

uv run python evaluate.py "$DATA" --mode llm --model "$MODEL" --run-name reproduction

uv run python evaluate.py "$DATA" --mode agent --model "$MODEL" --run-name reproduction

uv run python evaluate.py "$DATA" --mode hybrid --model "$MODEL" --run-name reproduction
```

Use a new run name when repeating an evaluation to avoid overwriting existing results.

Additional options:

- `--one-per-experiment`: evaluates one recording from each experiment.
- `--split development`: evaluates the original development group.
- `--split test`: evaluates the original test group.

Predictions and JSON reports are saved during evaluation. Reference labels are read afterward for scoring.

## Results

Final recorded evaluation – December 8, 2026.

| Approach | Correct | Accuracy | Mean runtime |
|---|---:|---:|---:|
| Baseline | 34/34 | 100% | 6.55 ms |
| Direct LLM | 30/34 | 88.24% | 57.92 s |
| Independent Agent | 27/34 | 79.41% | 77.34 s |
| Hybrid Agent | 34/34 | 100% | 87.19 s |

All four approaches returned valid responses for the 34 recordings. Both agent approaches completed their required tool calls.

Model configuration:

- Model: Qwen3 4B Instruct 2507
- Temperature: 0
- Maximum output tokens: 1024
- Maximum API requests: 6

The results were recorded locally using LM Studio. Inference time depends on the available hardware and server configuration.

Eight additional normal-operation recordings returned `no_alarm` / `unknown`. These checks are not a comprehensive validation of normal operation.

The detailed results and individual diagnostic reports are available in the [results directory](results/).

## What I learned

One of the most interesting findings was that adding an AI agent did not automatically improve diagnostic accuracy.

The direct LLM initially identified only 8 out of 34 faults with abbreviated instructions. After restoring explicit field names and all eight decision rules in the prompt, it correctly identified 30 out of 34 faults.

The hybrid approach achieved the same classification accuracy as the rule-based baseline.

In this case, the main benefit of the LLM was generating explanations and structured reports rather than improving fault classification.

This project helped me better understand the importance of combining engineering knowledge, structured data, prompt design and AI when working on industrial problems.

## Example diagnostic report

An example of a generated report is available here:

[Hybrid diagnostic report – Recording 01](results/runs/final_verified/all/hybrid/recording_01.json)

In this recording:

- Work-position feedback became true at 117.332 s.
- The feedback became false at 122.248 s.
- Alarm 701124 appeared at 125.364 s.
- The rule-based diagnosis identified a suspected work-position sensor fault (`work_sensor`).

The recorded feedback describes the controller's signal states, not necessarily the actual physical position of the probe. The generated report overstates physical arrival in this example, which shows why AI-generated reports still require engineering review.

## Repository structure

```text
Industrial-AI-Troubleshooting-Assistant/
│
├── main.py
├── diagnosis.py
├── ai.py
├── evaluate.py
├── test_learning.py
├── pyproject.toml
├── requirements.txt
├── uv.lock
│
├── data/
├── docs/
├── experiments/
├── notebooks/
├── results/
│
├── PLAN.md
├── REVISION.md
└── README.md
```

Additional documentation:

- [Original Project Plan](PLAN.md)
- [Project Development and Revisions](REVISION.md)
- [Experiments and Error Analysis](experiments/README.md)
- [Evaluation Results](results/README.md)

## Limitations and future work

This project is a prototype for supporting industrial fault investigation.

Possible next steps include:

- Evaluating on previously unseen fault recordings.
- Testing more normal-operation scenarios.
- Reviewing the factual accuracy of generated reports.
- Extending the approach to other industrial systems.
- Exploring integration with industrial diagnostic tools.

The assistant does not confirm physical root causes, control machinery or provide validated repair procedures. Physical troubleshooting must follow the relevant site safety procedures.
