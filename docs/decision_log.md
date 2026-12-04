# Decision log
- 2026-12-02: repo scaffolded; papers fetched and title-checked (papers/extract_report.csv).
- 2026-12-02: no independent reviewer (ARIS/HKUSTDial/Codex) has been run on NOVELTY_DOSSIER.md. Statuses below are my own critical read and must not be presented as independent.

## Kill criteria
Stop the method claim if: unsupported-point answers are rare (<10% of partial tasks) in >=2 model families; or a tool-using extraction+HiGHS baseline (B7) matches the proposed pipeline within the 2-pt exact-task tolerance (then report as benchmark/diagnostic); or gold bounds cannot be independently reproduced (SymPy/Fraction vertex enumeration) on a 5% audit sample.

## 2026-12-02 Phase 0 literature (reader-reported)
Benchmark claim narrowed to sharp-set gold plus V9; engine exactness claim corrected (tolerance-based). Not independently reviewed yet.

## 2026-12-03 Pilot protocol frozen (draft, pending user sign-off)
Files: docs/pilot_protocol.md, configs/pilot/protocol.yaml (sha256 4948bb285b6cd591...), pilot_items.jsonl, pilot_prompts.jsonl, LOCK.json (hashes of protocol, items, prompts and the gold/schema/render/scoring/manifest/guard code). Enforced by src/precisiontrap/runner_guard.py. No model calls made.
**SUPERSEDES** the 2026-12-02 'Kill criteria' above (B7, 2-pt equivalence): they conflict with the staged plan (benchmark/analysis first; equivalence needs a declared margin and interval analysis). Replaced by the gates in configs/pilot/protocol.yaml.
Gold engine: kill-criterion about independent reproduction is met by exact certificates (src/precisiontrap/gold) plus SciPy cross-checks in tests/unit/test_gold_exact.py.
Open before launch: user sign-off on 24x8 vs 32x6, two-annotator audit (>=60 items), hardware benchmark and precision freeze, novelty rows C1/C2 still open (SHARPSETBENCH full text unavailable).
- 2026-12-03: user confirmed the 24 bases x 8 variants design (default in protocol.yaml). Recorded here, not in protocol.yaml, so the lock is unchanged. artifacts/signoff/pilot_v1.json is NOT created yet: human audit and hardware freeze are outstanding.

## 2026-12-03 Amendment 1 to pilot_v1 (no model calls yet)
Codex 6.1 medium review (docs/reviews/codex_round1_raw.md) found real defects; fixed and re-locked (configs/pilot/LOCK.json, old lock kept as LOCK.v1.json). Summary and dispositions: docs/reviews/codex_round1_summary.md. Autonomy granted by the user the same day: use judgement, ARIS/Codex 6.1 medium, push periodically.

## 2026-12-03 Amendment 2 to pilot_v1 (no model calls yet)
After Codex round 2 (review-stage/round2_raw.md: A=2, B=6 not ready). See configs/pilot/protocol.yaml amendments, LOCK.v2.json. New design docs: docs/document_layer_protocol.md, docs/confirmation_design.md. GPU benchmark deferred while another session's processes hold 5.6 GB of the 8 GB GPU.

## 2026-12-03 annotation round 1 (annotators A=hyt, B=nl)
Pilot audit (64 items): both sheets valid; q1/q2/q3 agreement 1.0 with zero N/Y flags; q4 agreement 1.0 (kappa 1.0, 17% flagged: all V8 inconsistent items and 3 half-unit rounding wordings); q5 exact agreement 75%, within-one 100%, mean 3.17 vs 3.08. 24 rows went to adjudication (13 low naturalness only, 8 intended V8 inconsistency, 3 half-unit tie convention); all proposed as PASS with limitations written in adjudication.csv (PROPOSED by Claude, human confirmation pending).
Exemplar items: AAPL/2014 p38 all Y/Y/Y from both; JPM/2013 p209 disagreement on e3 (netting of securities sold short) -> JPM filing excluded. One exemplar source remains.

## 2026-12-03 round 8 follow-up
Reviewer round 8 (B=7 almost): (1) proposed adjudications were counting as complete -> final verdicts now BLANK (proposals live in final_note); audit_adjudicated is False until a human enters verdicts. (2) Half-unit tie objection (both annotators) -> Amendment 5 changes the V1 template to state the closed 0.5 bound explicitly (9 pilot items changed, 3 of them audited); targeted re-audit sheet artifacts/audit/reaudit_rounding.csv awaits two annotators. (3) status docs reconciled to one source, 66 calls, cap 100.

## 2026-12-04 hardware check
GPU has 8188 MiB total with about 2 GiB held by another session's process (pid 43064), leaving about 6 GiB. Analytic floors: Qwen bf16 6.32 GiB (not ruled out), SmolLM bf16 6.48 GiB (not ruled out), Phi bf16 8.17 GiB (cannot meet the 7.0 GiB rule, needs nf4). bitsandbytes is absent from the linguarisk venv and I will not modify that project's environment. The measured benchmark is postponed until the GPU is free; Phi nf4 additionally needs bitsandbytes installed in a project-local environment.
