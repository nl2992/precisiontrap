**(A) Top-venue paper readiness: 2/10.**

**(B) Research-program readiness: 7/10. Verdict: almost.**

**The 8/10 stop condition is not met.** The remaining gap is chiefly validation of the experimental materials, rather than another major gold-engine repair.

I read the manifest and referenced code/artifacts directly. Files changed during this review; I reread the affected files and assess their latest inspected contents below. No model calls or file changes were made. **Test execution remains UNVERIFIED:** `uv` is unavailable, and the repository Python interpreter returns “Access is denied.”

**Round-5 weaknesses checked**

| Weakness | Status | Evidence and judgment |
|---|---|---|
| Retained sources, percentage normalization, exclusions | **PARTIAL** | The four demonstrated invalid sources are explicitly excluded. `norm_num()` handles `14% ( 14 % )` and `100% ( 100 % )`, with regression assertions. The retained artifacts contain only AAPL and JPM question 2. Both remain `unaudited`. |
| Complete matched stimuli | **PARTIAL** | `variables()` and `stimulus()` now supply quantity, filing, period, scale, basis, and target consistently. The latest JPM stimuli explicitly preserve **average balances**. The three mathematical representations look equivalent for these exemplars; independent semantic review and final response-format instructions remain outstanding. |
| Confirmation arithmetic and controls | **PARTIAL** | The arithmetic, SD caveat, sensitivity calculation, and current supply counts are corrected. The latest controls are mathematically valid and rendered. Their model-facing category labels and incomplete integration still need attention. |
| Replacement audit linkage | **FIXED by inspection** | `audit.py` requires completed passing replacement ratings from two annotators and replacement presence in items and prompts. Removed originals must be absent from both. The test now exercises missing ratings, one annotator, failure, missing replacement prompt, stale original prompt, and dropped adjudication coverage. |
| Stale-document banners | **FIXED for the requested files** | `novelty_matrix.md` marks its claims historical; `mathematical_spec.md` identifies the exact engine and labels the older engine historical. The review manifest now says Round 6, although its artifact-count description still contains obsolete numbers. |

Evidence: [document layer](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/doc_layer.py:140), [stimuli](C:/Users/nigel/Desktop/ACL-27/precisiontrap/artifacts/feasibility/stimuli.md:267), [controls](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/controls.py:7), [audit](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:121), and [audit regression](C:/Users/nigel/Desktop/ACL-27/precisiontrap/tests/unit/test_audit.py:42).

**Assessment of each retained source**

- **AAPL/2014 p38:** The target is the change in net property, plant and equipment: `20624 − 16597 = 4027` million. I found no demonstrated competing statement or accounting identity in the supplied context that defeats D1 or D3. Cash used to acquire PPE does not by itself reconstruct the net PPE balance. This is a plausible retained exemplar.
- **JPM/2013 p209 q2:** The target is net **average** debt-and-equity trading balances: `340449 − 77706 = 262743` million. The latest shared header now preserves that average-balance interpretation in all representations. I found no demonstrated reconstruction from the retained derivative balances or other years. This is also plausible.

For both sources, the displayed D1 intervals and D3 upper endpoints agree with the intended formal systems. D9 fixes the target directly and remains an easy anti-abstention control.

**Two sources are an honest tiny feasibility exemplar set.** They are too thin to establish breadth, scalable yield, variance, or a confirmation sample. Because independent judgments are absent, the accurate description today is **“two author-screened candidate sources,”** rather than an independently validated small clean set. I would not demand an arbitrary larger feasibility count merely to award B=8.

**What is correct**

The round-1 parser/scorer repairs work by inspection: malformed kinds and coefficients become schema failures; contradictory point upper bounds and empty intervals are rejected; numerical exact-set credit requires the requested unit; containment respects endpoint closure.

The rational gold engine has appropriate primal–dual, Farkas, and recession-ray verification conditions. **I found no demonstrated wrong-gold defect in its supported linear domain.**

Runner reservation-before-generation, completed-output caching, interrupted-attempt recovery, bounded infrastructure retries, complete-grid analysis checks, G3’s declared population, truncation invalidation, and benchmark attempt accounting are implemented coherently. V10 correctly holds the target fixed and tightens width from eight to four.

The **SYNTHETIC** pilot is valid as an exploratory instrument check. Its gates cannot establish document interpretation, broad numerical competence, or scientific importance. The protocol acknowledges these limitations.

**Remaining weaknesses, ranked, and minimum fixes**

1. **High: semantic validity remains author-screened rather than independently established.**

   All eight document items remain `unaudited`. Code consistency and my inspection cannot substitute for the planned independent judgments.

   **Minimum fix:** obtain two independent completed reviews of the eight items and their matched representations, including redundant evidence, target meaning, units, and JPM’s average-balance basis. Resolve disagreements and regenerate any affected materials. These two sources can satisfy the feasibility-validation requirement if they pass.

2. **Moderate: the new controls need a clean model-facing presentation.**

   The latest derivation control is now correct: `a+b=130`, `c=15`, target `a+b−c=115`, while individual `a` and `b` remain unresolved. The uncoupled control correctly retains V10’s boxes and has width eight.

   However, `controls.render()` exposes **`Control derivation_identified`** to the model. That label cues the very property the control should measure. The current controls also provide formal text without a demonstrated common response/unit specification or the complete matched experimental packaging.

   **Minimum fix:** remove diagnostic category names from model-facing text; keep them in metadata. Render the actual control prompts, retain identical boxes and target in the coupled/uncoupled pair, and apply the same response instructions used for the compared tasks. No additional control machinery is needed.

3. **Moderate: the development plan is now numerically honest, but its executable specification and documents need one reconciliation.**

   The latest [confirmation design](C:/Users/nigel/Desktop/ACL-27/precisiontrap/docs/confirmation_design.md) correctly distinguishes **11 mechanical candidates, two retained sources, and zero independently audited sources**. Its bounded development budget is also correct: **144 document-study calls + 24 control calls = 168**, under a proposed cap of 200.

   The sensitivity correction is sound: at SD 0.7, detecting 0.10 requires approximately **385 groups**. Consequently, “at least about 100 groups” is a supply milestone, not sufficient power for the stated ten-point effect. The ending still says controls are unconstructed despite their new implementation.

   **Minimum fix:** reconcile the implemented controls, actual arms, model choices, final prompts, and call table in one dated development specification. State separately the minimum supply milestone and the sample size needed for the chosen effect/variance. Keep TAT-QA at **zero demonstrated available sample** until validated. Complete the human audit and measured hardware amendment before launching the pilot.

**Novelty positioning**

The defensible candidate is **audited document interpretation, given a shared quantity/target mapping, evaluated through matched representations and exact numerical answer sets**. Supplying that mapping makes the study narrower than unrestricted operand discovery; the latest document protocol correctly says so.

- **SHARPSETBENCH** already describes sharp intervals, exact LP endpoints, matched assumption variants, typed extraction/optimization, and oracle-schema capability checks. Those cannot carry standalone novelty here. Its item-level document overlap remains **UNVERIFIED**. [Author description](https://bladedancer957.github.io/)
- **QuestBench** establishes formal underspecification and clarification selection, including determinable cases. Identified-despite-gaps is a useful diagnostic control with precedent. [Paper](https://arxiv.org/html/2503.22674v1)
- **RealFin** already studies financial missing conditions and unjustified definite answers. The proposed distinction is exact residual numerical information over audited document evidence. [Paper](https://arxiv.org/html/2602.07096v2)
- **Ask, Condition or Abstain** already values useful conditional responses beyond generic refusal. Exact numerical-set recovery is the narrower evaluation distinction. [Paper](https://arxiv.org/html/2608.16554v1)

That positioning is defensible **conditionally**. An empirical contribution is still unestablished.

**Exactly what remains for B=8**

Completed model experiments are unnecessary. I need:

1. Completed independent judgments validating the retained feasibility items and matched representations.
2. Final control prompts without diagnostic labels, with consistent task/response instructions.
3. A reconciled development specification and a power-consistent, explicitly gated confirmation path.

I would not require SHARPSETBENCH’s inaccessible full text or a completed large confirmation benchmark for this stage-appropriate score, provided uncertainty and conditionality remain explicit.

**What must exist for A=8**

An audited benchmark with sufficient independent source groups; frozen complete evaluations including formal-input and capable-model controls; inspected extraction faithfulness; a substantial reproducible finding with appropriate paired uncertainty on untouched groups; and a manuscript/release establishing what that finding adds beyond the closest work. A successful **SYNTHETIC** pilot alone cannot achieve A=8.

## Memory Update

- Percentage-duplicate normalization and the demonstrated invalid-source exclusions are resolved by inspection.
- Latest JPM stimuli preserve average balances; do not repeat the earlier omission finding.
- Latest derivation control leaves individual inputs unresolved; its mathematics is correct.
- Track diagnostic labels in model-facing control text and final prompt integration.
- Replacement ratings, replacement prompt presence, and stale-original prompt removal are now checked and covered in test source.
- Retained sources remain independently unaudited.
- Two sources establish exemplars, not scalable supply or variance.
- Track confirmation power versus achievable audited group counts.
- SHARPSETBENCH item-level overlap, hardware feasibility, and passing tests remain **UNVERIFIED**.
ply estimates; two retained groups do not establish confirmation feasibility.
- SHARPSETBENCH item-level overlap, hardware feasibility, and test execution remain **UNVERIFIED**.
ions with formal-input and capable-model controls; inspected extraction faithfulness; a substantial reproducible finding on untouched independent groups with appropriate paired uncertainty; and a manuscript/release that demonstrates the empirical distinction from prior work. A successful **SYNTHETIC** pilot alone cannot meet that standard.

## Memory Update

- Close the demonstrated percentage-normalization and four-source exclusion findings.
- AAPL remains plausible; no new exclusion is justified.
- Track JPM’s missing average-balance meaning across representations.
- Track independent adjudication of the actual matched stimuli.
- Replacement-rating and prompt-membership linkage is fixed by inspection.
- The derivation control identifies every variable; it does not yet test identification despite gaps.
- Uncoupled V10 mathematics is correct; experimental rendering/integration remains incomplete.
- Track audited source yield separately from mechanical eligibility.
- Keep SHARPSETBENCH item-level overlap, TAT-QA supply, hardware feasibility, and test execution **UNVERIFIED**.
- **B remains 7/10; the stop threshold has not been reached.**
