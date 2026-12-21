# Historical experiment summaries

This portfolio edition retains the aggregate metrics and qualitative error analysis from the submitted course project. The raw prompts, responses, intermediate run files and original implementation history remain in the separate course archive and are not included here.

## Included files

- [experiment_results.csv](experiment_results.csv): five historical prompt iterations (V1–V5) on one development recording.
- [final_metrics.csv](final_metrics.csv): original development and held-out evaluation metrics.
- [final_confusion_matrices.csv](final_confusion_matrices.csv): original evaluation confusion matrices.
- [qualitative_review.md](qualitative_review.md): illustrative errors and limitations in archived responses.

## Development context

V1–V5 used the same development recording. The V2 prompt was reconstructed from code and evidence; an uncertain duplicate response was not counted as a separate experiment. The initial evaluation used 17 development and 17 held-out recordings; a three-record exploratory Qwen3 8B comparison was also performed. Subsequent revisions used information from former test cases, so the revised results are retrospective, not independent holdout estimates.

Current evaluation uses the root-level `evaluate.py`. The complete final recorded outputs, settings and predictions are in [results/](../results/README.md). Historical and current raw model output is experimental evidence, not endorsed repair guidance.
