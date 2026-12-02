# PrecisionTrap (Paper 9): plan
## Gates
1. Phase 0: summarise mandatory papers; fill comparison_matrix.csv; independent novelty review.
2. Data: download and validate; hash-pin; freeze splits by independent unit.
3. Phase 1: hardware/throughput benchmark; pilot (200 source problems x 4 variants x 3 model families = 2,400 generations (<=128 tokens). CPU gold validation runs first (done on synthetic seed).).
4. Go/no-go per docs/decision_log.md.

## Done so far
PrecisionTrap gold-validation smoke (CPU, synthetic seed). Tests: tests/unit/test_identify.py (7 tests: point, interval, V9, infeasible, unbounded ratio, aggregate ratio, outer-vs-sharp).

## Next
Paper summaries -> data download/validation -> baseline reproduction -> pilot.

## Phase 0 status 2026-12-02
Benchmark claim narrowed to sharp-set gold plus V9; engine exactness claim corrected (tolerance-based). See NOVELTY_DOSSIER.md. No LLM inference has been run.

Calibration: the reader's 'benchmark claim does not survive' applies to the framing 'underspecified numeracy'. The sharp-set gold, matched variants and the V9 class are still untested and plausibly distinct. Test: a 300-item matched pilot with an oracle-parser/oracle-solver split, after fixing the exactness caveat.
