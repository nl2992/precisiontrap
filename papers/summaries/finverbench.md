# FinVerBench: Benchmark Validity and Calibration in LLM Financial Statement Verification

Source: papers/extracted/finverbench.txt (arXiv 2605.29586v1, 28 May 2026; single author Silu Panda). "L###" = line number in the extracted text.
Venue status: arXiv preprint only. No peer-reviewed venue stated. Treat as unreviewed.

## Read depth
- READ closely: abstract, Sec 1-5, 6.1, 6.4-6.6, 7, 8 (L1-L1480), Tables 1-11 as extracted.
- SKIMMED: 6.2-6.3 (statistics, McNemar), Figures 1-6 (axes only survive extraction).
- NOT READ: appendices A-C (prompts, model IDs, Gemini failure log), anything after L1480.

## Task and estimand
Given balance sheet, income statement, cash-flow statement S, (1) detect whether any accounting constraint c_j in C is violated (binary), (2) localise line items, (3) explain (Sec 3.1, L175-189). Constraint set C is a fixed list of accounting identities (Assets = Liabilities + Equity, NI(IS) = NI(CFS), etc.). Two prompt settings: implicit constraints vs "guided checklist" (L192-196). The quantity is a consistency label, not a numeric quantity with a set of admissible values.

## Dataset construction
- 43 S&P 500 companies from 50 candidates, SEC XBRL Company Facts API; 41/43 company-years in FY2024-26 (Sec 3.2, L204-208).
- Clean statements forced exactly consistent by derived fields (L254-258).
- Error taxonomy: 4 categories, 12 subtypes, 11 instantiated (Table 2, L214-245). One error per instance injected at 6 magnitudes 0.5-20% (Algorithm 1, L268-279; Sec 3.4).
- Corpus: 1,985 instances; 43 clean (2.2%), 1,942 error; 119 "not enough information" positives whose perturbed field is not rendered, excluded from binary metrics (Table 3, L343-377). LLM sample: 108 instances -> 105 observable (43 clean + 62 error), plus an 86-instance balanced split (L384-386, L431-437).
- Gold = construction by injection + programmatic checks (L694-699). No solver, no human audit reported.

## Baselines and metrics
Deterministic rule verifier (15 checked relations; Sec 5.1), 14 complete LLM runs (Claude Sonnet 4/4.6/Opus 4.6, GPT-4.1/5.2/5.4/5.5, DeepSeek V3.2/R1, Qwen3-235B, Llama 4 x2, Gemma 3 27B, MiniMax M2.5), one failed Gemini 2.5 Pro run (40/108 calls failed). Temperature 0 for API models; Codex CLI runs use default decoding (L438-440). Accuracy, precision, recall, F1, FPR, Wilson CIs, McNemar (Sec 3.6).

## Headline numbers (with location)
- Rule verifier: recall 52.8%, FPR 0% at tau=0.01% (Table 4/5, L478-525); by category CL 100%, AE 31.0%, YoY 14.2%, MR 32.0% (Table 5).
- Extending to 30 relations gives recall 100% but FPR 100% (L572-575). This is the partial-observability trap: omitted line items make naive identities false.
- 105-instance diagnostic (Table 6, L902-917): Claude Sonnet 4 acc/prec/rec 100/100/100, FPR 0%; seven runs (GPT-5.5/5.4/5.2 Codex, Opus 4.6, Sonnet 4.6, DeepSeek V3.2, MiniMax M2.5) FPR 100%; GPT-4.1 and DeepSeek R1 FPR 95.3%; Gemma 3 27B 20.9%, Llama 4 Maverick 51.2%, Qwen3 74.4%, Scout 83.7%. "Nine of fourteen" runs show 95-100% FPR (abstract; L882-883).
- Claude Sonnet 4 FPR 0% has Wilson upper bound 8.2% (L919-920, L1357).
- Rounding ablation (Table 11, L1248-1251): Sonnet 4 recall 100.0 -> 79.0, FPR 0.0 unchanged; Qwen3 recall 93.5 -> 83.9 (L1272-1274).
- GPT-4.1 false positive analysis (Table 10, L1212-1219): 39/41 (95.1%) flag real but benign discrepancies; treating simplified statements as complete.

## Limitations stated by the authors (Sec 7.2, L1352-1418)
n=105 for LLMs, 43 clean; single injected error; unrounded decimals leak the label; guided-checklist prompt may induce false positives and the authors do not claim prompt invariance; contamination from SEC filings; text-formatted statements only; 14 of 15 runs mix API and CLI access paths.

## Relevance to PrecisionTrap
- Overlap: (a) financial numbers, (b) partial observability/incomplete line items as the reason LLMs over-flag ("treat simplified statements as complete", Sec 6.4, L1198-1234), (c) rounding sensitivity (Sec 6.5). Their "not enough information" label (119 instances) is exactly an underdetermined/hidden-field class, but it is excluded from metrics and used only as bookkeeping (L1376-1381).
- Differences: answer is a binary/localisation label not a numeric identified set; gold is injection by construction, not an exact solver over a feasible set; no bounded/unbounded distinction; no V9-like item (a quantity that is identified though some inputs are hidden); no pipeline method (only a rule verifier that is a ceiling by construction).
- Direct support for PrecisionTrap's motivation: Sec 6.4 and 7.1 ("a calculator would confirm the arithmetic discrepancy but would not resolve the epistemic question", L1337-1343) argue tools alone do not fix it. This is a threat to the pipeline claim too: a solver with the wrong constraint set reproduces the 30-rule 100% FPR (L572-575).

## Caveats / things to verify
- The author calls CL-D&A "specified" so 11 of 12 subtypes are live (L214-217); Table 3 counts do not allow an independent recomputation of the 1,985 figure (43*47 = 2,021 minus missing CL-Cash).
- Mixed access paths (Codex CLI default decoding vs API temp 0) make cross-model rows not strictly comparable (L438-440).
- Several headline claims rest on one model (Sonnet 4) and one rounded run.
