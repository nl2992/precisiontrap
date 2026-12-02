# FinQA: A Dataset of Numerical Reasoning over Financial Data

Source: papers/extracted/finqa.txt (arXiv 2109.00122v3, 7 May 2022). Chen, Chen, Smiley, Shah, Borova, Langdon, Moussa, Beane, Huang, Routledge, Wang. The extracted text does not print a venue; EMNLP 2021 is from my background knowledge and should be confirmed (papers/manifest.csv lists only the project site and arXiv). "L###" = extracted-text line.

## Read depth
- READ closely: abstract, Sec 1-8, Tables 1-3, Fig 1-4 (L1-L840).
- NOT READ: appendices A-D (DSL grammar, training details, annotation interface), references.

## Task and estimand
Given report text E, table T, question Q, generate an executable program G in a DSL; the answer is its execution (Sec 3, L201-211). DSL: add, subtract, multiply, divide, greater, exp plus table-max/min/sum/average (L229-234); programs up to 5 steps (L343). Estimand is a single number (or yes/no for `greater`). Every question is assumed answerable; no abstention.

## Dataset construction (Sec 4)
8,281 QA pairs over 2,789 report pages from S&P 500 earnings reports (FinTabNet, 1999-2019) (L82-87, Table 1). 11 US-based finance professionals on UpWork write the question, the program and supporting facts (L296-355). Filter: pages with at most one table of at most 20 rows (L283-290). Split 6,251/883/1,147 train/dev/test, no report overlap (L400-403).

## Baselines and metrics
Execution accuracy and program accuracy (symbolic program equivalence) (L248-269). Baselines: TF-IDF single-op, retriever+direct generation, Longformer, seq2seq, NeRd, FinQANet (FinBERT/BERT/RoBERTa) (L558-597). No LLM baselines: it pre-dates the LLM-as-QA era.

## Headline numbers (with location)
- Table 2 (L639-652): FinQANet RoBERTa-large 61.24 exe / 58.86 prog; with gold retrieval 70.00 / 68.76; human expert 91.16 / 87.49; general crowd 50.68 / 48.17; direct generation 0.30.
- Expert quality check on 200 samples: 92.25% and 90.06% execution accuracy; inter-annotator agreement 92.65% exe / 86.76% program (L363-372).
- Breakdown (Table 3, L726-740): table-only 67.38 vs text-only 54.86 vs table+text 43.80; 1-step 67.61, 2-step 59.08, >2-step 22.78; programs with constants 43.88.
- Error analysis (50 cases): 15% retriever, about half of the rest lack finance knowledge, half numerical reasoning (L768-777).
- Program distribution: 59.10% one step, 32.71% two, 8.19% three or more (L426-428).

## Limitations
Only regular table layouts (L217-219); no unit/precision handling beyond constants (Fig 4 example 3: billion vs million); no unanswerable cases; humans are the gold, so there is no machine-verifiable guarantee of uniqueness of answer.

## Relevance to PrecisionTrap
Foundational source for financial numeric QA and the executable DSL idea (program of arithmetic ops over extracted numbers), which is the substrate of any PoT / B3 baseline and for the "typed extraction + deterministic executor" architecture. Its gold programs are point-valued and assume determinacy; a PrecisionTrap variant could reuse FinQA contexts by removing an operand to create BOUNDED/UNBOUNDED variants. FinQA contains no inequality evidence or rounding intervals: a reported "$9,413" is treated as exact.
