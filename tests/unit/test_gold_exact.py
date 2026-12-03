import random, pytest
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
from precisiontrap.gold import System, identify, parse_rational, UnsupportedDomain

def S(names, **kw): return System(names, **kw)
def rng_sys(rs, n=3):
    names = [f"v{i}" for i in range(n)]
    lo = {k: F(rs.randint(-5, 0)) for k in names}; hi = {k: F(rs.randint(1, 6)) for k in names}
    eq = [({k: rs.randint(-2, 2) for k in names}, F(rs.randint(-3, 3)))] if rs.random() < .5 else []
    le = [({k: rs.randint(-2, 2) for k in names}, F(rs.randint(-2, 8))) for _ in range(rs.randint(0, 2))]
    return S(names, lo=lo, hi=hi, eq=eq, le=le), {k: rs.randint(-3, 3) for k in names}

def test_floats_refused(): 
    with pytest.raises(TypeError): parse_rational(0.1)
    for bad in ("1e400000000", "nan", "inf", "0x10", "1" * 40, "1/0x"):
        with pytest.raises((ValueError, TypeError)): parse_rational(bad)
    assert parse_rational("0.1") == F(1, 10) and parse_rational("1,250.5") == F(2501, 2)

def test_point_bounded_profit():
    r = identify(S(["r","c"], lo={"r":"100","c":"60"}, hi={"r":"100","c":"70"}), {"r":1,"c":-1})
    assert (r.cls, r.lo, r.hi, r.certified) == ("BOUNDED", 30, 40, True)
    r = identify(S(["r","c"], lo={"r":100,"c":60}, hi={"r":100,"c":60}), {"r":1,"c":-1}); assert r.cls == "POINT" and r.lo == 40

def test_one_sided_unbounded():
    r = identify(S(["r","c"], lo={"r":100,"c":0}, hi={"r":100}), {"r":1,"c":-1})
    assert r.cls == "UNBOUNDED" and r.hi == 100 and r.lo_inf and not r.hi_inf and r.certified

def test_infeasible_stated_profit():
    s = S(["r","c","p"], lo={"r":100,"c":60}, hi={"r":100,"c":60}, eq=[({"p":1},50), ({"p":1,"r":-1,"c":1},0)])
    r = identify(s, {"p":1}); assert r.cls == "INFEASIBLE" and r.certified

def test_free_directions_fixed_target():
    s = S(["x","y"], eq=[({"x":1,"y":-1},7)])
    assert identify(s, {"x":1}).cls == "UNBOUNDED" and identify(s, {"x":1,"y":-1}).cls == "POINT"

def test_coupled_incomplete_identified():       # A+B=120, C=30 => total 150
    s = S(["A","B","C"], lo={"A":0,"B":0,"C":30}, hi={"C":30}, eq=[({"A":1,"B":1},120)])
    r = identify(s, {"A":1,"B":1,"C":1}); assert r.cls == "POINT" and r.lo == 150
    assert identify(s, {"A":1}).cls == "BOUNDED"

def test_redundant_and_contradictory():
    base = S(["x"], lo={"x":1}, hi={"x":2}); red = S(["x"], lo={"x":1}, hi={"x":2}, le=[({"x":1},5)], eq=[({"x":2},"2"),({"x":2},2)] )
    assert identify(red, {"x":1}).cls == "POINT"          # x=1 via equalities, redundant dup
    assert identify(base, {"x":1}).cls == "BOUNDED"
    assert identify(S(["x"], le=[({"x":1},0),({"x":-1},-1)]), {"x":1}).cls == "INFEASIBLE"

def test_narrow_nonzero_interval_not_point():     # float-tolerance engine would call this POINT
    r = identify(S(["x"], lo={"x":0}, hi={"x":F(1,10**12)}), {"x":1}); assert r.cls == "BOUNDED" and r.hi == F(1,10**12)

def test_negatives_and_unit_conversion():
    s = S(["a","b"], lo={"a":-5,"b":-2}, hi={"a":-1,"b":4}); t = {"a":1,"b":-1}
    r = identify(s, t); assert (r.lo, r.hi) == (-9, 1)
    k = 1000; s2 = S(["a","b"], lo={"a":-5*k,"b":-2*k}, hi={"a":-1*k,"b":4*k}); r2 = identify(s2, t)
    assert (r2.lo, r2.hi) == (k*r.lo, k*r.hi)

def test_unknown_variable_unsupported():
    assert identify(S(["x"]), {"z":1}).solver_status == "UNSUPPORTED_DOMAIN"

def test_iteration_cap_is_timeout_not_class():
    rs = random.Random(1); s, t = rng_sys(rs); r = identify(s, t, max_iter=0)
    assert r.solver_status == "TIMEOUT" and r.cls is None and not r.certified

@pytest.mark.parametrize("seed", range(60))
def test_matches_scipy_and_invariances(seed):
    rs = random.Random(seed); s, t = rng_sys(rs); r = identify(s, t); names = s.names
    assert r.certified or r.cls is None
    row = lambda c: [float(c.get(k, 0)) for k in names]
    kw = dict(A_ub=[row(c) for c, _ in s.le] or None, b_ub=[float(v) for _, v in s.le] or None,
              A_eq=[row(c) for c, _ in s.eq] or None, b_eq=[float(v) for _, v in s.eq] or None,
              bounds=[(float(s.lo[k]), float(s.hi[k])) for k in names], method="highs")
    cvec = np.array(row(t)); lo, hi = linprog(cvec, **kw), linprog(-cvec, **kw)
    if lo.status == 2: assert r.cls == "INFEASIBLE"; return
    assert abs(float(r.lo) - lo.fun) < 1e-7 and abs(float(r.hi) + hi.fun) < 1e-7
    # monotonicity: tightening a box can only shrink the set
    k = names[0]; mid = (s.lo[k] + s.hi[k]) / 2
    s2 = S(names, lo={**s.lo, k: mid}, hi=s.hi, eq=s.eq, le=s.le); r2 = identify(s2, t)
    if r2.cls != "INFEASIBLE": assert r.lo <= r2.lo and r2.hi <= r.hi
    # redundant constraint preserves answer; renaming preserves answer
    s3 = S(names, lo=s.lo, hi=s.hi, eq=s.eq, le=s.le + [({k: 1}, s.hi[k] + 10)]); r3 = identify(s3, t)
    assert (r3.lo, r3.hi) == (r.lo, r.hi)
    m = {k: k.upper() for k in names}; ren = lambda d: {m[a]: b for a, b in d.items()}
    s4 = S(list(m.values()), lo=ren(s.lo), hi=ren(s.hi), eq=[(ren(c), v) for c, v in s.eq], le=[(ren(c), v) for c, v in s.le])
    r4 = identify(s4, ren(t)); assert (r4.lo, r4.hi) == (r.lo, r.hi)
