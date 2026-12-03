# Review brief: PrecisionTrap (state at origin/main 55be813)
Repo root: C:\Users\nigel\Desktop\ACL-27\precisiontrap. Verify everything from files; executor notes are not evidence.

## Claim under test
Can LMs preserve exactly the numerical information a document supports (sharp answer set: POINT / BOUNDED / UNBOUNDED / INFEASIBLE) when rounding, ranges, dependencies and missing inputs change what is inferable? Intended first paper: benchmark/analysis; solver pipeline is a diagnostic baseline only.

## Prior work read (see docs/novelty_delta.md)
SHARPSETBENCH (homepage abstract only; no paper/code available): sharp identified sets, LP-exact gold, matched one-restriction assumption variants, typed-solver interface; evidence is structured probabilities over 96 synthetic finite populations. QuestBench (pick which variable to ask; MCQ; no numeric sets). RealFin (released data = 542 condition-missing MCQs, mostly conceptual, not numeric; differs from paper). Ask-Condition-or-Abstain (RL method + MPB, 274 math items, gold "[UNCERTAIN]", no finance/docs). Data files inspected under data/external_inspect (gitignored).
Surviving candidate claims: C2 document-grounded financial numerics with linguistic qualification; C3 dependency-sensitive bounds; C4 identified-despite-gaps guard. C1 (sharp-set scoring) and the extract-then-solve pipeline are NOT claimed.

## What is built (all tested, 104 tests)
- src/precisiontrap/gold/exact.py: exact rational two-phase Bland simplex; solver untrusted; certificates (primal+dual, Farkas, ray) re-verified over the original system; certified flag; solver status separate from class. Linear only; ratios excluded.
- data/manifest.py: 8 formal variants of target a-b (V0 complete, V1 rounding closed +-0.5, V1c precision control, V2 asymmetric intervals, V3 missing input nonneg, V8 inconsistent, V9 identified-despite-gaps, V10 coupled sum), exclusion ledger, exact 60/60/180 split by hash rank.
- rendering.py: 3 frames x 3 templates; hidden per-sentence constraint records re-derive the system (consistency test). Prompts B0 direct, B1 abstention-aware, B2 set-aware, B3 constraint-record extraction.
- schemas.py, evaluation/scoring.py: strict parsing, exact-set primary metric (tolerance 0), unsupported-point, false-infeasible, unnecessary-abstain, containment, excess width.
- runner_guard.py + configs/pilot/{protocol.yaml,LOCK.json}: hash-locked protocol, call ledger, hard cap 2500, signoff preconditions.
- audit.py: 64-item two-annotator audit tooling (not yet run by humans). bench.py + scripts/benchmark_hardware.py: precision rule (bf16 if peak<=7 GiB else nf4); analytic mode says Phi-4-mini cannot satisfy bf16.

## Frozen pilot (docs/pilot_protocol.md, configs/pilot/protocol.yaml)
24 discovery bases x 8 variants x 3 families (Qwen2.5-3B, Phi-4-mini, SmolLM3-3B) x 4 arms = 2304 calls, cap 2500. Gates G2-G6 as point estimates. Pilot items are synthetic a-b only: cannot test document grounding; complete-task gate near trivial. Human audit and hardware benchmark outstanding. Not launched; no model calls made.

## Known weaknesses I already suspect
1. Pilot cannot test C2, the surviving novelty claim. 2. Wording is author-written; templates may leak (e.g. B2 prompt hints at rounding/contradiction). 3. All items are a-b; variants are tightly templated, so models may learn the template. 4. Gate thresholds (70%, 10%, 5pp, 10pp) are not derived from power or pilot variance with 24 clusters. 5. Small 3B models may fail trivially, confounding "precision" failures with arithmetic/format failure. 6. V1c and V1 differ in wording beyond the numeric condition. 7. Scoring treats the 'closed' flags strictly: models may write interval endpoints semantically right but flags default; check parse defaults. 8. SHARPSETBENCH is unread beyond its abstract.

## Questions
1. Does a distinct, publishable contribution survive? What is the minimal differentiating experiment against SHARPSETBENCH?
2. Find correctness/validity flaws in the engine, scoring, schemas, guard, or the pilot gates/design that would invalidate conclusions. Read the code.
3. Given the pilot is synthetic a-b only, what are the next experiment steps and the order (document-grounded layer from FinQA/TAT-QA, more structures, confirmation design)? Give a results-to-claims matrix for the pilot outcomes.
Be stern, but do not kill ideas before testing. Say plainly what is correct. Reasoning effort is capped at medium by the user.
