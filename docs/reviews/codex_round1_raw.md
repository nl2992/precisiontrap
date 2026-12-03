A potentially publishable benchmark/analysis direction survives, but the current pilot cannot establish it. The strongest candidate is **loss of numerical information during document-to-constraint interpretation**. The present implementation has several fixable scoring and validity problems; I would resolve them before spending the pilot budget.

I inspected the code and frozen artifacts directly. The checkout is at `55be813`, and the frozen files match their lock. No model calls or file changes were made. Process execution was unavailable, so the counterexamples below are source-derived; I did not independently reproduce the reported 104 passing tests.

**Q2 — Correctness and validity findings, ranked by severity**

1. **CRITICAL for C3: V10 does not test dependency-sensitive bound computation.**

   V10 changes the target from `a-b` to `a+b`, then explicitly discloses `a+b`. The question asks for that disclosed total. A model can answer correctly by copying one number without propagating coupled uncertainty. The formal gold is correct, but the proposed interpretation is not. See [manifest.py:35](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/manifest.py:35), [rendering.py:62](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/rendering.py:62), and [rendering.py:66](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/rendering.py:66).

   Keep this as a disclosed-total control if useful. For C3, hold the target fixed and add a relation that tightens a non-singleton interval. For example, with `a,b∈[0,4]`, the target `a-b` has bounds `[-4,4]`; adding `a+b≤2` tightens them to `[-2,2]`. This stays within the existing linear engine.

2. **HIGH: malformed model responses can escape parsing and interrupt evaluation.**

   `parse_response('{"kind":[]}')` reaches membership testing against a set **before** the exception handler, producing an unhandled `TypeError`. Separately, a B3 coefficient such as `"oops"` reaches `Decimal(...)`, whose `InvalidOperation` is outside `record_to_system`’s exception list. These contradict the protocol’s promise that malformed responses become recorded parse failures. See [schemas.py:40](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/schemas.py:40), [schemas.py:81](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/schemas.py:81), and [exact.py:25](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/gold/exact.py:25).

   Validate field types before membership tests and convert expected numeric parsing failures into explicit statuses. Preserve the failed response in the result record.

3. **HIGH: exact-set scoring can accept contradictory answers and wrong units.**

   For `kind="point"`, parsing takes `value` or `lower`, then constructs a singleton without checking the supplied `upper`. Thus an answer with the correct lower bound and a contradictory upper bound can receive exact credit. The scorer never checks `unit`, so the correct numeral labelled “USD” instead of “million USD”—or an unrelated unit—also receives exact credit. See [schemas.py:45](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/schemas.py:45) and [scoring.py:33](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/evaluation/scoring.py:33).

   Reject contradictory point fields. Define the accepted unit convention and either enforce it or explicitly name the endpoint “numeric-set accuracy conditional on the requested unit.” Ignoring units is especially damaging to the proposed financial-document claim.

4. **HIGH for gate interpretation: lower unsupported-point rate can reflect worse outputs.**

   Parse failures retain `unsupported_point=False`, while the denominator includes every partial item. A model that replaces point guesses with malformed outputs therefore improves this rate. False-infeasible responses similarly avoid unsupported-point counts. See [scoring.py:17](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/evaluation/scoring.py:17), [scoring.py:20](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/evaluation/scoring.py:20), and [scoring.py:46](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/evaluation/scoring.py:46).

   This unconditional rate is a defensible descriptive metric, but **G4 alone cannot establish a beneficial precision–abstention trade-off**. Report the full outcome distribution alongside it: exact set, unsupported point, other wrong interval, abstain, false infeasible, parse failure, and truncation. Interpret G4 only with those competing outcomes visible.

5. **HIGH: B3 gains would not identify the failure mechanism.**

   The pilot excludes gold-constraints-to-model, retaining only extracted constraints plus solver and oracle constraints plus solver. Consequently, a B3 advantage can reflect outsourcing arithmetic, endpoint optimization, or answer serialization; it does not isolate text interpretation. See [protocol.yaml:58](C:/Users/nigel/Desktop/ACL-27/precisiontrap/configs/pilot/protocol.yaml:58).

   Moreover, B3 validation checks whether an evidence ID exists, not whether that sentence entails the associated constraint. That is acceptable for an executable baseline, but successful execution is not evidence of faithful extraction. See [schemas.py:73](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/schemas.py:73). Inspect extracted constraints on a fixed sample, including correct final answers.

6. **HIGH before launch: the guard is a helper, not an implemented experiment workflow.**

   The experiment runner and analysis script are stubs. `CallBudget` limits sequential reservations and duplicate primaries, but does not enforce infrastructure-only retries, two retries per item, output completion, or restart-safe caching. Those protocol requirements remain unimplemented. See [run_experiment.py:1](C:/Users/nigel/Desktop/ACL-27/precisiontrap/scripts/run_experiment.py:1), [analyse_results.py:1](C:/Users/nigel/Desktop/ACL-27/precisiontrap/scripts/analyse_results.py:1), and [runner_guard.py:39](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/runner_guard.py:39).

   The hardware benchmark also logs a generation **after** it finishes and exposes no hard `--max-calls` budget. Failed attempts are consequently absent from that ledger. See [benchmark_hardware.py:46](C:/Users/nigel/Desktop/ACL-27/precisiontrap/scripts/benchmark_hardware.py:46) and [benchmark_hardware.py:78](C:/Users/nigel/Desktop/ACL-27/precisiontrap/scripts/benchmark_hardware.py:78).

   Implement the ordinary serial runner, reserve every attempt before generation, cache outputs once, and distinguish reserved attempts from completed outputs.

7. **MAJOR: the human-audit tooling does not ensure that adjudication changes the scored set.**

   Agreement uses the intersection of annotator IDs, allowing missing rows to disappear. `adjudication_status` accepts an externally supplied item count and reports completion when every verdict is filled—even when verdicts are `repair` or `exclude`. It does not verify that those decisions were applied. Re-running the CLI agreement step also rewrites the adjudication file. See [audit.py:95](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:95), [audit.py:117](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/audit.py:117), and [scripts/audit.py:15](C:/Users/nigel/Desktop/ACL-27/precisiontrap/scripts/audit.py:15).

   Require both complete expected ID sets, preserve completed adjudication, and explicitly apply repairs/exclusions before launch. This is a workflow correctness issue, not a reason for additional security machinery.

8. **MAJOR: wording controls do not support a clean causal interpretation.**

   V1c adds ledger/audit authority and explicit exactness, whereas V1 uses different rounding language. A difference measures that intervention bundle, not specifically resistance to the word “about.” See [rendering.py:25](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/rendering.py:25).

   V9 directly states the requested difference, making it a useful but easy anti-abstention control. See [rendering.py:53](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/rendering.py:53). Add identified-despite-gaps cases requiring a short derivation.

   B2’s mention of rounding and contradictions is legitimate task instruction, not item-specific answer leakage. However, its comparison with B0 measures instruction sensitivity; it should not be described as a pure reasoning comparison.

9. **MODERATE: interval topology is handled inconsistently.**

   Exact scoring correctly rejects open finite endpoints against this closed-domain gold. But containment ignores endpoint closure: `(L,U)` receives containment credit for gold `[L,U]`. An equal-endpoint interval with an open end is accepted and then classified as a point, although it is empty. See [schemas.py:49](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/schemas.py:49) and [scoring.py:30](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/evaluation/scoring.py:30).

   Reject empty interval representations and include endpoint membership in containment. Your suspected default-flag problem is **not** supported: omitted flags default to closed, which agrees with the current gold domain.

10. **MODERATE: gate thresholds are exploratory conveniences, not evidence standards.**

    With 24 bases, G2 requires 17 correct V0 answers; G4’s 10-point increase requires at least three additional V9 abstentions. G5 aggregates easy answer-copying controls with interval tasks, so its overall gain can conceal the relevant failures. See [protocol.yaml:119](C:/Users/nigel/Desktop/ACL-27/precisiontrap/configs/pilot/protocol.yaml:119).

    Report counts, paired differences, and per-variant results. The cluster bootstrap is appropriate for variation over these sampled bases, but it cannot establish generalization beyond the shared templates. Treat “two families pass” as descriptive replication, not statistical independence.

What is correct: the exact engine genuinely uses rational arithmetic, and its primal–dual, Farkas, and recession-ray verification conditions are mathematically appropriate for the supported linear domain. I found no demonstrated wrong-gold defect in that path. See [exact.py:143](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/gold/exact.py:143). Manifest construction excludes uncertified outputs, and splitting keeps variants of each base together: [manifest.py:58](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/manifest.py:58), [manifest.py:74](C:/Users/nigel/Desktop/ACL-27/precisiontrap/src/precisiontrap/data/manifest.py:74).

The hidden sentence records provide a useful implementation consistency check. The code correctly states that they do not validate natural-language entailment. The protocol also correctly labels the pilot exploratory and explicitly excludes C2 conclusions. These are sound foundations.

**Q1 — Contribution and the minimal differentiating experiment**

The contribution remains **conditional and unestablished**. Finance-themed templates alone would not make this publishable at ACL/NeurIPS level.

I checked the [SHARPSETBENCH author-page abstract](https://bladedancer957.github.io/). It already describes sharp intervals, matched assumption changes, exact LP endpoints, typed extraction plus optimization, and an oracle-schema capability check. Thus neither the pipeline nor merely adding an oracle arm differentiates PrecisionTrap. Its full item design and document-grounding coverage remain **UNVERIFIED**. The repository’s own positioning acknowledges this overlap: [novelty_delta.md:16](C:/Users/nigel/Desktop/ACL-27/precisiontrap/docs/novelty_delta.md:16).

The minimal differentiating experiment is a **matched representation study over audited document-derived systems**:

- Present the same evidence as explicit constraints, controlled prose, and a source-document/table context.
- Hold the target and formal feasible set fixed across representations.
- Within each representation, pair precise versus qualified evidence, and unidentified versus identified-despite-gaps cases.
- Compare model answers from gold constraints, model answers from documents, extracted constraints plus solver, and oracle constraints plus solver.

The valuable finding would be a reproducible, qualification-sensitive document penalty despite successful reasoning from equivalent explicit constraints, supported by inspected extraction errors. Merely observing lower accuracy on longer documents would be insufficient.

C3 and C4 can strengthen that analysis as diagnostic slices. Neither is currently established as an independent novelty claim. This respects the dossier’s provisional status: [NOVELTY_DOSSIER.md:6](C:/Users/nigel/Desktop/ACL-27/precisiontrap/NOVELTY_DOSSIER.md:6).

**Q3 — Next experiments, in order**

1. **Repair measurement and execution first.** Resolve the parser/scorer defects, audit lifecycle, caching, attempt accounting, and analysis implementation. Amend the frozen pilot explicitly. Verify adversarial response examples and oracle round-trips without model calls.

2. **Use the synthetic pilot as an instrument check.** Retain its exploratory status. If the existing small models fail V0 or formatting badly, add a small, explicitly budgeted capable-model check before interpreting “precision failures.” Do not spend the whole expansion budget diagnosing basic subtraction or serialization.

3. **Build a small audited FinQA/TAT-QA document layer before generating hundreds more templates.** Start with linear questions involving subtraction, totals, fixed-coefficient weighted sums, and accounting relations. Preserve source context and label edited qualifications as interventions. Do not assign a universal numerical interval to bare “about”; require explicit tolerances or mark ambiguous cases unsuitable for exact gold.

4. **Add genuine structural contrasts.** Include coupled versus uncoupled systems with the same target and nontrivial bounds, plus identified-despite-gaps cases requiring derivation. Hold out wording and structures as well as numeric bases.

5. **Design confirmation from discovery evidence.** Choose one primary paired contrast, estimate its variance at the source-context level, and size confirmation for a stated meaningful effect. Keep all variants and representations of a source together; group related filings where dependence warrants it. Freeze prompts and scoring before accessing untouched confirmation data.

For the current **SYNTHETIC** pilot, use this results-to-claims matrix:

| Pilot outcome | Supported interpretation | Unsupported interpretation / next action |
|---|---|---|
| V0 or parsing performs poorly | Interface/basic competence limits this evaluation | No precision-specific failure claim; repair or check a capable model |
| V0 succeeds; completed partial-item answers collapse to points | Unsupported precision occurs on these controlled tasks | No document-grounding or broad-model claim |
| B1 reduces point guesses and increases V9 abstention, without increased competing failures | Prompt-induced abstention trade-off on this easy control | No general usefulness claim; test derived identified cases |
| B2 solves the partial items | Explicit set instructions work here | This weakens the proposed failure story; test transfer |
| B3 beats prompting | Solver assistance improves end-to-end accuracy | No attribution to extraction and no method novelty |
| B3 fails while oracle constraints plus solver succeeds | Errors arise before or at the solver interface | Inspect extraction, target selection, and parsing separately |
| V10 succeeds | Models use an explicitly disclosed total | No C3 evidence |
| All arms succeed | The synthetic tasks are easy for these systems | No justification for a failure headline; proceed to documents |
| Any pilot pattern replicates across families | Descriptive replication on shared synthetic items | No established novelty or confirmation of C2 |

I would continue the project, but redirect the next substantive experiment toward audited document interpretation. Expanding the current `a-b` template collection would leave the central publishability question unanswered.