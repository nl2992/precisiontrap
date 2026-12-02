from fractions import Fraction as F
import numpy as np
from precisiontrap.methods.identify import System, identify, identify_ratio, interval_outer

def S(names, **kw): return System(names, **kw)

def test_v0_point():
    s = S(["a","b"], lo={"a":F(10),"b":F(4)}, hi={"a":F(10),"b":F(4)})
    r = identify(s, {"a":1,"b":-1}); assert r["cls"]=="POINT" and abs(r["lo"]-6)<1e-6 and r["witness_ok"]

def test_v2_interval_bounded_sharp():
    s = S(["a","b"], lo={"a":F(9),"b":F(3)}, hi={"a":F(11),"b":F(5)})
    r = identify(s, {"a":1,"b":-1}); assert r["cls"]=="BOUNDED" and abs(r["lo"]-4)<1e-6 and abs(r["hi"]-8)<1e-6

def test_v9_difference_identified_despite_unknown_levels():
    # x, y unbounded individually; identity x - y = 7 disclosed
    s = S(["x","y"], eq=[({"x":1,"y":-1}, F(7))])
    assert identify(s, {"x":1})["cls"]=="UNBOUNDED"
    r = identify(s, {"x":1,"y":-1}); assert r["cls"]=="POINT" and abs(r["lo"]-7)<1e-6

def test_v8_infeasible():
    s = S(["x"], eq=[({"x":1}, F(3)), ({"x":1}, F(4))]); assert identify(s, {"x":1})["cls"]=="INFEASIBLE"

def test_v3_missing_denominator_unbounded_ratio():
    s = S(["n","d"], lo={"n":F(5),"d":F(0)}, hi={"n":F(5)})
    assert identify_ratio(s, {"n":1}, {"d":1})["cls"]=="UNBOUNDED"

def test_v4_aggregate_unknown_composition_ratio_bounds():
    # total 100 = a + b, a in [20,60]; share a/total
    s = S(["a","b","T"], lo={"a":F(20),"T":F(100),"b":F(0)}, hi={"a":F(60),"T":F(100)}, eq=[({"a":1,"b":1,"T":-1}, F(0))])
    r = identify_ratio(s, {"a":1}, {"T":1}); assert r["cls"]=="BOUNDED" and abs(r["lo"]-.2)<1e-6 and abs(r["hi"]-.6)<1e-6

def test_interval_arithmetic_outer_not_sharp():
    # x - x with x in [0,1]: true set {0}, naive outer bound [-1,1]
    lo, hi = interval_outer(("-", ("var","x"), ("var","x")), {"x": (0, 1)}); assert (lo, hi) == (-1, 1)
    s = S(["x"], lo={"x":F(0)}, hi={"x":F(1)}); assert identify(s, {"x":0})["cls"]=="POINT"
