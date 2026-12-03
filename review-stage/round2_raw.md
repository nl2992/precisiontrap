**(A) Top-venue paper readiness: 2/10.** There are no model experiments, audited document-grounded items, or manuscript. The infrastructure supports a plausible research direction, but no empirical contribution is established.

**(B) Research-program readiness: 6/10. Verdict: not ready.** Round 1 produced substantial improvements, especially in gold construction and scoring. However, execution recovery, analysis, and adjudication still violate important stated requirements. The proposed differentiating study remains insufficiently specified.

**The 8/10 stop condition is not met.** This is not a deduction merely for having no experiments: several remaining problems concern whether the planned experiments would be executed and interpreted correctly.

I read the listed review documents, code, tests, and both locks directly. The current locked files match their recorded values. I made no model calls or file changes. I could not run tests: `uv` was unavailable, the Python launcher found no installation, and the repository interpreter returned “Access is denied.” Findings below are source-verified; passing tests remain **UNVERIFIED**.

**What round 1 actually fixed**

Several fixes are correct:

- `schemas.py` now rejects non-string kinds, contradictory point upper bounds, malformed rational fields, and empty intervals. B3 coefficient errors become schema failures.
- `scoring.py` enforces the requested unit for numerical exact-set credit, reports numerical-only accuracy separately, and correctly handles finite endpoint closure in containment.
- V10 now holds the target at `a-b` and adds a joint cap. Its sharp width is 4 versus box-only width 8. This genuinely tests dependence; it no longer asks models to copy a disclosed total.
- The exact engine’s primal–dual, Farkas, and recession-ray verification conditions remain mathematically appropriate. I found no demonstrated wrong-gold defect in the supported linear domain.
- Variants remain grouped by base for splitting. Base-cluster bootstrapping is appropriate for descriptive variation over these **SYNTHETIC** bases.
- Audit agreement now checks complete expected ID coverage, and adjudication writing refuses accidental overwrite.

The dispositions overstate completion of the runner, analysis, and audit lifecycle.

**Remaining weaknesses, ranked, with minimum fixes**

**1. HIGH — Analysis can report protocol-inconsistent gates on incomplete runs.**

In [analysis.py](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/analysis.py:54), G3 uses every partial item, including V10. The protocol explicitly names V1/V2/V3. That changes its denominator from 72 to 96 items per model: eight unsupported points pass the specified gate but fail the implemented one.

More broadly, `analyse_results.py` accepts whatever output files exist, without requiring the complete expected model × arm × item grid or rejecting duplicate keys. It can therefore analyse a budget-interrupted run despite the explicit prohibition on partial analysis.

Other concrete mismatches:

- `report()` defaults to 2,000 bootstrap samples; the protocol declares 10,000.
- The CLI drops per-variant summaries and most secondary metrics from its printed report.
- Matched-pair accuracy, four-class confusion, and excess-width summaries are declared but absent from the report.
- Truncation rates do not invalidate cells or withhold their gates; the sensitivity procedure is unimplemented.
- G4 returns a bare pass even when the accompanying outcome distribution would invalidate its trade-off interpretation.

**Minimum fix:** validate complete, unique expected coverage before producing gates; implement G3’s declared subset; use the frozen bootstrap setting; export the declared summaries; and mark truncation-invalid or interpretation-unresolved gates accordingly. A simple annotated gate report is sufficient.

**2. HIGH — The runner resumes completed outputs, but cannot recover interrupted reservations.**

In [runner.py](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/runner.py:23), each uncached item starts with a new primary reservation. If a process stops after reserving an attempt but before writing its output, restarting encounters that same item and `CallBudget` rejects its primary as already made.

Thus the claimed restart safety fails for an ordinary process interruption. Completed-output caching is correct; interrupted-attempt recovery is missing.

The tests do not cover that transition. Moreover, the reservation-order assertion contains `or True`, so it verifies nothing.

**Minimum fix:** reconcile existing reservations with completed outputs at startup. Record interrupted attempts explicitly and resume through the declared infrastructure retry allowance, preserving the cap and never regenerating completed responses. Add a test that interrupts after reservation and then restarts.

**3. HIGH — Audit completion still does not establish that repairs or exclusions reached the scored set.**

[adjudication_status()](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:121) treats an audit ID appearing in `applied_exclusions.jsonl` as proof of application. It never checks the frozen item or prompt set. Merely adding that ID can mark an exclusion applied while the excluded item remains scored.

The new exclusion test also does not exercise this path: both sheets are filled identically with clean ratings, producing zero adjudication rows; its `if rows:` block is skipped.

There is an additional routine workflow problem: after humans fill `adjudication.csv`, rerunning `audit.py agree` attempts to recreate it and raises `FileExistsError` before reporting completion. Overwrite protection worked, but the completion command became unusable.

**Minimum fix:** provide a read-existing-adjudication status path; check adjudication coverage against the flagged items; verify exclusions are absent from the actual scored selection and repaired items have been re-audited in the amended selection. Test a genuinely flagged exclusion and repair. No additional security machinery is needed.

**4. MAJOR — Hardware benchmarking double-counts successful generations.**

[benchmark_hardware.py](/C:/Users/nigel/Desktop/ACL-27/precisiontrap/scripts/benchmark_hardware.py:49) writes a reservation before generation, then writes another indistinguishable ledger entry after success. The cap counts lines.

Consequently, 20 successful generations exhaust the nominal 40-call ledger. The documented worst-case 36-generation benchmark cannot complete under that accounting.

**Minimum fix:** count one reservation per attempted generation; distinguish completion information if retained. Verify the accounting without loading a model. Before scored launch, also check that the chosen execution precision matches the hardware amendment rather than accepting an arbitrary `--precision`.

The uncompleted human audit and hardware freeze remain legitimate launch blockers. The decision log already records confirmation of 24×8; that choice need not be requested again.

**5. MAJOR — The publishability-critical document study is a direction, not yet an operational design.**

The matched-representation proposal is sensible, but currently lives chiefly in the previous review and positioning text. There is no implemented FinQA/TAT-QA layer or sufficiently concrete construction protocol.

The difficult question is whether each representation really conveys the same constraints. A source table may retain an exact value elsewhere after a sentence is qualified or a premise removed. Comparing that document with a weakened formal system would measure a construction error.

**Minimum fix for research-program readiness:** produce a small manually constructed feasibility set spanning the intended contrasts, plus a concise protocol specifying:

- eligible linear operations and exclusion criteria;
- source table, surrounding text, units, scale, period, and target;
- original versus edited evidence, with interventions explicitly identified;
- equivalent formal, controlled-prose, and document representations;
- audit of the entire supplied context for competing or redundant information;
- grouping by source document, with related filings grouped where dependence warrants it.

Bare “about” cannot receive an invented universal tolerance. Use explicit tolerances or exclude semantically ambiguous cases from exact gold.

For confirmation, make gold-constraints-to-model an actual planned arm, alongside document-to-model, extracted-constraints-plus-solver, and oracle-constraints-plus-solver. Inspect extraction faithfulness even when the final answer is correct.

**6. MODERATE — Pilot gates remain diagnostic conveniences with limited construct coverage.**

The exploratory designation is correct. The thresholds are acceptable as operational decisions, but they do not establish scientific importance.

V0 checks basic subtraction and formatting. V9 checks use of an explicitly stated answer. Neither establishes that a model can perform the reasoning needed for a broader precision-specific conclusion. V10 is now valid, but comparing it directly with V2 would still change both the boxes and the coupling.

**Minimum fix:** keep the existing pilot’s interpretation narrow. Before confirmation, add a derivation-requiring identified-despite-gaps control, an uncoupled counterpart with V10’s identical boxes, and a small explicitly budgeted capable-model check. Freeze one primary paired representation contrast, a meaningful effect size, and source-level uncertainty analysis before accessing confirmation data.

**Novelty positioning**

The narrowed framing is defensible **as a conditional research hypothesis**, not an established contribution.

- **SHARPSETBENCH:** its author description already covers sharp intervals, exact LP gold, matched restrictions, typed extraction plus optimization, oracle-schema checks, and completion-aware evaluation. Dropping those standalone novelty claims is correct. Full item design and document-grounding coverage remain **UNVERIFIED**. Also, structured probabilities can be expressed in prose: “non-textual versus textual” is an unsafe distinction. The stronger candidate is audited source-document interpretation under matched numerical qualifications. [Author description](https://bladedancer957.github.io/)
- **QuestBench:** clarification selection differs from numerical set recovery, but it already includes partially observed states with uniquely determined solutions. Identified-despite-gaps is therefore a useful control, not a general conceptual novelty. [Paper](https://arxiv.org/html/2503.22674v1)
- **RealFin:** finance plus missing premises is already occupied. Exact remaining numerical information over tables and documents is a more defensible distinction. Its paper describes exam-style Original/Revised/NOTA formulations; the locally available release differs. Release limitations cannot erase the paper’s conceptual overlap. [Paper](https://arxiv.org/html/2602.07096v2)
- **Ask, Condition or Abstain:** useful responses beyond generic refusal are already central to its behavioral evaluation. PrecisionTrap could distinguish itself through exact numerical sets and representation-controlled diagnostics, rather than claiming that broader motivation. [Paper](https://arxiv.org/html/2608.16554v1)

The statement that the “remaining unresolved overlap risk is SHARPSETBENCH only” is too categorical. It is the closest unresolved competitor, but the eventual empirical finding must still differentiate this project from the others.

**What must exist for (A) to reach 8/10**

Code repairs and a successful **SYNTHETIC** pilot would not suffice. An 8 requires:

1. An audited document-derived benchmark with valid matched representations and nontrivial identified, bounded, unbounded, and inconsistent cases.
2. Complete frozen evaluations, including capable-model controls and the formal-input arm needed to interpret document penalties.
3. A substantial, reproducible finding—for example, a qualification-sensitive document penalty despite successful reasoning from equivalent constraints—supported by extraction-error inspection and competing-outcome reporting.
4. Confirmation on untouched source groups, with paired uncertainty estimates and enough independent contexts for the declared meaningful effect.
5. A manuscript and reproducible release whose claims distinguish the contribution from prior work and accurately delimit intervention-based document results.

For **(B)** to reach 8, completed model experiments are not essential. Correct execution and analysis, an adjudication workflow that actually changes the evaluated set, a demonstrated document-construction feasibility set, and a concrete confirmation design are essential.

## Memory Update

- Track interrupted reservation recovery separately from completed-output caching.
- Check G3’s population, complete-grid validation, truncation invalidation, and actual report contents after revision.
- Require an exercised audit repair/exclusion test; the current conditional test skips the claimed behavior.
- Verify one benchmark reservation per generation attempt.
- V10’s gold and dependence interpretation are now correct; do not reopen the disclosed-total objection.
- Track redundant source-document evidence and representation equivalence during FinQA/TAT-QA construction.
- SHARPSETBENCH full-text overlap remains **UNVERIFIED**; neither C2 nor any empirical novelty is established yet.