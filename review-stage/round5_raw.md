**(A) Top-venue paper readiness: 2/10.** There are no model experiments or manuscript establishing an empirical contribution.

**(B) Research-program readiness: 7/10. Verdict: not ready.** The execution infrastructure is substantially improved, but document validity, matched stimuli, confirmation planning, and audit repair verification remain incomplete. **The 8/10 stop condition is not met.** This score does not penalize the project merely for lacking experiments.

I read the manifest and referenced files directly. The manifest is still labelled “Round 4” and contains obsolete artifact counts. Current feasibility artifacts contain **six company-year groups and 21 items**, all marked `unaudited`. Current frozen files match `LOCK.json`. No model calls or file changes were made. Tests remain **UNVERIFIED**: `uv` is unavailable, and the repository Python interpreter cannot start because access is denied.

**Round-4 weaknesses checked**

| Weakness | Status | Evidence |
|---|---|---|
| 1. IP/2005 target statement; LMT concatenation; regenerated feasibility | **PARTIAL** | The specific repairs are correct: `norm_num("-1035 ( 1035 )")` now yields −1035; the reconstruction regression covers LMT’s identity; `target_stated_in_text` rejects the IP/2005 statement; IP/2005 is also explicitly excluded. Neither source remains selected. However, other retained sources fail validity checks below. |
| 2. Source semantics and stimulus completeness | **PARTIAL** | Generated D1 wording now consistently says “within 0.5”; that repair is correct. Formal records still contain anonymous `x1`, `x2` without operand meanings, entity, period, or explicit scale. The protocol still quotes the superseded rounding wording. MRO’s retained question remains semantically unsupported. |
| 3. Confirmation power and budget | **PARTIAL** | The addendum supplies an estimand, approximate detectable effects, supply limitations, missing-variant handling, and a primary-model policy. It correctly withdraws a promised confirmation from insufficient FinQA supply. But its budget arithmetic is wrong, its SD assumption is unjustifiably called conservative, and controls and operational caps remain proposals. |
| 4. Audit replacement linkage | **PARTIAL** | `adjudication_status()` now requires a named replacement in the item selection and two annotator names. It still accepts an inline audit summary without checking completed replacement ratings or the prompt selection. The test demonstrates this remaining shortcut. |
| 5. G4 behavioral test; invalid-cell reporting; Amendment 4 | **FIXED for the requested changes** | The test now exercises confounded and unconfounded examples and checks opposite G4 outcomes. `report()` visibly marks truncation-invalid cells and withholds interpretation. Amendment 4 and archived locks exist. Test execution remains unverified. |
| 6. Novelty reconciliation | **PARTIAL** | The dossier banner and delta’s status note establish a defensible conditional position. However, `novelty_matrix.md` still presents the old sharp-bound/pipeline candidate, and `mathematical_spec.md` still describes the superseded float/ratio engine without a historical label. |

**What is correct**

The round-1 parser/scorer repairs remain correct by inspection: malformed kinds and B3 coefficients become failures; contradictory point upper bounds and empty intervals are rejected; numerical exact-set credit requires the requested unit; containment respects finite endpoint closure.

The exact engine uses rational arithmetic and mathematically appropriate primal–dual, Farkas, and recession-ray certificates. **I found no demonstrated wrong-gold defect in its supported linear domain.** The central problem remains whether the document entails the encoded system.

Runner reservation ordering, interrupted-attempt recovery, completed-output caching, bounded infrastructure retries, complete-grid analysis checks, G3’s declared population, and single-reservation benchmark accounting are implemented correctly. V10 correctly retains target `a-b` and tightens width from eight to four.

The **SYNTHETIC** pilot is a defensible exploratory instrument check. Its gates do not establish scientific importance. V0 remains elementary subtraction, V9 directly discloses the answer, and B3 gains alone cannot isolate interpretation. The protocol now acknowledges these limits.

**Remaining critical weaknesses, ranked, with minimum fixes**

**1. Critical: the retained document set still does not establish representation equivalence.**

I inspected the complete retained contexts in [feasibility items](C:/Users/nigel/Desktop/ACL-27/precisiontrap/artifacts/feasibility/items.jsonl).

| Retained source | Assessment |
|---|---|
| **AAPL/2014/page_38** | Looks plausible for the PPE change. I found no demonstrated competing statement fixing the edited operand. Still requires independent audit. |
| **C/2008/page_102** | **Not clean for D3.** The removed 2007 total capital includes tier 1 capital, whose retained value is 82. Allowing total capital to range from zero ignores that component constraint. The formal upper endpoint for the change is therefore too permissive under the ordinary accounting interpretation. Retained capital ratios also need review. |
| **IP/2009/page_37** | **Invalid D1.** The prose enumerates the operating-profit change: `114 + 114 + 21 + 23 + 14 + 12 − 145 − 67 + 330 = 416`. This equals `433 − 17`, fixing the target despite the qualified table cell. A literal target-numeral screen cannot detect this. |
| **JPM/2013/page_209, question 2** | Looks plausible as trading assets minus trading liabilities. The context specifies **average balances**; retain that meaning explicitly in the other representations. I found no demonstrated redundant reconstruction. |
| **MRO/2011/page_73, question 4** | **Invalid target semantics.** The question asks for cost of goods sold; the encoding subtracts pretax income from discontinued-operation revenues. Revenue minus pretax income is not established as cost of goods sold. Excluding question 2 did not resolve question 4. |
| **PNC/2009/page_46** | **Invalid D1.** The rating shares reconstruct both operands: `100 − 14 − 50 − 34 = 2`, and `100 − 19 − 6 − 72 = 3`. The target remains −1, rather than the encoded `[−1.5, −0.5]`. |

PNC exposes a remaining version of the numeral problem. The duplicate-rendering special case handles negative numbers but not `"14% ( 14 % )"` or `"100% ( 100 % )"`. The fallback removes punctuation and concatenates these into **1414** and **100100**, preventing the ordinary total reconstruction from being recognized. See [normalization](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/doc_layer.py:11).

**Minimum fix:** exclude these demonstrated invalid sources or repair their complete evidence and encodings. Handle duplicated percentage renderings, add focused regressions, regenerate artifacts, and obtain completed independent judgments on a small clean set. Inspect arithmetic explanations and component bounds manually; no general dependency-discovery machinery is required.

**2. High: the matched experimental stimuli remain incomplete.**

The [item builder](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/doc_layer.py:152) stores mathematical bounds but no explicit mapping from variables to source quantities. Controlled prose also drops contextual distinctions such as average balances and sometimes scale. The actual matched prompts have not been demonstrated as complete stimuli.

**Minimum fix:** provide each variable’s quantity, entity, period, unit, scale, and selection meaning; give the same target definition across representations; render the actual prompts; audit those prompts. Update the document protocol to match the corrected D1 wording and current eligibility counts.

**3. High: confirmation is more honest, but still not operational.**

The [power addendum](C:/Users/nigel/Desktop/ACL-27/precisiontrap/docs/confirmation_design.md:15) correctly shows that small group counts detect only large effects. Two corrections are necessary:

- `s = 0.5` is a planning assumption, **not a conservative consequence of bounded rates**. The source-level difference-in-differences can range from −2 to 2. Use development variance or show sensitivity to plausible larger SDs.
- Eight items × four call-bearing arms equals **32 calls per group**, not 96. If 96 represents a different design, enumerate it. The stated 9,600/2,400 totals inherit this inconsistency.

Missing-variant handling now defines an available-variant mixture, but its interpretation depends on which sources have D3. Report that composition and distinguish it from a fixed equal-D1/D3 estimand.

**Minimum fix:** reconcile the call table, specify variance assumptions and achievable audited group counts, construct the promised derivation and matched coupled/uncoupled controls, and name the primary model and capable-model subset before freezing. TAT-QA can remain deferred; it cannot supply an assumed confirmation sample. A clearly bounded diagnostic study is acceptable at this stage, provided the later confirmation path is concrete.

**4. Moderate: replacement audit completion remains partly an assertion.**

In [audit.py](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:136), `replacement_audit={"verdict":"pass","annotators":["A","B"]}` suffices. In the [test](C:/Users/nigel/Desktop/ACL-27/precisiontrap/tests/unit/test_audit.py:55), an existing selected item is named and that summary is supplied; no completed replacement audit or amended prompt selection is established.

**Minimum fix:** look up completed replacement ratings and any adjudication by replacement ID, and verify the approved item occurs in the actual scored item **and prompt** selections. Exercise that transition in the test. Ordinary records are sufficient.

**5. Moderate: finish documentation consistency and launch evidence.**

**Minimum fix:** reconcile the novelty matrix and mathematical specification with the current engine and conditional contribution; refresh the review manifest and stale feasibility counts. Before pilot launch, complete the human audit and measured hardware amendment. Hardware feasibility remains **UNVERIFIED**.

**Novelty positioning**

The defensible candidate remains **audited source-document interpretation evaluated through matched representations and exact numerical answer sets**. It is conditional and unestablished.

- **SHARPSETBENCH** already describes sharp intervals, exact LP endpoints, matched restrictions, typed extraction/optimization, and oracle-schema capability checks. These are supporting infrastructure here. Its item-level document overlap remains **UNVERIFIED**; “non-textual” is not a defensible assumed distinction. [Author description](https://bladedancer957.github.io/)
- **QuestBench** establishes formal underspecification and clarification selection, including reasoning about determinability. Identified-despite-gaps is a useful control with precedent. [Paper](https://arxiv.org/html/2503.22674v1)
- **RealFin** occupies financial missing-premise reasoning and unjustified definite answers. The proposed distinction is exact remaining numerical information over audited source documents. Release discrepancies do not remove the paper’s conceptual overlap. [Paper](https://arxiv.org/html/2602.07096v2)
- **Ask, Condition or Abstain** already evaluates useful behavior beyond refusal, including conditional formulas. Exact numerical-set recovery distinguishes the evaluation object. [Paper](https://arxiv.org/html/2608.16554v1)

**Exactly what remains for B = 8**

Completed model experiments are unnecessary. The minimum is:

1. A small independently audited feasibility set without the demonstrated semantic and equivalence failures.
2. Complete, reviewed matched prompts and the promised constructed controls.
3. A numerically consistent, achievable sample/call plan with justified uncertainty assumptions.
4. Replacement audits linked to completed judgments and actual scored prompts.
5. Consistent current specifications and conditional novelty positioning.

**What must exist for A = 8**

An audited document-derived benchmark; frozen, complete evaluations with formal-input and capable-model controls; inspected extraction faithfulness; a substantial reproducible finding supported on untouched independent source groups with appropriate paired uncertainty; and a clear manuscript and reproducible release distinguishing that finding from prior work. A successful **SYNTHETIC** pilot alone cannot achieve this.

## Memory Update

- IP/2005 and LMT’s negative duplicate rendering are fixed; do not reopen those specific failures.
- Track IP/2009’s prose component sum fixing the target.
- Track PNC duplicated percentage normalization and 100% reconstruction.
- Track C/2008’s retained component bounds under D3.
- MRO question 4 still lacks a valid cost-of-goods-sold interpretation.
- AAPL and JPM question 2 look plausible, pending independent audit.
- G4 behavioral coverage and visible invalid-cell marking are fixed by inspection.
- Replacement audit summaries still lack completed-rating/prompt linkage.
- Confirmation budget arithmetic and SD justification remain open.
- SHARPSETBENCH item-level overlap, hardware feasibility, and test execution remain **UNVERIFIED**.
