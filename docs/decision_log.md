# Decision log
- 2026-12-02: repo scaffolded; papers fetched and title-checked (papers/extract_report.csv).
- 2026-12-02: no independent reviewer (ARIS/HKUSTDial/Codex) has been run on NOVELTY_DOSSIER.md. Statuses below are my own critical read and must not be presented as independent.

## Kill criteria
Stop the method claim if: unsupported-point answers are rare (<10% of partial tasks) in >=2 model families; or a tool-using extraction+HiGHS baseline (B7) matches the proposed pipeline within the 2-pt exact-task tolerance (then report as benchmark/diagnostic); or gold bounds cannot be independently reproduced (SymPy/Fraction vertex enumeration) on a 5% audit sample.

## 2026-12-02 Phase 0 literature (reader-reported)
Benchmark claim narrowed to sharp-set gold plus V9; engine exactness claim corrected (tolerance-based). Not independently reviewed yet.
