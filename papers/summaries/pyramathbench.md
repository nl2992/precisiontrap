# PyraMathBench: Evaluating and Improving Mathematical Capability in LLMs

Source: papers/extracted/pyramathbench.txt. Ouyang, Wang, de Melo, He. Findings of ACL 2026, pp. 37481-37511 (header L1-2). Peer-reviewed Findings. "L###" = extracted-text line.

## Read depth
- READ closely: abstract, Sec 1-5, results tables, Sec 6 tables 3, 7-9 (L1-L620, L840-1010).
- SKIMMED: SOLVE/IRPO method description (L620-840), grep scan of the rest for "unanswerable/underspecified/rounding/interval".
- NOT READ: appendices A-G (subtask prompts, IRT, reward design, data construction detail).

## Task and estimand
Hierarchical decomposition of math word problems into 14 subtasks across 4 aspects (Complex Reasoning, Understanding, Calculation, Numerical Parsing; Fig 1/2, L162-182, L192-254). Answer types: number/list, expression, brief text, multiple-choice (L346-348). The estimand is a point answer; every question is assumed fully specified and answerable.

## Dataset construction (Sec 3)
32,505 questions from 7,404 MWPs from six sources (ASDiv, alg514, Dolphin18K, SVAMP, TAT-QA, MathVista) (L261-265, L289-296). Six annotators with high-school math; answers from different experts scored against each other and discarded if score < 90 (L270-280). TAT-QA tables rendered as images for multimodal tasks (L278-280). Floating answers rounded to six decimals (L285-286).

## Baselines and metrics
11 LLMs zero-shot CoT, 3 samples each (L315-332). Score(y,yhat) = 100 if |yhat-y| < 1e-4, 0 if undefined, else max(0, 100 - 1e4*|yhat-y|/max(1,y,yhat)); a 1% relative error scores 0 (Eq. 1, L333-358). Math-Verify for expressions; MathBERT cosine >= 0.9 for text (L357-372); human agreement 98.5% accuracy, Pearson 0.94 (L370-372).

## Headline numbers (with location)
- Table 1 (L416-441): DeepSeek-R1 MWP 93.1, QA 87.7; GPT-4o MWP 92.1; Claude-opus-4.6 91.8, QA 87.4, TD 97.8; Unit Conversion: R1 78.6, Claude 82.7.
- Table 2 (L443-447): MLLMs on NR/VDQ/OC low, GPT-4o 12.3 / 6.6 / 1.9.
- Pearson of subtask with MWP: QA 0.94, ES 0.92, Arithmetic 0.90 (L547-549).
- Tool calling (Table 3, L841-849): Qwen-2.5 default 91.1, plain tool module 82.8, SOLVE 95.8, SOLVE+IRPO 96.1 (the abstract's "5.0 improvement" is relative to the default LLM: 91.1 -> 96.1, matching 5.0 only for Qwen-2.5).
- Plug-and-play tool use hurt: 91.1 -> 82.8 (L858-861).

## Limitations (L978-1003)
Subtask decomposition is not unique; English only; SOLVE/IRPO tuned for MWP.

## Relevance to PrecisionTrap
Low conceptual overlap. Useful only for: (1) a documented relative-error scoring convention with explicit rounding (six decimals; 1e-4 tolerance), which is the opposite of an exact rational check; (2) a cautionary result that naive tool use can lower accuracy (parsing and format failures), relevant to any pipeline baseline (B3/B4) PrecisionTrap runs; (3) the decomposition idea (parsing vs reasoning) that PrecisionTrap's oracle-parser/oracle-solver split echoes. No underspecification, no abstention, no bounds.

## Caveats
It is a general math benchmark; it should be cited as numeric-capability context, not as a competitor. The 5.0-point headline compares against a 91.1 default for Qwen-2.5 only; Llama-3.1-8B gains 3.8 (72.3 -> 76.1).
