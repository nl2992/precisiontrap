# Round 6 inputs (repo HEAD on origin/main; read the files yourself)
- Round 2 review: review-stage/round2_raw.md (A=2, B=6 not ready); log: review-stage/AUTO_REVIEW.md
- Changed since round 2 (Amendment 2, configs/pilot/LOCK.json + LOCK.v2.json): src/precisiontrap/{analysis,runner,runner_guard,audit}.py, scripts/{analyse_results,run_experiment,benchmark_hardware,audit,freeze_pilot}.py, tests/unit/{test_runner_analysis,test_audit}.py
- New: docs/document_layer_protocol.md, docs/confirmation_design.md, src/precisiontrap/data/doc_layer.py, scripts/build_feasibility.py, tests/unit/test_doc_layer.py, artifacts/feasibility/{items.jsonl,eligibility.json,review.md} (8 FinQA-dev sources, 27 items; strict eligibility yield 69/883)
- Not done: human audit (user-owned), hardware benchmark (GPU fully occupied by another session's processes: 5.6-7.9 GB used), no model calls, no manuscript.


## Current state (round 7+)
Feasibility set: 1 source (AAPL/2014 p38) / 4 items, independently rated Y/Y/Y by two annotators (JPM excluded after disagreement) from 11 mechanical candidates of 883 dev entries. Spec: docs/development_study_spec.md. Controls: src/precisiontrap/data/controls.py. Older counts above (8 sources, 27 items, 69/883) are obsolete.
