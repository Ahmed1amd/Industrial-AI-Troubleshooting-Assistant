# Technical documentation — simplified revision

## 1. Purpose and boundaries
Offline troubleshooting of CNC probe fault logs using a deterministic rule engine and local language model. Input is a CSV and GML expert graph; output is a JSON report. No connection to a machine, no control, no training or vector retrieval. The graph supplies technical context, not a learned causal model.

## 2. Data and signals
The causRCA probe subset contains 34 HIL fault recordings across six experiments. The real controller is connected to a simulation. Four fields: time_s (numeric), node, value, type (strings). Boolean values are strings `True` and `False`. The expert GML contains 11 nodes and 15 edges. `MPA_toWorkPos` and `MPA_toInitPos` are commands; `MPA_WorkPos` and `MPA_InitPos` are feedback, not proof of actual position. Alarm 701124 means an end position was not reached in time; 701125 means both feedback signals indicate true. Cover signals and probe inactivity provide context. OPC UA publication timestamps need not equal physical transition times.

## 3. Runtime call map
`main.py` parses arguments, calls `load_knowledge`, then `diagnose(path, knowledge, mode, model)`. `diagnose` calls `load_log` then `extract_evidence`. Baseline calls `predict_fault`; all other modes call `run_ai`. Finally it attaches observations and prints JSON. `evaluate.py` selects records from the original manifest, calls the same `diagnose` for each, saves reports and predictions, and reads experiment labels only after all predictions are saved.

| Function | Inputs | Output / responsibility |
|---|---|---|
| load_log | CSV path | Sorted pandas DataFrame, required columns, missing/nonfinite time rejected |
| load_knowledge | GML path | Dictionary of node/edge descriptions |
| snapshot | sorted events | Last recorded value per node |
| extract_evidence | df, knowledge, pre_seconds=2 | Status, first active probe alarm, command, snapshots, timeline, timing |
| movement_timing | timeline, before, states, source, target, times | Recorded transition durations; None when not observed |
| predict_fault | evidence | Fault category or unknown |
| make_tool | name, description | Tool schema with empty input object |
| parse_answer | text, evidence | Validated answer dictionary or ValueError |
| run_ai | evidence, knowledge, mode, model | Report and tool trace |
| actual_fault | experiment description | Mapped ground truth |
| evaluate | dataset, mode, split, model, optional run_name and one_per_experiment | Results DataFrame, per-case reports, label-free predictions, local scores and aggregate summary |

## 4. Evidence extraction
Filter to graph nodes, select the first active recognized alarm, keep history at or before that alarm. Snapshot the history; locate the latest True movement command. Reject missing signals and ambiguous commands (both equal or selected command no longer active). Snapshot strictly before command; keep timeline from command minus two seconds to alarm inclusive. Add E01, E02 etc. Map source and target by direction. `movement_timing` detects transitions only from command onward, based on previously recorded state. The two-second window affects timeline only, not the snapshot. No label or rule output is in observations.

## 5. Deterministic reference
| Target | Source at alarm | Target at alarm | Hypothesis |
|---|---|---|---|
| Work | False | False | work_sensor |
| Init | False | False | init_sensor |
| Work / Init | True | False | stuck |
| Work | True | True | init_sensor |
| Init | True | True | work_sensor |
| Work / Init | False | True | unknown |

These six grouped rows represent eight direction-specific combinations. Rules are heuristics inferred from known fault patterns, not physical proofs. If evidence status is not ok, return unknown.

## 6. LLM pipeline
Default model identifier `qwen/qwen3-4b-2507`, OpenAI-compatible local API `http://127.0.0.1:1234/v1`, timeout 300 s, retries 0, temperature 0, max_tokens 1024. The SDK import and connection happen only for sufficient evidence in AI mode. Direct sends prompt + reference table + evidence + graph. Independent provides two tools and reference table; hybrid adds a third tool and instructs the model to copy the rule hypothesis. Evidence and graph are already prepared in Python. `analyze_log` and `get_technical_knowledge` return these objects; `evaluate_fault_patterns` calls `predict_fault(evidence)`. Python validates tool name and empty argument object, appends the assistant request and tool result to message history, and repeats for at most six API calls. When no tools are requested, check required tool names, parse and validate JSON, and reject hybrid disagreement. API exceptions return api_error; invalid answers return invalid_response; exhausted loop returns step_limit. No real machine writes are performed.

## 7. Output contract
Baseline: status, predicted_fault, observations. AI: same plus tool_trace, rule_based_result, diagnosis, raw_response, optional error. Diagnosis contains predicted_fault, explanation, evidence (event IDs), recommended_checks, uncertainty. Parser verifies field types, nonempty strings, allowed fault labels, existing IDs, required evidence for non-unknown, and checks list. It does not verify the truth of explanations, relevance of IDs, safety of each suggested check, or causal claims. Any physical inspection must follow site safety procedures by qualified personnel.

## 8. Evaluation and testing
Historical development exp_1/5/7 and historical test exp_2_3/4/6 have 17 each. Because test patterns informed revised rules, 34/34 baseline is retrospective. `evaluate.py` uses the original manifest; it saves settings, per-record JSON reports and a progressively written predictions.csv in a unique run directory. It reads labels only after all predictions are saved, then writes scored_local.csv and summary.json. It counts a row correct only if status ok and label matches. The optional one-per-experiment flag selects the first manifest row for each experiment. Status-ok rate is not accuracy. Seven offline check groups cover sample evidence, no alarm, conflicting commands, missing sensor, all eight rule rows, valid JSON and rejection of invented IDs. They do not automate the full API loop. The final local evaluation (`final_verified`) contains 34 recordings per mode: baseline 34/34, direct LLM 30/34, agent 27/34 and hybrid 34/34; all responses passed implemented checks. Agent and hybrid completed all required tools. The final prompts use eight explicit direction-specific rows for direct and independent modes. Eight separate normal-operation recordings returned no_alarm/unknown. See `results/README.md` for results and limitations. No fresh holdout or comprehensive expert-scored explanation review was performed.

## 9. Reproducibility and attribution
See README for commands, data license and model setup. Source: Mehling, Pieper & Lüke (2025), causRCA v1.0.0, Zenodo, https://doi.org/10.5281/zenodo.15876410. Original data README retained and Apache-2.0 license text included. Original submitted PLAN.md is preserved byte-for-byte; see REVISION.md for implementation changes. AI-assisted implementation and documentation are disclosed in README.
