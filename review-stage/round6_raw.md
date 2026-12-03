**(A) Top-venue paper readiness: 2/10.**

**(B) Research-program readiness: 7/10. Verdict: almost.**

**The 8/10 stop condition is not met.** The remaining gap concerns demonstrated stimulus validity and an achievable study design, rather than the absence of model experiments.

I inspected the code, tests, protocols, locks, and feasibility artifacts directly. Current frozen files match `LOCK.json`. No model calls or file changes were made. Tests remain **UNVERIFIED**: `uv` is unavailable, and the repository Python fails with “Access is denied.”

**Round-5 weaknesses checked**

| Weakness | Status | Evidence |
|---|---|---|
| 1. Retained sources, percentage normalization, exclusions | **PARTIAL** | The four demonstrated invalid sources are excluded in `SCREEN_EXCLUDE`. Duplicate percentages normalize correctly, with regressions for 14% and 100%. Current artifacts contain two sources/eight items, all `unaudited`. AAPL looks sound; JPM still loses its average-balance meaning outside the document. |
| 2. Matched stimuli | **PARTIAL** | `variables()` and `stimulus()` now provide quantity labels, filing, year, scale, and target across all representations. The rendered artifact exists. However, shared definitions omit JPM’s averaging basis, and the formal D9 rendering uses an unexplained coefficient dictionary as an equation. |
| 3. Confirmation arithmetic and controls | **PARTIAL** | The 32-call arithmetic and SD qualification are corrected. Control systems are mathematically sensible, but the derivation control has no unresolved inputs, and `build()` does not retain their systems or produce stimuli. Supply estimates remain stale. |
| 4. Replacement audit linkage | **FIXED for the requested replacement lookup; PARTIAL overall** | Completed ratings are now looked up by replacement ID; two passing annotators and membership in both item and prompt selections are required. The test exercises missing, single, failing, and passing ratings plus missing prompts. Original excluded/repaired IDs are still checked against items only. |
| 5. Stale-document banners | **FIXED for the two named historical documents; PARTIAL overall** | `novelty_matrix.md` and `mathematical_spec.md` clearly identify historical content. `CURRENT_REVIEW_INPUTS.md`, the document protocol, and confirmation supply figures remain stale. |

**What is correct**

The round-1 parser and scorer repairs hold by inspection: malformed kinds and coefficients become failures; contradictory point upper bounds and empty intervals are rejected; exact numerical credit requires the requested unit; containment respects endpoint closure.

The exact engine’s rational primal–dual, Farkas, and recession-ray checks are mathematically appropriate. **I found no demonstrated wrong-gold defect in its supported linear domain.**

Interrupted-reservation recovery, completed-output caching, bounded retries, complete-grid analysis, G3’s specified population, G4’s confounding check, truncation invalidation, and single-reservation benchmark accounting are implemented. V10 correctly keeps target `a-b` and tightens width from eight to four.

The **SYNTHETIC** pilot remains a reasonable exploratory instrument check. Its thresholds cannot establish scientific importance or document interpretation: V0 is elementary subtraction, V9 states the answer, and B3 alone cannot separate extraction from reasoning.

**Remaining weaknesses, ranked, with minimum fixes**

**1. High: matched semantic validity is still incomplete.**

For **AAPL/2014/page_38**, the PPE-change interpretation is plausible. The encoded sets are consistent with the supplied intervention:

- D0: `{4027}`
- D1: `[4026.5, 4027.5]`
- D3: `(-∞, 20624]`
- D9: `{4027}`

I found no demonstrated redundant statement or arithmetic identity defeating these edits. Cash spent acquiring PPE does not itself determine the net PPE balance.

For **JPM/2013/page_209 question 2**, assets minus liabilities is plausible, and I found no demonstrated redundant reconstruction. But the document explicitly describes **average balances**. The formal/prose definitions merely say trading assets/liabilities “in 2013.” This was specifically requested last round and remains unfixed. See [definitions](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/doc_layer.py:140) and [rendered JPM stimuli](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/artifacts/feasibility/stimuli.md:267).

**Minimum fix:** explicitly retain average-balance meaning in JPM’s shared definitions and prose; preserve the relevant period basis for both sources; render D9 as ordinary algebra such as `x1 - x2 = 262743`; obtain independent judgments on the actual matched stimuli. All eight items currently remain unaudited.

The shared operand mapping also narrows the eventual claim: this study measures interpretation **given the supplied quantity/target mapping**. It does not fully test discovering relevant operands from an unassisted document question.

**2. High: the confirmation path still rests on unsupported supply assumptions.**

The corrected budget calculation is right: eight items × four call-bearing arms = 32 calls/group/model. But current document construction produces **four variants per source**; the proposed eight-item composition needs enumeration.

More materially, [confirmation supply estimates](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/docs/confirmation_design.md:17) still cite 12–18 eligible sources. Current artifacts report **11 automatic candidates and only two retained company-year groups after screening/grouping**. Those figures do not support an expectation of 15–25 clean test groups.

The SD correction is honest. However, sensitivity at `s=0.7` is requested rather than supplied: the stated approximation gives detectable effects around **0.39 at G=25** and **0.20 at G=100**. A ten-point effect would require roughly **385 groups** under that assumption.

**Minimum fix:** replace obsolete supply figures, distinguish automatic eligibility from retained/audited yield, enumerate items and calls including controls/retries, and specify a bounded development study that current supply can support. State the evidence needed before a larger confirmation becomes viable. TAT-QA can remain deferred, but cannot count as available sample. Name models and enforce caps before launch.

**3. High: constructed controls are systems, not yet the promised experimental controls.**

In [controls.py](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/controls.py:7), `derivation_identified()` fixes `x`, `y`, and `b`, then defines `a=x+y`. Every variable is identified. It tests derivation, but not **identified despite unresolved inputs**.

The uncoupled V10 system correctly uses the same boxes and has width eight versus the coupled twin’s four. That repair is sound.

However, `build()` discards the systems and target definitions and emits no model-facing representations. The test establishes endpoint arithmetic, not stimulus validity.

**Minimum fix:** retain systems/targets and render the controls. For the identified-despite-gaps control, leave component values unresolved while identifying a combination requiring a derivation—for example, `a+b=120`, `c=30`, target `a+b-c`. Audit these stimuli alongside the coupled/uncoupled pair.

**4. Moderate: exclusion completion still overlooks stale prompts.**

[Audit status](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:133) checks whether the original item remains in `pilot_items.jsonl`, but not whether it remains in `pilot_prompts.jsonl`. Removing an item while leaving its old prompt can therefore receive completed status. The runner consumes prompts.

**Minimum fix:** require removed IDs to be absent from both selections; extend the existing transition test with an original prompt deliberately left behind. The replacement-rating improvement itself is real and should be retained.

**5. Moderate: current specifications need reconciliation.**

The document protocol still quotes superseded D1 wording, permits broader programs than the implemented single two-operand operation, and reports obsolete eligibility/reconstruction counts. The review manifest remains headed Round 4.

**Minimum fix:** update these current documents and distinguish completed controls from planned stimuli. Before pilot launch, complete the human audit and measured hardware amendment. The audit sheet still has zero completed q1 ratings; hardware feasibility remains **UNVERIFIED**.

**Novelty positioning**

The current conditional framing is defensible: **audited source-document interpretation through matched representations and exact numerical answer sets**.

- **SHARPSETBENCH** already describes sharp intervals, exact LP endpoints, matched restrictions, typed extraction/optimization, and oracle-schema checks. These cannot be standalone novelty claims here. Its item-level document coverage remains **UNVERIFIED**. [Author description](https://bladedancer957.github.io/)
- **QuestBench** already studies formal underspecification and determinable targets despite partial states. Identified-despite-gaps is a useful control with precedent. [Paper](https://arxiv.org/html/2503.22674v1)
- **RealFin** already studies financial missing conditions and unjustified commitment. Exact numerical-set recovery over audited source documents is the proposed distinction. [Paper](https://arxiv.org/html/2602.07096v2)
- **Ask, Condition or Abstain** already motivates useful responses beyond refusal, including conditional expressions. That motivation is not new. [Paper](https://arxiv.org/html/2608.16554v1)

**Exactly what remains for B=8**

Resolve the semantic/stimulus gaps, complete independent feasibility judgments, render valid controls, close the stale-original-prompt audit path, and replace hypothetical supply/budget statements with a concrete bounded study and conditional expansion path. No completed model experiment is required for that score.

**Two sources are an honest tiny feasibility exemplar set**, provided they are described that way and independently audited. They are too thin to establish scalable construction yield, variance, or benchmark breadth. I would not impose an arbitrary larger count merely to reach eight; I would require the claims about these two sources and the expansion path to match the evidence.

**What must exist for A=8**

An audited document-derived benchmark; frozen, complete evaluations with formal-input and capable-model controls; extraction-faithfulness inspection; a substantial reproducible finding on untouched independent source groups with appropriate paired uncertainty; and a manuscript/release that distinguishes the finding from prior work. A successful **SYNTHETIC** pilot alone cannot suffice.

## Memory Update

- Percentage normalization and the four invalid-source exclusions are repaired; do not reopen those specific findings.
- Track JPM’s missing average-balance definition across representations.
- AAPL appears plausible; both retained sources still lack independent audit.
- Track controls that compute correct gold but lack complete stimuli or genuine unresolved inputs.
- Track original excluded IDs remaining in prompt selections.
- Replace outdated supply estimates; two retained groups do not establish confirmation feasibility.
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
