from fractions import Fraction as F
from precisiontrap.data.controls import build
from precisiontrap.data.manifest import build_system, naive_width
from precisiontrap.gold.exact import identify

def test_controls_gold():
    items = {i["control"]: i for i in build([(100, 30)])}
    d, u = items["derivation_identified"], items["uncoupled_v10"]
    assert d["gold_cls"] == "POINT" and F(d["gold_lo"]) == 70                                   # requires deriving a = x + y first
    assert u["gold_cls"] == "BOUNDED" and F(u["gold_hi"]) - F(u["gold_lo"]) == 8                # naive width 4k = 8 is sharp
    S, t = build_system("V10", 100, 30); g = identify(S, t); assert g.hi - g.lo == 4            # the coupled twin is tighter than the same boxes
