# Workflow decomposition and validation framework

Louis Pierre
Draft for team review
11 November 2026

## Purpose and recommendation

The study should evaluate a decision-support system as a sequence of testable components, not treat the final action as the only outcome. A wrong action can come from a malformed input, a calculation error, failure to read supplied numbers, unsupported reasoning, or a genuine disagreement about the decision. Those failures have different causes and require different remedies.

The primary claim should remain narrow: **supplying a deterministic intermediate calculation may improve a language model's decisions and may reduce the smallest model size that meets a pre-registered performance standard.** The experiments can measure agreement with an expert or reference model, but neither the oil answer key nor nfl4th should be described as unquestionable ground truth.

Before expanding the model matrix, the team should:

1. freeze the component boundaries and the information passed between them;
2. replace a single accuracy threshold with a set of minimum acceptance gates;
3. label every benchmark target by its source and strength of validation;
4. report sensitivity to plausible scoring thresholds; and
5. separate failures to use supplied information from defensible decision disagreement.

## Proposed workflow decomposition

| Stage | Responsibility | Input | Output | Primary validation question |
|---|---|---|---|---|
| 1. Case construction | Create a decision situation without revealing its intended answer | Source data, scenario assumptions and action set | Versioned case | Is the case realistic, internally consistent and properly blinded? |
| 2. Input parsing | Convert source material into typed fields | Narrative, structured case or application input | Validated parameters with provenance | Were values extracted correctly, with missing and ambiguous fields flagged? |
| 3. Deterministic calculation | Compute quantities that should not depend on language-model judgment | Validated parameters | Success probabilities, economics or other derived values | Does the calculation reproduce independently checked results within tolerance? |
| 4. Evidence presentation | Assemble the exact information shown to the model | Case fields and optional calculated values | Versioned prompt or model view | Is each condition different only in the intended information? |
| 5. Model judgment | Choose an action and explain the decision | Model view and allowed actions | Action, rationale, confidence and missing-information statement | Did the model follow the contract and use the information faithfully? |
| 6. Mechanical scoring | Apply deterministic checks | Parsed response and registered benchmark | Validity, action agreement, numeric-use and factual-consistency measures | Are scores reproducible and are invalid replies retained in the denominator? |
| 7. Human or reference review | Evaluate claims that cannot be reduced to exact matching | Blinded response, evidence and review rubric | Fidelity, defensibility and adjudication labels | Would independent reviewers apply the rubric consistently? |
| 8. System decision | Decide whether a model-condition combination is acceptable | All component measures with uncertainty | Pass, fail or insufficient evidence | Does the system meet every required gate, not merely an average score? |

The application may eventually use an LLM in Stage 2 to parse flexible inputs. That parser must not silently replace the deterministic calculator. Its output should be schema-validated, retain a link to the source text, and surface uncertainty before Stage 3 runs. A rigid parser can remain the reference implementation for structured benchmark files.

## Failure taxonomy

Every failed or questionable response should receive one or more failure labels. This prevents a final-action score from hiding the mechanism.

| Failure class | Definition | Example diagnostic |
|---|---|---|
| Contract failure | The reply cannot be parsed or uses an unavailable action | Schema-valid reply rate and invalid-action count |
| Extraction failure | A source value is copied or interpreted incorrectly | Compare extracted values with registered case fields |
| Calculation failure | Derived values are wrong despite correct inputs | Independent recomputation and tolerance check |
| Numeric-use failure | The response receives decisive numbers but chooses an action contradicted by them without explaining why | NFL win-probability condition; cited-number consistency check |
| Evidence-fidelity failure | A decision-driving claim is fabricated, contradicted or materially misread | Claim-level evidence audit |
| Missing-information failure | The model ignores a registered information need or invents an unsupported one | Missing-evidence recall and unsupported-request count |
| Judgment disagreement | The evidence is read correctly but the chosen action differs from the reference | Blinded defensibility review |
| Instability | Repeated calls on the same case produce materially different actions | Modal action and agreement across repetitions |
| Benchmark failure | The case, action set or reference answer is unrealistic, leaked or incomplete | Case audit and independent expert review |

The NFL condition that supplies each action's win probability is primarily a numeric-use test. It gives the model the reference model's ordering, so success shows that the model can act on presented numbers; it does not establish football judgment. In the oil cases, an action that differs from the original key may be a judgment disagreement or a benchmark failure rather than model error, particularly when the action set omits the operator's preferred intervention.

## Reference answers and strength of evidence

Use **reference answer** or **benchmark target**, not ground truth, unless an outcome is directly observed and unambiguous. Each target should carry one of these validation levels:

| Level | Meaning | Appropriate use |
|---|---|---|
| A. Directly verifiable | The expected output follows mechanically from supplied values or a validated calculation | Parser tests, arithmetic tests and choosing the largest explicitly supplied value |
| B. Independently reproduced | Two implementations agree within a registered tolerance | Deterministic economic or probability calculations |
| C. Expert consensus | At least two qualified independent reviewers agree under a written rubric | Domain decision benchmark |
| D. Single expert or reference model | One reviewer or model supplies the target | Provisional agreement study with explicit limitations |
| E. Author-constructed | The case author supplies the intended answer without independent validation | Development and debugging only; not a final claim of decision quality |

The current nfl4th targets are Level D for decision quality. Reproducibility strengthens confidence in what nfl4th computes but does not prove that its estimates are correct. The current oil targets are mixed: the author's keys are Level E, while the industry review provides an independent Level D assessment and exposes disagreements in scenario realism, available actions and operator objectives. Neither domain currently supports a claim of absolute decision correctness.

For close cases, the benchmark should allow an equivalence region. If two actions differ by less than the reference model's known or defensible resolution, either can receive decision credit while the continuous regret measure records the small difference. Because nfl4th provides no uncertainty for its estimates, the present 2-point definition of a close play is a study design choice, not a validated error bound.

## Acceptance framework

A model-condition combination should be called acceptable only when it passes all mandatory gates below. Thresholds must be approved before examining additional model results.

### Gate 1: benchmark readiness

- Cases are internally consistent, blinded and versioned.
- Every defensible operational choice can be expressed by the action set.
- The source and validation level of each reference answer are recorded.
- Condition-specific model views differ only in the registered fields.
- Calculated fields reproduce within a registered tolerance.

Failure of this gate stops the benchmark; it is not charged to the language model.

### Gate 2: response reliability

- Report attempted, completed, parseable, invalid and failed calls.
- Retain invalid replies in the denominator and report both strict results and any clearly labeled sensitivity analysis.
- Pre-register the minimum schema-valid rate. The earlier oil protocol proposed at least 95%; the team should confirm whether a safety-oriented decision system requires a higher value.
- Report modal action and agreement across repetitions for every case.

### Gate 3: evidence integrity

- No fabricated or contradicted decision-critical numeric claim in a passing response.
- Registered missing information is acknowledged when it could change the action.
- Claims cited from the prompt are checked for correct interpretation, not merely copied wording.
- A rationale that argues for a different action from the selected action fails this gate.

### Gate 4: decision performance

Report at least four views together:

1. continuous loss or regret, such as win probability given up;
2. exact agreement with the registered reference action;
3. defensible-alternative or equivalence-region agreement; and
4. performance against fixed rules that ignore the case.

Do not declare reliability from the current 1.0-point NFL critical value alone. Show the conclusion across a pre-registered range of plausible values. If the identity of the smallest reliable model changes within that range, report that the size conclusion is threshold-dependent.

### Gate 5: uncertainty and replication

- Treat the case or play, not repeated replies to the same case, as the independent unit.
- Report a 95% interval for each primary mean and paired condition difference.
- Use paired comparisons because each model answers the same cases in each condition.
- Adjust for the pre-registered family of multiple comparisons.
- State explicitly that these intervals do not include error in nfl4th, the oil economics, case construction or expert labels.

### Gate 6: deployment relevance

- The model must outperform a meaningful fixed policy, not only random choice.
- The result must hold on the registered important slice, including clear cases and safety- or cost-critical cases.
- Latency, cost and model size are compared only among systems that pass the quality gates.
- `unable_to_determine` is reported separately. It is appropriate only when the allowed action set cannot express a safe decision or required evidence is genuinely absent; when `defer` already represents obtaining missing evidence, it should normally be used instead.

## Recommended interpretation of the current NFL experiment

The current results support a provisional statement: adding action success probabilities improved average agreement with nfl4th for six of seven small models, and Qwen 2.5 7B showed a paired improvement that remained statistically distinguishable after the reported adjustment. They do not yet establish that decomposition lowers the minimum model size in a general or deployment-ready sense.

Three issues limit the size claim:

1. The 1.0-point reliability threshold is arbitrary, and the report already shows that changing it to 1.5 reverses the apparent size conclusion.
2. No small model was shown to beat the always-try-for-a-first-down rule after adjustment in the success-probability condition.
3. The score measures agreement with nfl4th, whose own error is unknown and whose published results were not exactly reproduced locally.

The win-probability condition should remain as a component diagnostic. Failures there should be labeled numeric-use failures and should disqualify a model from claims that it can reliably consume deterministic decision support.

## Recommended interpretation of the oil experiment

The eight cases should not be used unchanged to estimate decision accuracy. The industry review identifies benchmark-level problems: unrealistic delays before intervention, incomplete action options, answer-revealing identifiers, inconsistent cost and water assumptions, and an operator objective that differs from the original engineering framing.

The team should choose one of two paths:

1. **Revise and revalidate the cases.** Correct the identified inconsistencies, remove answer leaks, expand the action set where needed, and obtain a second independent review before freezing a new key.
2. **Retain them as diagnostic cases.** Score extraction, calculation use, evidence fidelity and stability, but describe action agreement as agreement with the author key rather than decision correctness.

If the cases are revised, the earlier oil evaluation protocol remains a useful starting point. Its exact-match, defensible-alternative, missing-evidence, evidence-fidelity and consistency measures should be retained, but its reference actions must be re-registered after case validation.

## Next experiments in priority order

1. **Threshold sensitivity:** Recompute the smallest passing model across a registered grid of NFL critical values and show where the conclusion changes.
2. **Component pass table:** For every model, report contract validity, numeric-use pass rate, evidence-fidelity measures, stability and decision loss in one table.
3. **Reference robustness:** Re-score the NFL actions under both the published and locally reproduced nfl4th outputs, including an equivalence rule for close disagreements.
4. **Meaningful baseline comparison:** Increase the play count enough to distinguish promising models from the always-try rule, using a pre-run power or precision target rather than selecting the count after significance testing.
5. **Oil benchmark repair:** Convert the engineer's comments into case-level issues, dispositions and revised validation levels before any new oil model run.
6. **Independent review:** Use at least two independent labelers for subjective rationale and decision-defensibility judgments, report their agreement, and adjudicate disagreements without exposing model identity.

## Decisions requested from the team

1. Approve or revise the eight-stage decomposition.
2. Decide whether the primary claim concerns improvement at a fixed model size, reduction in minimum model size, or both.
3. Define the meaningful fixed baseline and the primary family of statistical comparisons before further runs.
4. Approve a reliability threshold or a threshold-selection rule grounded in decision cost.
5. Decide whether the oil cases will be repaired for decision scoring or retained only as diagnostic cases.
6. Assign owners for parser validation, calculation validation, model runs, mechanical scoring and blinded human review.
