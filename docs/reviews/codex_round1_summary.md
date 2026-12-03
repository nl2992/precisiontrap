# Codex 6.1 (medium) round 1 review: dispositions (2026-12-03)
Raw review: codex_round1_raw.md (brief: REVIEW_REQUEST_2026-12-03.md). Reviewer could not run code; findings are source-derived. The engine's certificate logic and manifest construction were judged correct.

| # | Finding | Disposition |
|---|---|---|
| 1 | V10 asks for a disclosed total: copyable, no C3 evidence | FIXED: V10 = same target a-b with a joint cap (gold width 4 vs naive 8) |
| 2 | Malformed JSON types / bad B3 coefficients crash the parser | FIXED, plus found by own test: exponent strings like 1e400000000 hang Fraction; numbers are now plain decimals/fractions only |
| 3 | Point answers ignore contradictory upper; units never checked | FIXED: contradiction rejected; unit part of exact-set, exact_numeric_only reported |
| 4 | Unsupported-point rate improves with parse failures | FIXED in reporting: outcome distribution + counts with every rate; G4 text amended |
| 5 | B3 gain does not isolate extraction | ACCEPTED as limit; B3 hand-inspection sample added; gold-constraints arm deferred (budget) |
| 6 | Runner/analysis are stubs; retries and caching unimplemented; benchmark ledger logged after | FIXED: runner.py, analysis.py, run_experiment.py, analyse_results.py; reservation before every attempt; benchmark cap 40 |
| 7 | Audit tooling can drop rows / overwrite / ignore exclusions | FIXED: exact id coverage, no overwrite, applied_exclusions check |
| 8 | V1c confounded with V1 wording; V9 easy | V1c FIXED; V9 derivation case deferred to confirmation |
| 9 | Containment ignores closure; empty intervals accepted | FIXED |
| 10 | Gate thresholds are conveniences | ACCEPTED: counts, per-variant results, partial-only G5, descriptive only |
| Q1 | Contribution conditional; matched representation study over audited document-derived systems is the differentiator | ADOPTED as the next step |
