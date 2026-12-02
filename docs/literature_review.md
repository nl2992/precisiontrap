# Literature review (Phase 0)

Status: Phase 0 literature pass complete for the seven mandatory papers (per-paper notes in papers/summaries/, matrix in papers/comparison_matrix.csv). The additional search was done with web search plus targeted fetches of arXiv/ACL/NeurIPS pages; it is not an exhaustive database sweep (no OpenReview, PMLR or statistics-journal crawl). Nothing here establishes that prior work is absent: every "not found" means "not found by the queries listed in section 5". Provisional, self-assessed, not independently reviewed.

Evidence labels: READ = full main text read from papers/extracted. FETCHED = abstract or page fetched this session, body not read line by line. SNIPPET = seen only in a search result summary (treat as UNVERIFIED until fetched).

## 1. Landscape

Four strands matter for PrecisionTrap.

1. Financial numeric QA with point answers and the assumption that every question is answerable and determinate: FinQA (EMNLP 2021 per background knowledge; 8,281 QA, 91.16 human execution accuracy, Table 2), TAT-QA (ACL 2021; 16,552 questions, Table 1), MultiHiertt (ACL 2022, SNIPPET). Program-of-thought and similar executors sit on top of these (PoT, SNIPPET). None has an unanswerable or partially identified class. TAT-QA scores a numeric answer as exact only (Sec 4.2).
2. Unanswerable and underspecified QA. General: AbstentionBench (NeurIPS 2025 D&B), UMWP (LREC-COLING 2024), TreeCut (ACL 2025), MiP-Overthinking (arXiv), the Missing-Premise Benchmark of Tong et al. (EMNLP 2026 per arXiv page). Finance: RealFin (Findings of ACL 2026). Formal: QuestBench (NeurIPS 2025 D&B), which defines underspecification as "constraints and assignments do not make the target Known" and scores which variable to ask about.
3. Detection of inconsistent inputs: AnTBench (Findings of EMNLP 2026) and FinVerBench (arXiv preprint, May 2026). These map to the INFEASIBLE class and to the "over-flagging when statements are incomplete" failure.
4. Numeric uncertainty outputs: FermiEval and the overprecision study (both arXiv preprints) score LLM-produced confidence intervals for estimation questions. They concern calibration of a subjective interval, not the set of values consistent with stated evidence.

Neighbouring method literature: LLM-as-parser plus solver (SatLM, Logic-LM, OptiMUS, LPWP / NL4Opt-style auto-formulation; all SNIPPET). Econometrics papers use LLM outputs as noisy measurements inside partial-identification arguments (Chen, Rambachan, Tamer 2026; Chen, Simchi-Levi, Xiong 2026; SNIPPET). They do not test whether an LLM can reason about identification, so I do not count them as competitors, but a reviewer from econometrics may ask.

## 2. Closest competitors and the exact difference

| Work | Task / estimand | Gold verification | Answer type | Method | Difference from PrecisionTrap |
|---|---|---|---|---|---|
| QuestBench (READ) | Is the target determined by constraints? Which one variable to ask | Exact CSP search; sufficient-set definitions (Sec 3.2) | Multiple choice over variables | None proposed; BFS reference | Discrete/boolean/equality domains, no inequalities, no BOUNDED vs UNBOUNDED, no numeric set, no finance, no rounding. This is the paper PrecisionTrap most resembles formally |
| AbstentionBench (FETCHED) | Abstain vs answer, six scenarios incl. underspecified context | Construction (remove context -> abstain), LLM judge 88% on a manual sample | Answer/abstain | System prompt study | Binary decision; "-Abstain" math sets obtained by deleting context; no quantification of what remains known; no bounds |
| RealFin (FETCHED) | Finance exam questions with premises removed; answer, identify missing info, reject options | Two annotators, no agreement figure reported | Multiple choice with NOTA | None | Closest finance competitor. Answer is a discrete option, no solver, no bounds, no V9-like control as a designed class |
| FinVerBench (READ; unreviewed preprint) | Is a statement bundle numerically consistent? | Injection by construction; no human audit | Binary + localisation | Rule verifier | Binary label; "not enough information" items excluded from metrics; shows 30-rule verifier reaching 100% FPR (Sec 5.2) |
| AnTBench (READ) | Refuse when injected anomaly invalidates table QA | LLM injection + 9 experts, 94.9% unanimous initial agreement | Refuse / answer | Multi-Path Thinker (prompt-level) | Inconsistency only (INFEASIBLE analogue); no bounds; no solver |
| TreeCut, UMWP, MiP-Overthinking, MPB (FETCHED abstracts) | Unanswerable math by removing a premise | Synthetic or annotator | Answer / flag / ask / conditional answer (MPB) | RL for MPB | Binary or behavioural; MPB's "conditional answer" is the nearest to bounded answers and is worth reading in full |
| ClinDet-Bench (FETCHED abstract) | Does available information determine a clinical-score judgment? | Built from 16 scoring systems | Judgment / abstain | None | Determinable-despite-incomplete cases exist by design; clinical domain, thresholds not numeric sets |

## 3. Honest view

### (a) Does the benchmark idea survive?

Partly, and only in a narrower form than the current dossier states.

- The claim "a benchmark of underspecified numeracy" does not survive. QuestBench, AbstentionBench, RealFin, TreeCut and UMWP together occupy it, and RealFin is peer reviewed and in finance.
- What I did not find: a benchmark whose gold is the sharp identified set (class plus exact interval) over real-valued linear evidence including inequalities and rounding intervals, with matched variants from one base item, and a designed "identified despite incomplete inputs" class. That is the surviving candidate. Its weakness is that a reviewer can call BOUNDED "QuestBench plus a number". The contribution has to be a behavioural finding that binary abstention benchmarks cannot show, for example: models state a point answer when only a bound is identified; models abstain when a bound or point is in fact identified; abstention prompts raise V9 over-abstention.
- Calibration warning from the two detection papers: AnTBench finds blind compliance (Qwen3-8B-Thinking refuses 2.86% of anomalous vs 1.78% of clean, App C.2) whereas FinVerBench finds over-flagging (seven runs at 100% FPR on clean statements, Table 6). Which failure appears depends on prompt and task, so PrecisionTrap needs both directions measured in every cell and must not tune one prompt.
- Gold validity is a risk: FinVerBench's own result that adding rules turns recall 52.8% into 100% with FPR 100% (Sec 5.2) shows the label depends on the formalised evidence set. PrecisionTrap's gold is exact relative to its evidence encoding, not relative to the text. Human validation of the text-to-evidence mapping on a sample (with agreement statistics) is needed, as AnTBench (94.9%) and FinQA (92.65%) provide for theirs.

### (b) Does the pipeline idea survive?

Weakly as a novelty claim, better as a diagnostic instrument. Typed extraction followed by a deterministic solver is a standard neuro-symbolic pattern (SatLM, Logic-LM, OptiMUS, PoT; SNIPPET-level evidence). FinVerBench argues that tools do not fix the epistemic problem (Sec 7.1) and PyraMathBench found plain tool use lowered Qwen-2.5 from 91.1 to 82.8 (Table 3), so a pipeline win cannot be assumed. The defensible claims are: (i) the restricted DSL with a sharp-answer-set output (class + interval) rather than a point; (ii) the oracle-parser vs oracle-solver split that shows whether errors come from extraction or from set reasoning. If the oracle-parser pipeline wins but the extracted-constraint pipeline does not beat prompting baselines, the paper is a benchmark paper, and that is acceptable.

Implementation caveat to fix before any "exact" claim: in src/precisiontrap/methods/identify.py the witness check `_exact_ok` converts LP vertices with `limit_denominator(10**6)` and accepts a tolerance of 1e-7, so it is a tolerance check in rationals, not an exact certificate; `identify_ratio` returns no witness check at all; POINT vs BOUNDED uses `hi - lo <= tol` on floats; INFEASIBLE/UNBOUNDED rely on HiGHS status codes. The charter already says LP outputs are not certified; it should also say the witness check is tolerance-based. Reviewers reading "exact solver" will test this.

### Minimal experiment that settles both

Build about 300 matched items (base contexts from FinQA/TAT-QA, variants: POINT, BOUNDED, UNBOUNDED, INFEASIBLE, V9) with a human audit of 60 items for the text-to-evidence mapping. Run 2 or 3 models under four prompts on the same items: B0/B1 direct, B8 binary abstention (AbstentionBench-style), a four-class prompt, B5 interval prompt; plus B7 pipeline with extracted constraints and with oracle constraints. Report the 4x4 confusion matrix, point-answers-on-BOUNDED rate, V9 over-abstention, interval containment and sharpness. Predeclared reading:
- Benchmark survives if (1) the binary-abstention baseline hides a measurable share of POINT-for-BOUNDED errors that the four-class scoring exposes, and (2) V9 over-abstention is non-zero and shifts with the abstention prompt.
- Pipeline survives if B7 with extracted constraints beats the best prompting baseline on sharp-set accuracy with a paired bootstrap over base contexts (the statistical unit is the base context, not the variant), and the oracle-parser gap localises the loss to extraction.
- Reproduce QuestBench-style and RealFin-style scoring on the same items as the B9 comparator (adapted, not exact reproduction, and labelled so). Cap calls with a hard --max-calls and ledger entry per the project budget rules; I have not set the numbers.

## 4. V9-style items elsewhere: what exists

"Identified despite incomplete inputs" has partial precedents, none with an exact numeric identified set:
- QuestBench Planning-Q includes well-specified instances whose correct choice is "No questions needed", and Sec 5.4 mixes well-specified with 1-sufficient problems (READ, L452-455, L677-681). GSM-Q also removes irrelevant distractor variables (L469-479).
- ClinDet-Bench defines determinable cases where information is incomplete but the conclusion cannot change (FETCHED abstract; a follow-up, arXiv 2610.25819, argues factor coverage and determinability are correlated by construction).
- AbstentionBench pairs each abstain item with its original answerable item (FETCHED), but the answerable item is complete, not incomplete-yet-determined.
- FinVerBench's clean statements are consistent despite omitted line items, and models flag them anyway (Sec 6.4, READ).

I did not find a numeric benchmark whose V9-type items are certified by solving for the identified set. Absence from my searches is not evidence of absence.

## 5. Missed prior work found (title, authors, venue, year, URL, overlap)

Status key as above. URLs are the ones I fetched or that search returned.

| # | Work | Venue / year | URL | Overlap | Status |
|---|---|---|---|---|---|
| 1 | AbstentionBench: Reasoning LLMs Fail on Unanswerable Questions. Kirichenko, Ibrahim, Chaudhuri, Bell | NeurIPS 2025 Datasets & Benchmarks (proceedings page confirms track) | https://arxiv.org/abs/2506.09038 ; https://proceedings.neurips.cc/paper_files/paper/2025/hash/fb122bfc3f0127a94ded048b5b03496f-Abstract-Datasets_and_Benchmarks_Track.html ; https://github.com/facebookresearch/AbstentionBench ; https://huggingface.co/datasets/facebook/AbstentionBench | 20 datasets, 6 scenarios incl. underspecified context; GSM8K-/GPQA-/MMLU-Math-Abstain remove context; reasoning fine-tuning lowers abstention about 24% (Sec 4.3); no numeric bounds (Sec 3). The arXiv abstract page itself shows no venue | FETCHED (HTML first 100k of 157k chars) |
| 2 | RealFin: How Well Do LLMs Reason About Finance When Users Leave Things Unsaid? Dai, Lin, Xie, Wang | Findings of ACL 2026, pp. 25050-25080 | https://aclanthology.org/2026.findings-acl.1255/ ; https://arxiv.org/abs/2602.07096 | Finance, premises removed, 2,020 questions (1,178 original, 842 revised), multiple-choice with NOTA; manual gold, no agreement reported | FETCHED (body partly) |
| 3 | ClinDet-Bench: Beyond Abstention, Evaluating Judgment Determinability of LLMs in Clinical Decision-Making. Watanabe et al. | arXiv Feb 2026; ACL 2026 Industry per search result | https://arxiv.org/abs/2602.22771 | Determinable vs undeterminable under incomplete information | FETCHED abstract; venue SNIPPET |
| 4 | When to Stop Asking: Factor Coverage Bias and LLM Determinability Judgments... Watanabe et al. | arXiv Oct 2026 | https://arxiv.org/abs/2610.25819 | Critique of ClinDet-Bench construction | FETCHED abstract |
| 5 | TreeCut: A Synthetic Unanswerable Math Word Problem Dataset. Ouyang | ACL 2025 Main (per arXiv page) | https://arxiv.org/abs/2502.13442 | Paired answerable/unanswerable MWPs; hallucination 64% GPT-4o, 44% o3-mini (worst case) | FETCHED abstract |
| 6 | Benchmarking Hallucination in LLMs based on Unanswerable Math Word Problem (UMWP). Sun et al. | LREC-COLING 2024 | https://arxiv.org/abs/2403.03558 | 5,200 questions, 31 LLMs | FETCHED abstract |
| 7 | Missing Premise exacerbates Overthinking. Fan, Li, Sun, Zhou | arXiv Apr 2025, no venue listed | https://arxiv.org/abs/2504.06514 | Ill-posed math, reasoning models overthink | FETCHED abstract |
| 8 | Beyond Solving Math Quiz: Evaluating the Ability of Large Reasoning Models to Ask for Information. Huang et al. | arXiv Aug 2025, no venue listed | https://arxiv.org/abs/2508.11252 | Incomplete math problems, asking for information | FETCHED abstract |
| 9 | Ask, Condition or Abstain: RL for Missing-Premise Reasoning (MPB, 274 items). Tong et al. | EMNLP 2026 per arXiv page | https://arxiv.org/abs/2608.16554 | "Answer conditioned on the unknown" is adjacent to bounded answers | FETCHED abstract |
| 10 | Don't Take the Premise for Granted (PCBench) | EMNLP Findings 2025 per search listing | https://arxiv.org/html/2505.23715v2 | Premise critique in math | SNIPPET, UNVERIFIED |
| 11 | LLMs are Overconfident: Evaluating Confidence Interval Calibration with FermiEval. Epstein, Winnicki, Sornwanee, Dwaraknath | arXiv Oct 2025, no venue listed | https://arxiv.org/abs/2510.26995 | LLM intervals; nominal 99% cover about 65%; conformal fix | FETCHED abstract |
| 12 | Gauging Overprecision in LLMs: An Empirical Study. Bahaj et al. | arXiv Apr 2025, no venue listed | https://arxiv.org/abs/2504.12098 | Interval-format numeric answers, poorly calibrated | FETCHED abstract |
| 13 | QuantSightBench (prediction intervals); IntervalQA in Autocast | arXiv 2604.15859; 2206.15474 | https://arxiv.org/pdf/2604.15859 ; https://arxiv.org/pdf/2206.15474 | Interval scoring of LLM forecasts | SNIPPET, UNVERIFIED |
| 14 | Partial Identification from LLM Prompts (Chen, Rambachan, Tamer); partial identification with LLM shadow variables (Chen, Simchi-Levi, Xiong) | arXiv 2026 | https://arxiv.org/pdf/2606.15031 ; https://arxiv.org/abs/2602.16061 | LLMs as measurements inside econometric bounds; not LLM reasoning about identification | SNIPPET, UNVERIFIED |
| 15 | Program of Thoughts Prompting. Chen, Ma, Wang, Cohen | TMLR; arXiv 2211.12588 | https://arxiv.org/abs/2211.12588 | PoT on FinQA, ConvFinQA, TAT-QA (baseline B3) | SNIPPET |
| 16 | SatLM. Ye, Chen, Dillig, Durrett; Logic-LM | NeurIPS 2023; Logic-LM arXiv 2305.12295 | https://arxiv.org/abs/2305.09656 ; https://arxiv.org/pdf/2305.12295 | LLM writes spec, solver answers | SNIPPET |
| 17 | MultiHiertt. Zhao, Li, Li, Zhang | ACL 2022, DOI 10.18653/v1/2022.acl-long.454 | https://aclanthology.org/2022.acl-long.454 | 10,440 examples; no unanswerable class mentioned in results | SNIPPET |
| 18 | LLM mathematical reasoning in financial document QA. Srivastava et al. | ACL Findings 2024 per snippet | https://arxiv.org/abs/2402.11194 | Tags "missing information" on FinQA/TAT-QA/ConvFinQA/MultiHiertt | SNIPPET, UNVERIFIED |
| 19 | FailSafeQA (2502.06329); FinTrust (2510.15232, EMNLP 2025 per snippet); FinanceReasoning (2506.05828); FAITH (2508.05201) | various | arxiv.org abs pages as numbered | Financial robustness, trust, rounding-demanding numeric tasks | SNIPPET, UNVERIFIED |
| 20 | Auto-formulation of optimization models: LPWP (2209.15565), OptiMUS, LinearizeLLM | various | https://arxiv.org/abs/2209.15565 | NL to LP then solver; reports infeasibility warnings | SNIPPET |

Queries run (web search, standard/extended): AbstentionBench title; underspecified math word problems; unanswerable financial QA; LLM interval/bounds benchmarks; partial identification with LLMs; PoT finance; MultiHiertt; LLM constraint extraction plus solver; SatLM/Logic-LM; rounding/precision financial tables; missing premise math; determinable-despite-missing; underdetermined systems; unanswerable TAT-QA/FinQA. Not run: OpenReview, PMLR, Semantic Scholar, ACL Anthology full-text search, citation chasing from RealFin/QuestBench follow-ups. The "uncertainty-aware numeric answers" strand got only FermiEval and the overprecision paper.

## 6. Three biggest novelty risks

1. Overlap with the underspecification line, especially RealFin (peer reviewed, finance, premise removal) and QuestBench (formal determinacy with exact gold). Unless a four-class result shows something binary scoring hides, reviewers will read PrecisionTrap as an incremental extension.
2. "Exact deterministic gold" is relative to the evidence encoding and, in the current code, tolerance-based. FinVerBench's 30-rule result shows labels depend on the rule set. Needs a human text-to-evidence audit and a corrected description of the witness check.
3. The pipeline is not novel (SatLM/Logic-LM/OptiMUS/PoT) and may not beat prompting; FinVerBench and PyraMathBench both document tools failing for non-arithmetic reasons. Position it as a diagnostic reference system, not as the headline.
