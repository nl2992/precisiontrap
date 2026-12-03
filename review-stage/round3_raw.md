**(A) Top-venue paper readiness: 2/10.** No model experiments or manuscript establish an empirical contribution.

**(B) Research-program readiness: 6/10. Verdict: not ready.** Execution and analysis improved substantially, but the feasibility set exposes unresolved validity problems in the proposed central study. **The 8/10 stop condition is not met.**

I read the manifest, listed code, tests, protocols, locks, and feasibility artifacts directly. I made no model calls or file changes. Test execution remains **UNVERIFIED**: `uv` is unavailable, and the repository Python executable returned “Access is denied.”

**Round-2 weaknesses, checked first**

| Weakness | Status | Evidence |
|---|---|---|
| 1. Analysis gates/coverage | **PARTIAL** | `check_coverage()` rejects missing, duplicate, and unexpected keys; G3 correctly restricts to V1/V2/V3; bootstrap defaults to 10,000; declared summaries are exported. Truncation invalidates gates. However, G4 still counts an interpretation-unresolved result as passing, and its new five-percentage-point tolerance for competing errors is undeclared. The promised truncation sensitivity procedure remains absent. |
| 2. Interrupted reservations | **FIXED** | `runner.run()` reads prior attempts and resumes through the remaining infrastructure retry allowance. Three interrupted reservations produce a failure record without a fourth call. Completed outputs remain cached. Tests now exercise these transitions and replace the vacuous reservation-order assertion. |
| 3. Audit lifecycle | **PARTIAL** | The CLI reads existing adjudication without overwriting it, flagged coverage is checked, and exclusions must disappear from the actual item selection. Repair completion still depends only on an unlinked `reaudited=true` assertion; no replacement item or completed replacement audit is checked. The revised test demonstrates precisely that limitation. |
| 4. Benchmark ledger | **FIXED** | `benchmark_hardware.py` now writes one reservation per generation attempt. `run_experiment.py` rejects an unmeasured or mismatched execution precision. Actual hardware feasibility remains **UNVERIFIED**. |
| 5. Document-study design | **PARTIAL** | Protocol, confirmation design, builder, and 27 feasibility items now exist. But several document/formal/prose triples are demonstrably inequivalent; the sample-size and grouping plans are not operational yet. |
| 6. Pilot construct coverage | **PARTIAL** | The narrow pilot interpretation is stated correctly. A derivation-requiring identified control, matched uncoupled control, and capable-model check are named in the confirmation draft but remain unconstructed and unbudgeted. |

**What is correct**

The round-1 parser fixes remain present: non-string kinds, malformed B3 coefficients, contradictory point upper bounds, and empty intervals become schema failures. Numerical exact-set credit checks units, and containment handles finite endpoint closure correctly.

V10 now genuinely tightens uncertainty for the unchanged target `a-b`: width four rather than the box-only width eight. The original disclosed-total objection is resolved.

The exact engine’s primal–dual, Farkas, and recession-ray checks are mathematically appropriate for the supported rational linear domain. I found no demonstrated wrong-gold defect there. **Certification establishes correctness relative to the encoded system; it cannot establish that the document entails that system.**

The exploratory pilot’s base-level grouping and descriptive bootstrap are appropriate. Its thresholds are operational decisions, not evidence of scientific importance. Any **SYNTHETIC** pilot results must retain that qualification.

**Remaining weaknesses, ranked, with minimum fixes**

**1. Critical: retained document information defeats the intended interventions.**

The eligibility check in [doc_layer.py:42](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/doc_layer.py:42) counts repeated numerical values. It does not detect values recoverable from other numbers.

Concrete counterexamples in `artifacts/feasibility/items.jsonl`:

- **ADI/2011/page_81, D1:** the rounded investment total is 26,410, but retained components are 17,187 and 9,223. They sum exactly to 26,410. The document supplies stronger information than the formal interval.
- **AMT/2005/page_85, D3:** the removed 2004 long-term debt is recoverable as `3,293,614 − 138,386 = 3,155,228`. The document therefore supports the exact change 296,048, while the encoded gold is one-sided unbounded.
- **AMT/2005/page_105, D1/D9:** the retained expiration buckets reconstruct the supposedly rounded or separately undisclosed totals.

These are ordinary accounting relationships central to this domain, not obscure corner cases.

**Minimum fix:** manually inspect the complete context for arithmetic reconstruction and other target-relevant restrictions. Exclude unsuitable sources or explicitly edit the supporting evidence as well, then regenerate all representations and gold. Add regression cases for these demonstrated failures. A small clean set is sufficient; a general dependency-discovery system is unnecessary.

**2. High: labels and source programs do not establish semantic equivalence.**

The row/column extraction in [doc_layer.py:51](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/doc_layer.py:51) assumes the first table row is a usable header.

- **AES/2002/page_46:** it produces “third quarter in high $17.84 was 4.61.” The alleged header contains first-quarter data and omits the year distinction needed to interpret the target.
- **AON/2010/page_28:** the prose gives two properties’ occupied areas but drops their 2020 lease-expiry dates. Those dates determine why these properties answer the question.
- **AAL/2015/page_118:** the question asks for operating expenses, while the source program subtracts net income from revenue. The supplied evidence does not establish that identity. Matching the dataset’s executed answer does not validate the question-to-target mapping.

Consequently, the generated labels are **not good enough as a general construction method**, although straightforward year-column cases are readable.

**Minimum fix:** manually approve each source question, target, operand meaning, unit, scale, and period. Preserve selection predicates such as lease expiry across representations. Supply explicit variable meanings in the formal arm. Exclude or transparently rewrite defective source questions before freezing.

**Intervention judgment:** D1’s explicit closed ±0.5 tolerance is a defensible engineered intervention, but “rounded to the nearest unit” is misleading for an unchanged displayed value such as 4.61; use “within 0.5” consistently or change the displayed precision. D3 is valid when the added nonnegativity premise is explicit and no remaining evidence restores or bounds the missing quantity; keyword matching is only a screening heuristic. D9 correctly identifies the stated combination, but currently supplies the answer directly and sometimes leaves both operands reconstructible. It is an easy anti-abstention control, not the promised derivation control.

**3. High: confirmation feasibility, grouping, and power remain unresolved.**

The observed yield is **69/883 = 7.8% preliminary eligible entries**, before semantic audit and company-year deduplication. It is not 69 validated independent sources.

The eight selected pages contain only **seven company-year groups**, because two are AMT/2005. Yet [doc_layer.py:108](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/doc_layer.py:108) stores page-level filenames as groups, contrary to the protocol. Only three selected sources receive D3. A pooled D1/D3 contrast therefore needs an explicit policy for unequal construct coverage.

The protocol also says feasibility uses train and dev remains untouched. The actual artifact uses dev, and the builder defaults to dev. **Dev must now be recorded as development data.** This does not invalidate untouched confirmation elsewhere.

A 7.8% yield makes a modest study plausible but does not establish adequate power for a ten-point effect. Illustratively, 300 candidate entries would require screening roughly 3,840 entries at this preliminary rate, before further exclusions; variants do not increase independent sample size.

**Minimum fix:** reconcile split documentation with actual use; group by company-year across datasets; count usable independent groups and coverage after audit. Define the source-level contrast, D1/D3 weighting, missing-variant policy, and treatment of multiple models. Then provide a numerical power calculation or simulation and a feasible source/call budget. TAT-QA remains an unvalidated extension.

**4. Moderate: audit repair completion is still asserted rather than demonstrated.**

[adjudication_status():136](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:136) accepts a repair when the original item disappears and a record says `reaudited=true`. It does not check which replacement was audited or whether it is selected. The test passes without creating a replacement.

The feasibility review sheet additionally truncates each document at 2,500 characters. Most contexts exceed that length, so the sheet can omit the table, intervention note, or competing evidence that annotators must inspect.

**Minimum fix:** link each repair to its replacement and completed audit, check that replacement in the amended scored selection, and keep item/prompt selections consistent. Render complete contexts for human review. No additional security machinery is needed.

**5. Moderate: interpretation safeguards and confirmation controls need completion.**

In [analysis.py:105](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/analysis.py:105), G4’s warning leaves `passed=true`, and competing-error increases up to five points generate no warning. This weakens the declared interpretation rule.

**Minimum fix:** distinguish the numerical threshold result from its interpretability; do not count unresolved cases as an established trade-off. Remove or preregister the five-point tolerance. Implement the declared truncation sensitivity path, or amend the protocol to invalidate affected cells without promising that procedure.

Before confirmation, construct the derived identified control and identical-box coupled/uncoupled pair, and specify the capable-model subset and hard call budget. The existing pilot may remain narrow.

**Novelty positioning**

The defensible candidate remains **audited, source-derived numerical evidence with matched representation diagnostics**. It is a hypothesis about a contribution, not an established novelty claim.

- **SHARPSETBENCH:** its author description already includes sharp intervals, LP gold, matched restrictions, typed extraction plus optimization, and oracle-schema capability checks. These cannot serve as standalone novelty claims. Full item-level document-grounding overlap remains **UNVERIFIED**. “Non-textual” is not a safe distinction. [Author description](https://bladedancer957.github.io/)
- **QuestBench:** clarification selection differs from exact numerical-set recovery, but it includes partially observed states requiring no further question. Identified-despite-gaps is a useful control with precedent. [Paper](https://arxiv.org/html/2503.22674v1)
- **RealFin:** finance with removed premises and unjustified definite answers is already occupied. Exact remaining numerical information over audited tables is the proposed distinction. [Paper](https://arxiv.org/html/2602.07096v2)
- **Ask, Condition or Abstain:** useful behavior beyond refusal is already explicit. Exact numerical sets could distinguish the evaluation object, not the broad motivation. [Paper](https://arxiv.org/html/2608.16554v1)

Remove the categorical statement that SHARPSETBENCH is the “only” unresolved overlap risk. Update the dossier’s obsolete tolerance-based-engine description, while retaining historical corrections as history.

**Minimum required for (B) to reach 8/10**

Completed model experiments are not required. The minimum is:

1. A small, complete-context, human-validated feasibility set demonstrating genuinely equivalent representations, repaired against the counterexamples above.
2. Correct source grouping and split bookkeeping, plus a numerical study-size justification and feasible call budget.
3. Constructed confirmation controls and an operational matched-study protocol.
4. Audit repair verification and analysis behavior consistent with their declared rules.
5. Consistent, appropriately conditional novelty documentation.

The pending pilot human audit and measured hardware amendment remain launch prerequisites. The already-confirmed 24×8 choice needs no renewed approval.

**What must exist for (A) to reach 8/10**

An audited document-derived benchmark; complete frozen evaluations including formal-input and capable-model controls; extraction-faithfulness inspection; a substantial finding supported on untouched source groups with adequate uncertainty estimates; and a clear manuscript plus reproducible release that differentiates the contribution from prior work. A successful **SYNTHETIC** pilot alone cannot achieve this.

## Memory Update

- Track arithmetic reconstruction, not merely repeated numeral strings.
- Regression cases: ADI total/components; AMT debt/current portion; AMT expiration buckets.
- Track AES header parsing, AON expiry predicates, and AAL question/program validity.
- FinQA dev has been used for feasibility; reserve untouched confirmation groups accordingly.
- Company-year grouping is specified but not implemented in document items.
- Interrupted-reservation recovery and benchmark single-reservation accounting are fixed.
- Repair re-audit remains an unlinked assertion; feasibility review contexts are truncated.
- G4 interpretation flags must affect the conclusion; sensitivity execution remains missing.
- SHARPSETBENCH full-text overlap and empirical novelty remain **UNVERIFIED**.