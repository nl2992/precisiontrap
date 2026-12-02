# TAT-QA: A Question Answering Benchmark on a Hybrid of Tabular and Textual Content in Finance

Source: papers/extracted/tatqa.txt. Zhu, Lei, Huang, Wang, Zhang, Lv, Feng, Chua. ACL-IJCNLP 2021 (59th ACL), pp. 3277-3287 (header L1-4). Peer-reviewed main conference. "L###" = extracted-text line.

## Read depth
- READ closely: abstract, Sec 1-4 and error analysis (L1-L742).
- SKIMMED: Sec 5 related work (L743-760 only).
- NOT READ: conclusion, references, any appendix.

## Task and estimand
QA over a hybrid context: a table with row/column headers plus at least two associated paragraphs (L127-129, L204-217). Answer types: Span, Spans, Counting, Arithmetic (Table 2, L343-348), each with a source (Table, Text, Table-text) and a scale (None, Thousand, Million, Billion, Percent; L460-462). Arithmetic answers carry a derivation expression. Estimand: one exact number with scale, or spans. No unanswerable class.

## Dataset construction (Sec 2)
About 500 annual reports; table detection plus PDFBox; keep tables with 3-30 rows and 3-6 columns; about 20,000 candidates, about two thirds discarded for lacking relevant paragraphs (L181-190, L243). About 30 finance-major annotators with a 95% pass test; at least 6 questions per context; two-round verification by 5 verifiers (L273-296). Totals: 16,552 questions, 2,757 hybrid contexts, 182 reports; split 80/10/10 by context: train 13,215, dev 1,668, test 1,669 questions (Table 1, L313-321).

## Baselines and metrics
BERT-RC, NumNet+ V2 (text); TaPas (table); HyBrider (hybrid); TAGOP (proposed) (Sec 4.1). EM and numeracy-focused F1 preserving sign; F1 is 0 unless predicted number times predicted scale equals the ground truth exactly (L551-558). This is a strict exact-match convention for numbers.

## Headline numbers (with location)
- Table 3 (L627-637): TAGOP test EM/F1 50.1/58.0; NumNet+ V2 37.0/46.9; TaPas 16.6/22.8; HyBrider 6.3/7.5; human 84.1/90.8. Abstract states TAGOP +11.1 F1 over the best baseline, and 90.8 human F1.
- Table 4 (L642-646): arithmetic questions EM/F1 42.5/42.5, the weakest type.
- Table 5: operator ablation, 13.4/20.5 dev (span-in-text only) to 55.2/62.7 dev EM/F1 (full) (L661-672).
- Error analysis (Table 6, L705-741, 100 sampled errors): wrong evidence 55%, missing evidence 29%, wrong calculation 9%, unsupported calculation 4%, scale error 3%.
- Composition of questions (Fig 1): word matching 38.06%, composition 19.69%, subtraction 16.17%.

## Limitations stated
Domain knowledge needed for some questions (e.g., gross profit margin) is not integrated (L691-704); 10 operators do not cover every calculation (4% unsupported).

## Relevance to PrecisionTrap
Contributes the scale/units issue (million vs billion) and the exact-match numeric convention that PrecisionTrap should treat as a baseline answer format. Important negative: the task design assumes each question is answerable and the answer unique; there is no mechanism to represent "this ratio is only bounded by what the table shows." It is source material (real report tables) rather than a competitor. Hybrid table+text contexts are natural carriers for text-stated constraints (e.g., "at least", "approximately") that a typed extractor could convert into inequalities, but TAT-QA does not annotate those.
