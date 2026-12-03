**(A) Top-venue paper readiness: 2/10.** No model experiments, independently audited document benchmark, empirical contribution, or manuscript exists.

**(B) Research-program readiness: 7/10. Verdict: almost.** The core implementation is substantially improved. The remaining gap to 8 is semantic validation of the exemplars and completion of the actual development-study package. **The stop rule is not met.**

I inspected the listed source, tests, protocols, and feasibility artifacts directly. I made no model calls or file changes. Test execution failed: `uv` is unavailable and `.venv\Scripts\python.exe` returns “Access is denied.” Passing tests remain **UNVERIFIED**.

**Round-6 weaknesses checked**

| Weakness | Status | Evidence |
|---|---|---|
| JPM average-balance basis and D9 algebra | **FIXED** | `doc_layer.variables()` records average balances; `stimulus()` carries that basis into all three JPM representations. `stimuli.md` renders ordinary equations: `x1 - x2 = 4027` and `x1 - x2 = 262743`. |
| Corrected supply and bounded development budget | **PARTIAL** | Supply is correctly distinguished: 11 mechanical candidates, two retained sources, eight items, zero independently audited sources. Arithmetic is correct: \(2×4×3×2×3=144\), controls \(4×3×2=24\), total **168**. Final arms, controls, and model choices remain unreconciled. |
| Identified-despite-gaps control and coupled/uncoupled pair | **PARTIAL** | The identified control now leaves `a,b` unresolved: `a+b=130`, `c=15`, target `a+b-c=115`. Uncoupled boxes and V10 mathematics are correct. However, model-facing text reveals `Control derivation_identified`; `build()` emits no coupled twin. |
| Stale-prompt audit check and test | **FIXED** | `audit.py` checks removed originals against both items and prompts. `test_audit.py` explicitly leaves a stale original prompt and verifies that it blocks completion. Replacement presence and two passing replacement ratings are also checked. |
| Document protocol and review-input consistency | **PARTIAL** | The protocol correctly calls this a tiny exemplar set and states that quantity/target mapping is supplied. Its opening eligibility rule still describes 2–3-operand chains, contradicting the implemented single two-cell operation. `CURRENT_REVIEW_INPUTS.md` still says eight sources, 27 items, and 69/883 eligibility. |

**The earlier implementation fixes largely worked.**

- `schemas.py` handles the previously identified malformed kinds, contradictory point bounds, empty intervals, and malformed extraction coefficients correctly.
- `evaluation/scoring.py` enforces units for numerical exact-set credit and respects finite endpoint closure in containment.
- `runner.py` correctly consumes interrupted reservations through the retry allowance and avoids regenerating completed outputs.
- `analysis.py` restricts G3 to V1/V2/V3; the CLI rejects incomplete or duplicate grids; reporting uses 10,000 bootstrap samples and exports the declared summaries.
- G4 now blocks the specified confounded outcome pattern. Truncation-invalid gates and report interpretation are explicitly marked.
- Audit completion reads existing adjudication instead of overwriting it. Benchmark accounting now reserves once per generation attempt.
- The exact engine’s primal–dual, Farkas, and recession-ray verification conditions are appropriate. I found no demonstrated wrong-gold defect in its supported linear domain.

The pilot remains valid as an **exploratory SYNTHETIC diagnostic**. V0 checks basic arithmetic/interface operation; V9 checks use of a disclosed relation. Neither establishes broad reasoning competence. V10 genuinely tests coupling, but its matched uncoupled counterpart must be included in the experiment to isolate that effect.

**Remaining weaknesses, ranked, with minimum fixes**

1. **Major: the document layer still lacks independent semantic validation.**

   The two retained sources look plausible after the demonstrated repairs. That is sufficient to retain them as exemplars; I found no justified new exclusion. It does not establish that all supplied document evidence preserves the intended answer sets.

   **Minimum fix:** obtain the protocol’s two independent judgments on all eight items and their actual matched representations; adjudicate competing evidence, target/basis ambiguity, and representation equivalence. Apply any resulting changes before evaluation. Audit the stimuli containing the shared definitions, not only the older review sheet.

   **Requires human annotators.** Automated consistency checks and another author screen cannot replace these judgments.

2. **Moderate: controls are mathematically correct but experimentally incomplete.**

   [controls.py](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/controls.py:21) exposes the diagnostic category in its prompt. Its builder includes the uncoupled item without packaging the coupled twin. The test demonstrates different widths, but that is not a matched model comparison.

   **Minimum fix:** remove diagnostic labels from model-facing text; emit both twins with identical boxes, target, layout, and response instructions, differing only in the joint cap. Give every control a consistent unit/answer specification.

   **Can be completed without human annotators or model calls.**

3. **Moderate: one coherent development specification and a power-consistent expansion rule are missing.**

   [confirmation_design.md](C:/Users/nigel/Desktop/ACL-27/precisiontrap/docs/confirmation_design.md:21) correctly budgets 168 calls as written. A cap of 200 leaves **32 aggregate retry attempts**, with at most two per item; it does not guarantee two retries for every primary call.

   However, the opening design lists extraction from documents, whereas the development arithmetic budgets extraction across all three representations. The document also still says implemented controls are unconstructed. The capable-model subset is unnamed and unbudgeted.

   **Minimum fix:** reconcile final prompts, exact arms, model identities, control pairs, and call counts in one dated development specification. Specify its descriptive outputs and complete-grid requirement.

   Separately, distinguish a **100-group supply milestone** from power for a ten-point effect: the stated approximation requires approximately **196 groups at SD 0.5**, or **385 at SD 0.7**. Two exemplars cannot estimate that variance. State the expansion requirement and descriptive fallback explicitly; TAT-QA contributes **zero demonstrated supply** until validated.

   **Specification and reconciliation can be completed without annotators.** Establishing audited scalable yield subsequently requires them.

**Novelty positioning is defensible only in its narrowed, conditional form.**

The candidate contribution is **audited document interpretation under supplied quantity/target mappings, compared across equivalent representations using exact numerical answer sets**.

- SHARPSETBENCH already describes sharp-set evaluation, exact LP gold, matched restrictions, typed extraction/optimization, and strong-model oracle-schema checks. These cannot carry standalone novelty here. Item-level document overlap remains **UNVERIFIED**. [Author description](https://bladedancer957.github.io/)
- QuestBench already includes partially observed states with determined solutions. Identified-despite-gaps is a diagnostic control with precedent. [Paper](https://arxiv.org/html/2503.22674v1)
- RealFin already occupies financial missing-premise evaluation and unjustified definite answers. The proposed distinction concerns exact residual numerical information and matched document representations. [Paper](https://arxiv.org/html/2602.07096v2)
- Ask, Condition or Abstain already evaluates useful responses beyond refusal. Exact numerical-set recovery supplies the narrower distinction. [Paper](https://arxiv.org/html/2608.16554v1)

The current historical banners appropriately withdraw broader claims. A document penalty would establish a presentation-sensitive performance gap; extraction inspection and formal-input success are needed to substantiate the proposed interpretation.

**Exactly what remains for B=8:** completed independent validation of the tiny exemplar set; neutral, fully packaged controls; and the reconciled, power-consistent development/expansion specification above. Completed model experiments and a large confirmation benchmark are unnecessary for this stage score. **You can complete the engineering and specification work without annotators; you cannot complete the semantic-validation requirement that way.** Human pilot audit and measured hardware freeze also remain prerequisites before scored launch.

**For A to reach 8**, there must be an adequately sized audited benchmark, frozen complete evaluations including capable-model and formal-input controls, inspected extraction faithfulness, a substantial reproducible finding on untouched independent source groups with appropriate paired uncertainty, and a manuscript/release that demonstrates the empirical distinction from prior work. Successful **SYNTHETIC** plumbing checks alone cannot satisfy this.

## Memory Update

- Close the JPM basis, D9 algebra, and stale-original-prompt findings.
- Keep the identified control’s mathematics closed; track diagnostic-label leakage and missing matched packaging.
- Track independent audit of the actual three-representation stimuli.
- Track final arm/model/control counts and aggregate retry allowance.
- Track confirmation power separately from the 100-group supply milestone.
- Two sources demonstrate exemplars, not scalable yield or variance.
- SHARPSETBENCH item-level overlap, TAT-QA feasibility, hardware feasibility, and passing tests remain **UNVERIFIED**.
