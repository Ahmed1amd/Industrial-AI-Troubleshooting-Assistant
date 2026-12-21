# Final evaluation results

`runs/final_verified/all/` contains the final recorded evaluation on 34 known fault recordings per mode (136 reports). Each mode includes settings, predictions, per-record JSON and summary. Row-level scored tables are kept locally; original labels are available from the source dataset. This is retrospective evaluation, not a new held-out test.

| Mode | Correct / total | Accuracy | Valid | Mean seconds |
|---|---:|---:|---:|---:|
| baseline | 34/34 | 100% | 34/34 | 0.00655 |
| llm | 30/34 | 88.24% | 34/34 | 57.92 |
| agent | 27/34 | 79.41% | 34/34 | 77.34 |
| hybrid | 34/34 | 100% | 34/34 | 87.19 |

All 34 agent runs requested both required tools; all 34 hybrid runs requested all three. Every hybrid prediction matched the rule-based result. `status: ok` indicates implemented structural checks passed, not correctness of the explanation. The final output is unchanged from the local run.

## Fault-category breakdown

| Category | Baseline | Direct | Agent | Hybrid |
|---|---:|---:|---:|---:|
| work_sensor | 12/12 | 10/12 | 7/12 | 12/12 |
| init_sensor | 14/14 | 12/14 | 12/14 | 14/14 |
| stuck | 8/8 | 8/8 | 8/8 | 8/8 |

See `final_metrics.csv`, `final_by_experiment.csv` and `prompt_comparison.csv` for aggregate summaries, and `report_review.md` for a selected qualitative example. Selected historical summaries and error analysis are in [../experiments/](../experiments/README.md). Raw historical and intermediate runs remain in the separate original course archive. `normal_checks.csv` records eight separate no-alarm checks; `offline_checks.txt` records the seven offline test groups.
