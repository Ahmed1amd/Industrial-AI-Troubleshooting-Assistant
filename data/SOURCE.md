# Dataset source

Mehling, Pieper & Lüke (2025), causRCA v1.0.0, Fraunhofer IWU: https://doi.org/10.5281/zenodo.15876410. The upstream `README_DATASET.md` is reproduced unchanged and declares Apache-2.0. `LICENSE-DATA.txt` supplies the Apache-2.0 license text for the data, not a license for the application.

- `sample.csv` and `faultDataset_probe_exp1_run_1.csv` contain the same original recording; the second filename is used by the EDA notebook.
- `probe_expert_graph.gml` is the original expert graph.
- `split_manifest.csv` is the original experiment-level split. `development_labels.csv` and `baseline_development_results.csv` are historical development metadata, not current evaluation output.
- Download the upstream dataset, extract `dig_twin/exp_probe` and use it as `data/dataset` or pass its path to `evaluate.py`. Full fault and normal subsets and per-record scored output are local only.

The eight normal-operation checks used the first eight lexicographically sorted real-operation CSV files. Labels are not passed to the diagnostic functions or LLM tools; they are used for scoring after prediction. The revised rules were informed by previously observed test patterns.
