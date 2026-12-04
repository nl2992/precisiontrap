**(A) Top-venue paper readiness: 2/10.**  
**(B) Research-program readiness: 7/10. Verdict: almost.**

**The 8/10 stop condition is not met.** The independent annotations substantially improve the evidence. What remains is a small but substantive adjudication problem, rather than another requirement to collect more exemplars.

I read the code, protocols, retained stimuli, and actual annotation CSVs. No model calls or file changes were made. The current frozen files match their lock. Tests remain **UNVERIFIED**: `uv` was unavailable, and the repository Python interpreter returned “Access is denied.”

**Annotation summary: verified**

| Measure | Verified result |
|---|---|
| Pilot coverage | 64 unique IDs per annotator |
| q1 entailment | 64/64 agreement; all Y |
| q2 missing constraints | 64/64 agreement; all N |
| q3 target/units | 64/64 agreement; all Y |
| q4 alternative reading | 64/64 agreement; 11/64 flagged, **17.1875%**; κ = 1 |
| q5 naturalness | 48/64 exact agreement, **75%**; within-one **100%** |
| Mean naturalness | A **3.171875**, B **3.078125** |
| Adjudication | 24 unique rows, covering all flagged items |

The 24 rows comprise **13 naturalness-only issues, eight V8 inconsistency issues, and three rounding-tie issues**. All 24 contain `pass`, and all 24 explicitly say **PROPOSED, human confirmation pending**.

For q1–q3, perfect agreement is correct; κ is undefined because the ratings have no variation.

The exemplar sheets also support your summary:

- AAPL: both annotators give Y/Y/Y on all four variants.
- JPM: both agree on equivalence and absence of additional constraining evidence; annotator A rejects the definitions/target on all four variants, while B accepts them.

**What is now correct**

The substantive round-1 implementation fixes worked on source inspection:

- `schemas.py` handles the reported malformed-kind and coefficient failures, contradictory point upper bounds, and empty intervals.
- Numerical exact-set credit requires the requested unit; containment respects finite endpoint closure.
- V10 genuinely tests coupling: target `a-b`, sharp width 4 versus uncoupled width 8.
- The runner reserves attempts before generation, caches completed outputs, and recovers interrupted reservations through the bounded retry allowance.
- Analysis rejects incomplete or duplicated evaluation grids, uses the declared G3 population and 10,000 bootstrap samples, exports the additional summaries, and invalidates truncation-affected gates.
- G4 now blocks the demonstrated competing-failure explanation.
- Repair/exclusion checks inspect both scored items and prompts; replacements require actual two-annotator pass records.
- Hardware benchmarking now records one reservation per generation attempt.

The exact engine’s certificate conditions remain mathematically appropriate for its supported rational linear domain. I found **no demonstrated wrong-gold defect** there.

The neutral controls are also correct: unresolved individual inputs with an identified target, plus coupled and uncoupled V10 twins differing only in the joint-cap constraint. They remain deliberately simple capability controls.

**Remaining weaknesses, ranked, with minimum fixes**

**1. High — Proposed adjudications currently count as completed adjudications.**

In [audit.py](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:130), completion checks the verdict field, but ignores the pending-human qualification. Given the current files, the function’s conditions would produce `audit_adjudicated=True`: every verdict is `pass`, coverage is complete, and there are no repair/exclusion actions.

This is a real mismatch between the artifacts and the completion report. The missing sign-off still blocks launch, so I am **not** claiming that inference is currently authorized or running.

**Minimum fix:** keep unconfirmed final verdicts blank and retain proposals in the notes, then have the human adjudicator enter the actual final decisions. Verify that pending proposals produce an incomplete status. No new approval framework is necessary.

**2. Substantive validity — The three rounding-tie objections are acknowledged, but not resolved.**

The proposed rationale says that “at most 0.5” establishes closed endpoints. It does establish that bound, but it does not automatically remove the additional statement “rounded to the nearest unit.” A consistent tie convention can exclude endpoints that the encoded closed interval includes.

This is not an invented corner case: **both annotators raised it**, and endpoint membership directly affects the primary exact-set score. I would not accept the current rationale as sufficient adjudication.

**Minimum fix:** replace “rounded to the nearest unit” in the affected template with wording that explicitly supplies only the closed ±0.5 uncertainty bound, or explicitly state the intended closed-bound convention. Apply the clarification to every affected scored instance, obtain targeted re-audit, and amend the freeze.

Passing the naturalness-only rows with a limitation is reasonable. Passing V8 as an intended inconsistency diagnostic is also defensible, with the stated restriction on interpretation. Neither category requires wholesale reconstruction.

**3. Moderate — Current-state documentation still conflicts.**

The development specification correctly says **one source, four document items, 66 calls, cap 100**. Its arithmetic is correct:

`3 models × (12 direct representation calls + 4 extraction calls + 6 controls) = 66`.

However, the review-input index still says two unaudited sources; the document protocol retains that description; the confirmation document’s update still says 114 calls/cap 150; and retained item records still say `unaudited`.

**Minimum fix:** update those current-status statements to point consistently to the dated specification and completed ratings. Mark old budgets as historical. Preserve the distinction between completed annotation and pending adjudication.

**Exclusions and the one-source exemplar**

The JPM exclusion is sound. It removes a whole source because of a substantive target-definition disagreement **before model outcomes exist**. The exclusion reasons are recorded, the old ratings remain available, and the retained item file contains only AAPL. Conservatively excluding the related JPM candidate is reasonable; describe that second exclusion as an author decision prompted by the concern, rather than an independently annotated failure.

**One source is still an honest feasibility exemplar.** It demonstrates that this construction can produce an audited matched example. It establishes neither scalable supply nor representative coverage, and cannot estimate between-source variance or support population-level model comparisons.

The AAPL targets and reported gold are coherent:

- D0: `{4027}`
- D1: `[4026.5, 4027.5]`
- D3: `(-∞, 20624]`
- D9: `{4027}`

I found no additional supplied-context evidence that invalidates those target sets. Requiring another source merely to preserve the word “exemplar” would move the goalposts.

**Pilot, matched study, and novelty**

The **SYNTHETIC** pilot is valid as an exploratory instrument check. Its gates do not establish general competence, generalization, or novelty. The matched study is appropriately narrower: interpretation given supplied quantity/period/scale/target mappings. A document penalty would therefore concern processing equivalent evidence under that mapping, rather than unrestricted financial information extraction.

The expansion rule correctly distinguishes a supply milestone from power: roughly 196 groups at SD 0.5 or 385 at SD 0.7 for the stated 0.10 effect. TAT-QA remains zero demonstrated supply. One exemplar cannot estimate that SD. Hardware measurement and final execution sign-off remain launch prerequisites.

The narrowed novelty positioning is defensible **conditionally**:

- SHARPSETBENCH already describes exact intervals, matched assumption changes, typed extraction plus optimization, and oracle-schema checks. Those are supporting infrastructure here. Its item-level document overlap remains **UNVERIFIED**. [Author description](https://bladedancer957.github.io/)
- QuestBench already includes partially observed settings requiring no further question; identified-despite-gaps is a useful control rather than a broad conceptual novelty. [QuestBench](https://arxiv.org/html/2503.22674v1)
- RealFin already studies financial reasoning after premise removal. [RealFin](https://arxiv.org/html/2602.07096v2)
- Useful responses beyond refusal are central to Ask, Condition or Abstain. [Paper](https://arxiv.org/html/2608.16554v1)

The surviving candidate is **audited document interpretation studied through matched representations and exact numerical answer sets**, supported by a meaningful empirical finding.

**Exactly what remains for B = 8**

Resolve the pending human adjudication without falsely reporting completion; repair or explicitly disambiguate the rounding template with targeted re-audit; and reconcile the current audit status and study specification across artifacts.

**I do not require model experiments, another exemplar source, demonstrated TAT-QA supply, or hundreds of confirmation groups for that stage-appropriate 8.** Those are later milestones. Human confirmation of the existing all-pass proposals alone would leave the rounding rationale unresolved.

**What must exist for A = 8**

- A sufficiently broad, independently audited document-derived evaluation with valid matched representations.
- Completed frozen evaluations, including formal-input and capable-model controls.
- A substantial reproducible finding, supported by extraction-faithfulness inspection and competing-outcome reporting.
- Confirmation on untouched independent source groups with suitable uncertainty and sample size.
- A manuscript and reproducible release making a defensible contribution relative to the closest work.

## Memory Update

- Annotation completion is established; adjudication completion is not.
- Track proposed-versus-final verdict handling in the actual completion function.
- Resolve the annotators’ rounding-endpoint objection before exact-set evaluation.
- JPM exclusion is applied and methodologically defensible; retain its provenance.
- AAPL is one audited feasibility exemplar, not evidence of scalable supply.
- Core parser, scoring, runner, analysis, and coupling fixes hold on inspection; runtime tests remain UNVERIFIED.
- SHARPSETBENCH item-level overlap and confirmation-scale document supply remain unresolved.
