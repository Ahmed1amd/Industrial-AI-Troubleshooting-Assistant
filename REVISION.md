# Implementation history and plan versus reality

The original submitted `PLAN.md` is preserved unchanged. The final implementation consolidates the runtime into five root-level Python files and a shared evidence object. The previous implementations and intermediate run files are retained separately in the original repository history and local archive. This portfolio repository includes selected historical summaries in `experiments/` and the complete final evaluation reports in `results/`.

## Development sequence

1. Initial manually written PLC/EtherCAT cases were replaced by recorded public causRCA CNC probe data.
2. Initial EDA and rule-based baseline used the 17-recording development group. The original baseline reached 16/17 development and 9/17 held-out test; the first direct LLM reached 6/17 on each group by category (response validity was lower).
3. Analysis of test failures informed symmetric movement rules and computed timing. All subsequent results using these data are retrospective.
4. The prototype was simplified into the current five-file implementation. Abbreviating the diagnostic prompt reduced direct LLM accuracy to 8/34 and the agent to 2/6 on the six selected recordings.
5. The explicit eight-row diagnostic table and field-selection instructions were restored. The matched six-case agent run improved to 5/6. A separate complete final evaluation using the restored prompts reached 34/34 baseline, 30/34 direct LLM, 27/34 agent, 34/34 hybrid.

The prompt comparison measures behavior of the tested configurations on known data. It is not an independent test or proof of generalization. The restored direct prompt adapts tool-specific wording for direct evidence input.

## Plan versus reality

| Original commitment | Outcome |
|---|---|
| Public industrial logs and expert knowledge | 34 fault recordings, six experiments; graph context and eight separate normal-operation checks |
| Development/test separation | Original 17/17 split retained; initial test reported historically; later test patterns informed revision |
| Baseline and AI comparison | Four modes evaluated on all 34 known fault recordings |
| Evidence, checks and uncertainty | Structured JSON reports; selected qualitative examples reviewed, not a full independent 0–2 assessment |
| Local LLM and read-only tools | Implemented; all required tools invoked in final agent/hybrid runs |
| Optional interface | CLI delivered; Streamlit not implemented |
| No live machine access or training | Scope unchanged |

## Verification and limitations

The seven current offline test groups passed locally and in the final packaging check. These tests do not automate the API loop. All 136 final reports and four summaries are retained. The final AI runs were executed on the author's machine, not rerun during packaging. The original plan's complete report-quality rubric and independent revised holdout remain incomplete. Future work: freeze a new experiment holdout, review report evidence and recommendations with engineers, and add API-loop integration tests.
