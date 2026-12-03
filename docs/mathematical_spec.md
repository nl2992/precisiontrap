> STATUS (round 6): the gold engine is now `src/precisiontrap/gold/exact.py` (exact rationals, primal/dual, Farkas and recession-ray certificates re-verified over the original system; linear, non-strict, real-valued only; ratios excluded). `methods/identify.py` (SciPy, tolerance-based, ratios) is DEPRECATED and described below only as history.

# Mathematical specification

**Gold engine (src/precisiontrap/methods/identify.py).** Linear evidence (boxes, equalities, inequalities) over exact Fractions; endpoints from SciPy HiGHS LPs; ratios by Charnes-Cooper when the denominator is bounded away from 0. LP outputs are *not* certified: each finite endpoint's vertex is re-checked exactly in rationals (`witness_ok`) and only then labelled sharp. Naive interval arithmetic is returned only as an `interval_outer` bound (labelled outer, ignoring dependency). Not yet done: exact rational simplex / dual certificates, nonlinear targets, SymPy cross-check, endpoint attainability beyond vertex witnesses.

I(D)={f(x): x in X(D)}. Classes: POINT, BOUNDED, UNBOUNDED, INFEASIBLE. The identified set is distinguished from its interval hull (equal for convex X and linear f; may differ for disconnected sets, out of first-release scope).

**Exactness caveat (2026-12-02):** gold bounds come from floating-point HiGHS; witnesses are rationalised with `limit_denominator(10**6)` and checked with a 1e-7 tolerance; ratio witnesses are not checked; POINT vs BOUNDED uses a float tolerance. Results are 'solver bounds with a tolerance-checked witness', not certified sharp identification, until exact rational certificates are implemented.
