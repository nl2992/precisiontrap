[Round 3/5 of an autonomous review loop for PrecisionTrap. Reasoning effort capped at medium by the user.]
Read review-stage/CURRENT_REVIEW_INPUTS.md and the files it lists yourself; executor notes are not evidence. Do not run anything that calls a model. You may run `uv run --frozen pytest -q` equivalents only if process execution is available.
Act as a senior ML/NLP reviewer (ACL/NeurIPS level). Start from the assumption it is broken somewhere; verify, do not trust.
Give TWO scores 1-10, stated honestly:
 (A) TOP-VENUE paper readiness of the project as it stands (no experiments yet exist);
 (B) RESEARCH-PROGRAM readiness at this stage: soundness and rigor of the benchmark design, gold engine, scoring, preregistration/freeze, novelty positioning, and clarity of the path to a publishable result (a stage-appropriate score; do not inflate).
Then: Verdict (ready / almost / not ready) for (B); remaining critical weaknesses ranked; for each the MINIMUM fix; and specifically what must exist for (A) to reach 8. The user's stop rule is: loop ends when the reviewer rates 8/10, so be exact about what is missing.
Check specifically: (1) did the round-1 fixes actually work (read code; look for new defects, esp. schemas.py, scoring.py, runner.py, analysis.py, audit.py); (2) is the novelty positioning vs SHARPSETBENCH/QuestBench/RealFin/Ask-Condition-or-Abstain defensible; (3) pilot gate/design validity; (4) the plan for the document-grounded layer (FinQA/TAT-QA) and the matched representation study.
Scope limits: this is a research-workflow tool, not a security paper; no hash/digest schemes; no speculative machinery; no corner-case obsession; say plainly when something is correct; do not manufacture findings.
End with a Memory Update section (suspicions to track).
