# Novelty delta (gate 1)

Status: **provisional, self-assessed**. Do not claim absence of prior work from a failed search.

## SHARPSETBENCH (read 2026-12-03, homepage only)
Source: bladedancer957.github.io (author homepage, news says accepted EACL2027 main; acceptance not independently confirmed). The "Paper" and "Code" labels have no link targets; **no PDF, arXiv, OpenReview or repo was found, so only the abstract-level description is read.**
- Title: Beyond Abstention: Executable Tests of Sharp Identified Sets and Assumption Sensitivity in Language Models (Wang, Zhang, Song).
- Task: recover the sharp interval compatible with the evidence, and revise it when one identification assumption changes.
- Data: 96 independent finite populations, LP-exact endpoint gold; 336 matched assumption-variant cells over four partial-identification mechanisms (observed probabilities fixed, one restriction added; e.g. randomized-harm + no-harm).
- Metrics: exact-set accuracy (main), matched-pair failures, completion-aware unaided endpoint generation.
- Systems: six open checkpoints through a typed-solver interface (route design, extract inert constraint record, trusted optimizer); strong-model check under direct / decomposition / oracle-schema / routed-schema.
- Result: routed exact-set accuracy 0.0-89.3% across checkpoints; both leaders fail every randomized-harm pair after no-harm is added.
- Not retrievable: model names, answer schema, data files, text of items.

**Consequences for PrecisionTrap**
1. Overlap is real and is exactly our core: sharp-set gold via LP, matched one-change variants, exact-set accuracy, inert typed constraint record + trusted solver (our B3). **Drop** any claim on: sharp-set scoring, matched assumption variants as such, typed-record-plus-optimizer pipeline.
2. Apparent difference (to be confirmed): their evidence is structured probabilities over synthetic finite populations (causal/partial-identification); ours is numerical evidence in natural-language documents/tables with linguistic qualification (rounding, "about", ranges), dependency-coupled quantities, and incomplete-but-identified items. Their items seem to be generated populations, not source documents; unverified.
3. Surviving candidate framing: *language-to-evidence precision in financial documents*, i.e. how much of the loss comes from text-to-constraint mapping vs set reasoning. Needs the oracle-constraint vs extracted-constraint split as the central experiment, which their paper may or may not report.
4. Cite and position against it; compare B3 design to theirs; do not name our pipeline as a contribution.

| # | Proposed claim | Closest existing claim | Exact difference to establish | Experiment that shows it | Status |
|---|---|---|---|---|---|
| C1 | Gold = the exact remaining numerical answer set (point / bounded / unbounded / infeasible), certified in rationals | QuestBench (which variable to ask about); RealFin (is a definite answer justified); SHARPSETBENCH (sharp sets, author-described) | Scored object is the set itself, with exactness certificates, not a clarification choice or an answerability bit | Items where abstain/answer metrics score a model fully correct but set-exact score is wrong | **Weakened**: overlaps SHARPSETBENCH on sharp-set exact-set scoring; keep only as supporting infrastructure |
| C2 | Document-grounded items from FinQA/TAT-QA tables and text, linguistic qualification (rounding, "about", "at least") mapped to constraints | SHARPSETBENCH (assumption variants); RealFin (financial premise removal) | Evidence extraction from real documents with human-audited text-to-constraint validity | Formal vs controlled-NL vs document-derived accuracy gap; 60-item two-annotator audit | Open; main surviving candidate (their data appears synthetic; unverified) |
| C3 | Dependency-sensitive bounds: coupled uncertainty where naive interval arithmetic is too wide | Interval arithmetic folklore; SATLM-style solving | Measure whether models exploit dependence; NOT a new solver | Coupled vs uncoupled variants; naive-interval vs exact width | Open |
| C4 | Incomplete-but-identified items guard against blanket abstention | QuestBench "no question needed"; AbstentionBench complete originals; Ask, Condition or Abstain | Exact numeric identified set for identified-despite-gaps items, and the abstention/usefulness trade-off | B1 vs B2 on V9-type items (gate in plan: >=10 pp extra refusal) | Open |
| C5 | Extract-and-solve pipeline | SATLM, Logic-LM, OptiMUS | None. Diagnostic baseline only, not a claim | Oracle-constraints vs extracted-constraints split | Not claimed; SHARPSETBENCH already has this design |

Insufficient on their own: more examples, finance instead of another domain, another exact solver.

Gate: if no row survives a line-by-line read of SHARPSETBENCH, QuestBench, RealFin and Ask-Condition-or-Abstain, pause expansion and reconsider. Next action: obtain the SHARPSETBENCH full paper (ask authors / wait for EACL camera-ready) to check items, answer schema and whether text grounding is present; read QuestBench, RealFin, Ask-Condition-or-Abstain.

## Three closest papers (read 2026-12-03 via arXiv HTML; reader-reported, PDFs not read; numbers unverified)
**QuestBench** (Li, Kim, Wang; arXiv 2503.22674; NeurIPS 2025 D&B per arXiv page). CSP-built underspecification, 1-sufficient only; Logic-Q, Planning-Q, GSM-Q, GSME-Q; model picks which variable to ask (multiple choice); some well-specified items with "not sure". No numeric sets, no document grounding. Gold by construction/search, solver exactness unverified. Results (summary only): GSM-Q ~91-98%, Logic-Q/Planning-Q ~40-50%.
**RealFin** (Dai, Lin, Xie, Wang; arXiv 2602.07096, v2 2026-04-26; Findings ACL 2026 NOT confirmed in arXiv metadata). CFA/CPA-style exam items (not FinQA/TAT-QA), 2,020 multiple-choice questions, premises manually removed, Original/Revised/NOTA formulations, answer = option letter or none-of-the-above; no bounds or identified sets; Revised items reuse original answer as gold. Finding: Revised gains look like matching default assumptions, and NOTA answer accuracy far exceeds reasoning accuracy (e.g. 89.1 vs 20.7 for one model). Reader flagged internal table inconsistencies.
**Ask, Condition or Abstain** (Tong et al.; arXiv 2608.16554; "accepted to EMNLP 2026" per arXiv snippet only). It is an RL training method (ACA-RL) plus MPB, 274 missing-premise math/logic/word problems from DeepScaleR; free text judged by GPT-5 into five behaviors (hallucinate / assume / abstain / condition / ask). Conditional formula is rewarded, but there are no numeric bounds, no gold set, no finance, no document grounding, and no identified-despite-gaps category. Not a benchmark about conditional formulas per se.

**Verdict by claim**
- C1 (exact answer-set gold): none of the three has it; SHARPSETBENCH does (synthetic populations). Not novel alone.
- C2 (document-grounded financial numerics with linguistic qualification): none of the three has numeric evidence-set gold or FinQA/TAT-QA grounding. RealFin is the nearest domain neighbour but is option-letter/NOTA over exam text. **Survives, conditionally on SHARPSETBENCH items being non-textual (unconfirmed).**
- C3 (dependency-sensitive bounds): absent in all three; candidate.
- C4 (identified-despite-gaps): QuestBench has well-specified controls; RealFin Original is a paired control; ACA has none. Exact identified numeric sets for such items are absent. Candidate, but as a guard rather than headline.
- RealFin's NOTA answer-vs-reasoning gap is a direct precedent for "right decision, wrong reason"; our scoring of the exact set must be shown to expose something beyond that gap.
- Do not describe ACA as a conditional-formula benchmark; our proposed formula-equivalence sensitivity should cite it as the closest answer-format precedent.

**Actions**: read the PDFs/GitHub of RealFin and MPB data to confirm item formats and gold; verify venue claims before citing; obtain SHARPSETBENCH text.

## Released data inspected (2026-12-03; files in data/external_inspect/, untrusted, not used for training or scoring)
**RealFin** (github insait-institute/RealFin: README + 2 CSVs, 190 KB). Released: 367 English + 175 Chinese = 542 items, NOT the 2,020 Original/Revised/NOTA set described in the paper. Each item is a question with four candidate "missing conditions", the task being to pick the necessary one. Observations (my reading of samples and simple counts, not an audit):
- Only 17% (EN) / 22% (ZH) of questions contain a digit; no tables; median question 98 / 50 characters. No numeric evidence sets, no bounds. Nothing resembles FinQA/TAT-QA grounding.
- Many items do not look like missing-premise problems at all (e.g. "A 5% return before commissions and fees represents which type of return?" with options net/gross/...; a partnership pass-through question). Only 26 English questions mention "missing" or "assum" wording; 3 of 367 have options that read as conditions. The gold on some items looks arguable. Answer distribution EN: B 132, C 122, A 110, D 3, a skew worth testing for option bias.
- Implication: the released RealFin is a conceptual-knowledge MCQ set, far from numeric identification. It does not threaten C2/C3; the paper-vs-release mismatch is itself worth noting to anyone citing it.
**MPB** (HF ant-intl/MPB_Missing-Premise-Benchmark: MPB.parquet 198 KB, README). 274 items, all `ability=MATH`, `data_source=rbg-bench`; prompt is a single text word problem with a \boxed answer format; `reward_model.ground_truth` is the literal string "[UNCERTAIN]" for sampled items; `extra_info` holds the perturbation analysis and the removed conditions. Roughly 17 of 274 prompts mention money or price terms (loose regex). So: no gold numeric set, no finance focus, no document grounding, no identified-despite-gaps class. The removed-condition annotation could be used to build a conditional-formula sensitivity set, but it is math-contest style.

**Net effect**: neither released file overlaps with numeric answer-set gold over financial documents. The overlap risk with SHARPSETBENCH is unresolved (full text unverified), and other unreleased or unread work may overlap too; no categorical novelty claim is made.


## Status note (round 4)
The defensible candidate contribution is audited source-document interpretation evaluated through equivalent representations with exact numerical answer sets. It is conditional on SHARPSETBENCH item-level overlap (UNVERIFIED). Statements elsewhere that treat SHARPSETBENCH as 'non-textual' or as the only unresolved overlap are HISTORICAL and superseded by this note.
