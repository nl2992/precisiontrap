# QuestBench: Can LLMs ask the right question to acquire information in reasoning tasks?

Source: papers/extracted/questbench.txt (arXiv 2503.22674v2, 24 Oct 2025). Li, Kim, Wang (Google DeepMind/MIT). The paper states a shorter version appears in NeurIPS 2025 Datasets and Benchmarks (L83). "L###" = extracted-text line.

## Read depth
- READ closely: abstract, Sec 1-6, Tables 1, 2, 5, 6, 7 (L1-L840).
- SKIMMED: Table 3/4 and Fig 4 (difficulty axes, L602-646).
- NOT READ: appendices B-E (construction details, prompts, qualitative examples, Table 8 well-specified accuracies).

## Task and estimand
Formalises reasoning problems as a CSP <X,D,C,A,y> (Sec 3.2, L204-213). A problem is underspecified iff constraints and assignments do not make the target y Known (Def 3.1, L224-227). A set of variables is "sufficient" if knowing it determines y (Def 3.2); a 1-sufficient CSP needs exactly one extra variable (Def 3.3). Task: multiple-choice, choose a variable to ask about (or "No questions needed") (Sec 4, L275-277). They separate underspecification from semantic ambiguity (Sec 3.1, L191-202).
This is the closest formal relative of PrecisionTrap's identification question (is y determined by the evidence?), but only the binary determined/not-determined plus "what to ask".

## Construction (Sec 4, Table 1)
- Logic-Q: 1,150 tasks from SimpleLogic, propositional Horn rules, new assignments built so exactly one proposition is missing (L286-381).
- Planning-Q: 7,500 Blocks World problems, partial initial state; mix of 1-sufficient and well-specified (answer "No questions needed") (L452-457).
- GSM-Q 23,642 / GSME-Q 6,590 tasks from GSM-Plus distractor setting, 21 human annotators translate word problems to CSPs, then remove one needed variable plus distractors (L462-482). Evaluation on subsets of 288 (GSM-Q) and 151 (GSME-Q) tasks (L488-489).
- Gold = exact search (brute force/backward search) over the CSP. Choosing any sufficient variable counts as correct (L243-244). Domains are boolean (Logic/Planning) or simple algebra (GSM); no inequalities, no intervals.

## Baselines and metrics
Zero-shot, CoT, 4-shot on o1-preview, Gemini 2.0 Flash Thinking, Claude 3.5 Sonnet, GPT-4o, Gemini 1.5 Pro/Flash, Gemma 2 2B/9B/27B (Sec 5, L484-491); BFS to fixed depth as an algorithmic reference. Metric: accuracy of choosing a correct question; F1 for the "not sure" class in a mixed well-specified + underspecified set (Sec 5.4).

## Headline numbers (with location)
- Table 2 (L509-538): o1-preview ZS Logic-Q 49.91%, Planning-Q 42.31%, GSME-Q 98.01%, GSM-Q 91.32%; Claude 3.5 Sonnet ZS Planning-Q 7.53%; BFS depth 10 reaches 99.8% / 93.9% on Logic-Q / Planning-Q (L538).
- Abstract/L116-117: models under 50% on Logic-Q and Planning-Q; over 80% (many above 90%) on GSM(E)-Q.
- Well-specified ablation (Sec 5.3, Tables 5-6): filtering to examples the model solves in the well-specified form changes Logic-Q accuracy by under 1.1 points, e.g. Gemini 2.0 FTE 37.4% (Diff 0.0) (L686) -> asking correctly is not implied by solving.
- Underspecification detection (Sec 5.4, L721-729, Table 7): on Planning-Q all models at most 5% better than the Random F1 baseline; Gemini Flash Thinking, Claude 3.5, GPT-4o predict "not sure" on only 1.4%, 4.6%, 0.7% of Planning-Q cases (ZS) vs ground-truth 41.8%.

## Limitations (Sec 6, L776-830)
Only 1-sufficient problems; multiple choice rather than open-ended; no simulated user answering; no cost/ease-of-answer metric.

## Relevance to PrecisionTrap
- Strong overlap in framing: underspecification defined by whether constraints determine the target. This weakens any claim that "underspecified reasoning with a formal gold" is new. PrecisionTrap must position as: (i) numeric answer sets (POINT/BOUNDED/UNBOUNDED/INFEASIBLE) rather than which-variable-to-ask; (ii) real-valued inequality evidence and sharp bounds (LP), where QuestBench is discrete equality/propositional; (iii) rounding/precision as evidence.
- V9-like content (determined despite looking incomplete): Planning-Q contains well-specified instances with a "No questions needed" answer (L452-455) and Sec 5.4 mixes well-specified and 1-sufficient problems. GSM-Q removes distractors, so some information absence is irrelevant. This is a partial precedent; it is not framed around numeric identification from incomplete numeric inputs.
- QuestBench has no BOUNDED class: a partially informative GSM problem (e.g., an upper bound only) is not modelled.

## Caveats
My reading of the Def 3.1 notation is from garbled extraction (L224-227); verify against the PDF before quoting the formal definition. Models are as of 2025-03 and now dated.
