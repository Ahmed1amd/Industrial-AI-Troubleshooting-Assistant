# Qualitative review of archived diagnostic responses

## Method and limitations

The archived evidence and model responses were inspected after final prediction generation. The review distinguishes fault-category correctness, evidence interpretation, troubleshooting usefulness, and uncertainty. This is a qualitative error analysis with selected illustrative cases, not a numerical rubric or independently validated expert assessment. The original configuration was frozen before its held-out predictions were generated. Subsequent revisions used knowledge of those test scenarios; their results are retrospective and are not independent held-out estimates. This review concerns the original archived responses.

## Main findings

- All 17 held-out responses are JSON objects, but nine omit the required `stuck.contradicting_evidence` list. Six of 17 development responses have the same schema error.
- In both splits the LLM often treats reported position feedback as proof of mechanical position, or treats a timing alarm as evidence against a sensor fault. Neither inference is justified without independent evidence.
- Classification and reasoning quality are different: a correct category may accompany a wrong explanation or an invalid response structure.
- Some checks about signal integrity, wiring, sensor alignment and independent verification of physical position are relevant starting points. References to specific drive, motor, encoder or mechanical technologies may not be supported by the graph. Suggestions involving manual override/test mode (e.g. held-out recordings 03 and 07) require safety review; they are not authorized instructions. The prototype must not be used to bypass interlocks or control equipment.
- Uncertainty text may still express unwarranted confidence. Missing signal events do not prove their values are false.

## Selected held-out examples

These examples refer to archived recordings by evaluation index; row-level ground-truth labels are intentionally not duplicated in this document.

| Recording | Observed data | Response issue |
|---|---|---|
| 06 | MPA_toInitPos=True at 117.548 s; MPA_InitPos=True at 118.516 s; MPA_InitPos=False at 124.480 s; alarm at 127.586 s | Claimed a 9.968 s command-to-feedback delay. Correct elapsed time: 0.968 s. Used the arithmetic error to support a mechanical-failure hypothesis. |
| 09 | MPA_toInitPos=True at 117.830 s; MPA_toWorkPos=False at 117.898 s; MPA_InitPos=True at 118.867 s | The evidence section incorrectly attributes the first command to MPA_toWorkPos; the hypothesis section also reports an incorrect delay. The response has a correct fault category, but its supporting reasoning is imperfect. |
| 15 | MPA_toWorkPos=True at 96.936 s; alarm at 100.115 s | The fault category is correct, but the response is rejected because `stuck.contradicting_evidence` is absent. |

## Development iterations

V1–V4 changed instructions, fault definitions and hypothesis structure on one development recording. V5 expanded and separated evidence extraction from the baseline. All five configurations misclassified that initial development recording. This is a case-based development experiment, not a five-recording accuracy measurement. The three-case Qwen3 8B comparison improved response format compliance but did not improve category accuracy.

## Conclusion

The archived results show complementary strengths and significant limitations of both approaches. Independent engineering verification and further evaluation are necessary before considering deployment. The subsequently implemented hybrid system should be assessed against these same requirements: preserve observed facts, keep hypotheses distinct from physical confirmation, validate structured output, and have engineers review safety and maintenance suggestions.
