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
