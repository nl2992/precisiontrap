**(A) Top-venue paper readiness: 2/10.** No model experiments or manuscript establish an empirical contribution.

**(B) Research-program readiness: 7/10. Verdict: not ready.** The execution infrastructure and protocol have improved, but the regenerated document layer still contains demonstrably inequivalent representations. Confirmation feasibility and audit repair verification also remain unfinished. **B is below 8; the stop condition is not met.**

I read the manifest, referenced reviews, code, tests, protocols, locks, and feasibility artifacts directly. No model calls or file changes were made. Test execution is **UNVERIFIED**: `uv` is unavailable, and the repository Python interpreter returned “Access is denied.”

**Round-3 weaknesses checked first**

| Weakness | Status | Evidence |
|---|---|---|
| Document arithmetic reconstruction | **PARTIAL** | `reconstructible()` now checks row/column subset sums and differences; regression examples cover component/total recovery. `SCREEN_EXCLUDE` explicitly removes the reported AMT debt source and an unsuitable APTV question. Artifacts were regenerated: **six company-year groups, 22 items**, replacing the previous eight-source set. However, retained target statements and accounting identities still invalidate items; examples below. |
| Company-year grouping and development bookkeeping | **FIXED for implementation/bookkeeping; PARTIAL for feasibility** | `build_items()` groups by company/year and retains at most one source per group. The six artifact groups are distinct. The protocol correctly records FinQA dev as development data. It acknowledges low yield, but supplies no operational confirmation sample size or numerical power calculation. |
| Amendment 3: G4, truncation, freeze history | **FIXED for G4 and declared truncation policy** | `analysis.gates()` uses a strict competing-error comparison and blocks confounded G4 passes. The undeclared five-point tolerance is gone. The protocol withdraws automatic sensitivity runs and invalidates gates after excessive truncation. Current frozen files match `LOCK.json`; amendments and archived locks exist. Caveat: ordinary outcome summaries are still exported for invalid models, and the new G4 test checks source text rather than exercising behavior. |
| Novelty documentation | **PARTIAL** | The dossier now correctly describes the exact engine, and `novelty_delta.md` removes the categorical “only unresolved overlap” claim. However, that document still conditions survival on SHARPSETBENCH being “non-textual,” while the dossier opening and novelty matrix retain older candidate claims. |

**What is correct**

The round-1 parser and scoring repairs remain present. Non-string kinds, malformed B3 coefficients, contradictory point upper bounds, and empty intervals receive failure statuses. Numerical exact-set credit requires the requested unit; finite endpoint closure is respected.

The exact engine’s primal–dual, Farkas, and recession-ray checks remain mathematically appropriate for the supported rational linear domain. I found **no demonstrated wrong-gold defect in that engine**. The remaining gold failures concern what the document entails.

V10 correctly retains target `a-b` and adds a coupling constraint that reduces width from eight to four. Interrupted-reservation recovery, completed-output caching, coverage rejection, G3’s declared population, and single-reservation benchmark accounting are implemented correctly by source inspection.

The pilot is defensible as an exploratory **SYNTHETIC** instrument check. Its thresholds do not establish scientific importance, and its easy V0/V9 controls do not establish broader reasoning competence.

**Remaining critical weaknesses, ranked, with minimum fixes**

1. **Critical: the regenerated document layer still fails equivalence.**

   Two concrete failures survive in [items.jsonl](C:/Users/nigel/Desktop/ACL-27/precisiontrap/artifacts/feasibility/items.jsonl):

   - **IP/2005/page_19, D1:** retained prose states that industry segment operating profits were **$117 million lower in 2005**. That directly fixes the requested change at −117. The formal/prose arm instead permits **[−117.5, −116.5]**.
   - **LMT/2015/page_99, D1/D3:** net debt remains reconstructible from gross debt and the deduction. For 2015, **16,296 − 1,035 = 15,261**; for 2014, **7,041 − 899 = 6,142**. D1 therefore retains exact information about its qualified operand; D3 retains exact information about its removed operand.

   The LMT failure also exposes a concrete parsing defect: `norm_num("-1035 ( 1035 )")` removes punctuation and concatenates the duplicated rendering into `10351035`. Consequently, `table_values()` misses an ordinary accounting identity.

   **Minimum fix:** repair that source-cell normalization or manually exclude these sources; inspect every retained complete context for statements fixing the **target**, operand reconstruction, and additional bounds. Regenerate the three representations and obtain completed human judgments for a small clean set. Add regressions for these two demonstrated failures. No general dependency-discovery system is necessary.

2. **High: source semantics and representation content remain insufficiently validated.**

   AES/AON/AAL are absent from the regenerated selection; their earlier defective examples are no longer presented as valid feasibility items. The clean-header filter helps, but does not establish a generally valid extraction method.

   Current formal records provide `x1` and `x2` without explicit operand meanings, periods, or scale. Controlled prose also omits some contextual information needed to interpret the original question. These records are useful internal systems, but the promised formal-input experimental arm is not yet a complete, reviewed stimulus.

   D1 still says “rounded to the nearest unit” for **108.4**, an unchanged decimal display. Its explicit ±0.5 interval is usable as an engineered qualification; the rounding description is misleading.

   **Minimum fix:** approve each source’s question, target, operand definitions, period, unit, and selection predicates. Include those definitions in formal/prose stimuli. Use explicit “within 0.5” wording consistently. Validate the actual prompts across representations.

3. **High: confirmation remains a draft without demonstrated achievable size.**

   The eligibility artifact reports **18 preliminary eligible entries out of 883**, before completed semantic audit. Its count of **25** is the number rejected for arithmetic reconstruction—not the number passing that audit, as the protocol’s screening-budget sentence currently suggests.

   The matched difference-in-differences question is sensible, and the formal-input arm is essential. However, the design still lacks:

   - a numerical power or precision calculation;
   - an achievable independent-group count and screening budget;
   - a D1/D3 weighting and missing-variant policy;
   - a clear primary-model/multiple-model inference policy;
   - constructed derivation and matched coupled/uncoupled controls;
   - a specified capable-model subset and hard call budget.

   **Minimum fix:** define one source-level estimand, its variant weights, and model policy; calculate detectable effects over plausible group counts; then freeze a feasible source/call budget and construct the controls. TAT-QA may be explicitly deferred. It cannot currently be counted as a validated supply of confirmation items.

4. **Moderate: audit repairs remain assertions rather than verified workflow outcomes.**

   [adjudication_status()](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:121) still accepts a repair when the original disappears and an application record contains `reaudited=true`. It checks neither a replacement item nor a completed replacement audit. The test explicitly reaches success without creating either.

   The feasibility review sheet now includes complete contexts: **that truncation problem is fixed**.

   **Minimum fix:** record the replacement item ID, require its completed audit, and check that the approved replacement occurs in the amended scored item and prompt selections. Exercise that actual transition in a test.

5. **Moderate: finish protocol consistency and launch evidence.**

   Amendment 3’s G4 implementation is correct, but `test_g4_blocked_when_confounded()` merely searches the function source for “confounded.” It supplies no behavioral verification. Reports also continue to export outcome summaries despite the protocol saying invalid models’ reasoning errors are not analysed.

   **Minimum fix:** exercise a threshold-passing but confounded example and an unconfounded counterpart; visibly mark invalid report cells and withhold their substantive interpretation. Complete the pending human audit and measured hardware amendment before launch. Hardware feasibility remains **UNVERIFIED**; I did not verify the executor’s GPU-occupancy explanation.

**Novelty positioning**

The defensible candidate is **audited source-document interpretation evaluated through equivalent representations and exact numerical answer sets**. It remains conditional.

- **SHARPSETBENCH** already describes sharp intervals, exact LP endpoints, matched assumption changes, typed extraction plus optimization, and oracle-schema capability checks. Those are supporting infrastructure, not standalone novelty. Full item-level document-grounding overlap remains **UNVERIFIED**. “Non-textual” is an unsafe distinction. [Author description](https://bladedancer957.github.io/)
- **QuestBench** already includes underspecified states requiring no additional information. Identified-despite-gaps is a useful control with precedent. [Paper](https://arxiv.org/html/2503.22674v1)
- **RealFin** occupies financial reasoning with missing premises and unjustified definite answers. Exact remaining numerical information over audited documents is the proposed distinction. [Paper](https://arxiv.org/html/2602.07096v2)
- **Ask, Condition or Abstain** explicitly studies useful behavior beyond refusal, including conditional expressions. Exact set recovery distinguishes the evaluation object, not that broad motivation. [Paper](https://arxiv.org/html/2608.16554v1)

Minimum documentation fix: reconcile the dossier, novelty matrix, delta, and obsolete mathematical specification around that conditional contribution; label superseded descriptions as historical.

**Exactly what is missing for B = 8**

Completed model experiments are unnecessary. The minimum is: a small human-validated feasibility set free of the demonstrated equivalence failures; complete matched stimuli and constructed controls; an achievable numerical study-size/call-budget justification; verified replacement-audit linkage; and consistent conditional novelty documentation. These are substantive remaining requirements, not polishing.

**What must exist for A = 8**

An audited document-derived benchmark; complete frozen evaluations with formal-input and capable-model controls; inspected extraction faithfulness; a substantial finding confirmed on untouched source groups with appropriate paired uncertainty; and a clear manuscript plus reproducible release that distinguishes the contribution from prior work. A successful **SYNTHETIC** pilot alone cannot achieve this.

## Memory Update

- Track evidence fixing the target directly, not only repeated or reconstructible operands.
- Regression: IP/2005’s retained −117 change statement.
- Regression: LMT gross debt minus duplicated negative deduction; fix numeral concatenation.
- Company-year grouping and dev-as-development bookkeeping are fixed.
- Current feasibility set: six groups, 22 items; all remain marked unaudited.
- G4’s strict blocking rule is fixed; its new test is behaviorally vacuous.
- Audit replacement linkage, confirmation controls, power/budget, and hardware measurement remain open.
- SHARPSETBENCH full-text overlap and empirical novelty remain **UNVERIFIED**.
