# AnTBench: Can LLMs Spot Data Anomalies That Make Table QA Impossible?

Source: papers/extracted/antbench.txt. Wei, Yang, ..., Wang, Peng, Chen (Zhejiang University). Findings of EMNLP 2026, pp. 21952-21987 (header, L1-2). Peer-reviewed Findings. "L###" = extracted-text line.

## Read depth
- READ closely: abstract, Sec 1-6, Tables 1-5, Limitations start (L1-L850), Appendix A.4 agreement block (L1404-1420), Appendix C.2 mixed-dataset control (L1604-1668).
- SKIMMED/NOT READ: remaining appendices (C.1 explicit anomalies, C.3-C.10, E case studies, training experiment C.9, rule baseline details C.5).

## Task and estimand
Given table T, question Q, instruction I, model outputs answer A or a refusal when anomalies make Q unanswerable (Sec 3.1, L231-265). Task 1 Anomaly Perception (1a strict prompt, 1b permissive: told anomalies may exist, primary); Task 2 Anomaly Detection (explicitly instructed, anomaly definitions given). Estimand is binary: answerable vs "table is corrupt, refuse". No numeric set, no bounds.

## Anomaly taxonomy (Sec 3.2, L266-312)
Knowledge conflict, logical conflict, calculation error (v_target != f(S)), header-name error, duplication. "Verifiable" = identifiable from (H,V) by deterministic rules (L269-272). Calculation error is the analogue of an INFEASIBLE evidence system (stated totals contradict components). It is a pure consistency check, not an interval question.

## Construction (Sec 3.3-3.4, Table 1)
338 validated tables from TableBench, RealHiTBench, LongTableBench, SciGen plus LLM-synthesised tables, 23 domains; 1,571 anomaly instances (L357-374, L404-407, Table 1). One anomaly injected per table copy by Gemini-2.5-Pro, then 9 expert annotators validate four criteria (relevance, verifiability, impact, plausibility) (L386-402). Agreement: 2,055 candidates, 1,529 unanimously accepted, 422 rejected, 104 disputed; initial unanimous agreement 94.9% (Appendix A.4, L1408-1415). Gold = LLM injection + expert consensus. Not an exact solver.

## Baselines and metrics
14 LLMs: Qwen3 (8/14/32B, Max, thinking variants), Gemma-3, Llama3.1, TableGPT2, TableLLM, GPT-5, Gemini-2.5-Pro, DeepSeek-V3.1/R1 (Sec 4.1, L438-447). Task 1: exact match to "refuse" (erroneous tables only); Task 2: F1 of anomaly class on mixed clean+erroneous. Baseline method: Multi-Path Thinker (k plans, execute each, cross-verify, trace source; Sec 5.1, L649-751) vs CoT and Self-Refine (Table 4). LLM-assisted rule baseline on 200 balanced instances: F1 about 50%, 28.57-58.33 by category (L596-601).

## Headline numbers (with location)
- Abstract/Table 2: Gemini-2.5-Pro Detection F1 76.07, Perception EM 19.03; GPT-5 Detection 68.33, Perception 18.40 (L533-534). Abstract names Gemini; the introduction names GPT-5 (L145-152); both are consistent with Table 2.
- Small models (<32B) Perception single digits, e.g. Qwen3-8B 1.53 (Table 2, L518).
- Strict vs permissive prompt: GPT-5 12.28 vs 18.40; Gemini 6.68 vs 19.03 (Table 3, L546-549).
- Multi-Path Thinker: Qwen3-8B 19.61 -> 40.75 detection; GPT-5 68.33 -> 76.54 (L756-768); ablation removal of multi-path generation -12.31, path reasoning -11.77 (Table 5, L786-789). On Perception (excluded from official eval) GPT-5 18.40 -> 62.83 (L812-814).
- Mixed clean/anomalous control (Appendix C.2, Table 7, L1644-1650): Qwen3-8B-Thinking refuses 1.78% of clean vs 2.86% of anomalous tables. Dominant behaviour is "blind compliance", not over-refusal.

## Limitations (L833-849)
Not fully automated; the method is post-hoc and costly; scale limited by manual verification.

## Relevance to PrecisionTrap
- Overlap: the failure "answer anyway from an invalid premise" and the proposed structure of cross-checking with a deterministic rule (calculation-error subtype). Their mixed-set control is the model for PrecisionTrap needing clean/identified matched controls (V9).
- Differences: input is a table with injected inconsistency; label is anomaly present/absent; no numeric answer type, no feasible-set solver, no BOUNDED/UNBOUNDED, no financial-specific focus (finance appears only as motivation). The reference to financial examples is only in intro (L47-48, L116).
- Opposite polarity to FinVerBench: AnTBench finds blind compliance (almost no refusal) while FinVerBench finds over-flagging (95-100% FPR). Different prompts and tasks explain this, but it is a calibration warning for PrecisionTrap: measure both directions.
- Their Multi-Path Thinker is a prompt-level consistency method, not a typed constraint extraction + solver pipeline; it does not compute a sharp answer set.

## Caveats
Task 1 uses erroneous tables only in the main metric, so it cannot detect over-refusal (they add the mixed control only for two Qwen3-8B variants, Table 7). Venue label "EMNLP 2026" is as printed in the extracted header and I have not verified it against the Anthology page.
