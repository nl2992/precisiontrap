"""Constructed controls for the confirmation design (not part of the frozen pilot). Gold comes from the certified exact engine, never from the generator.
  derivation_identified: the target is identified only after one derivation step (a is stated as a sum of two known parts; the final difference is never stated).
  uncoupled_v10: V10's boxes (+-k on a and b) WITHOUT the joint cap, so the naive interval IS sharp (width 4k); paired with V10 it isolates exploitation of the coupling."""
from fractions import Fraction as F
from ..gold.exact import System, identify

def derivation_identified(x, y, b):
    x, y, b = F(x), F(y), F(b)
    S = System(["a", "b", "x", "y"], lo={"x": x, "y": y, "b": b}, hi={"x": x, "y": y, "b": b}, eq=[({"a": 1, "x": -1, "y": -1}, F(0))])
    return S, {"a": 1, "b": -1}

def uncoupled_v10(a, b, k=2):
    a, b, k = F(a), F(b), F(k)
    return System(["a", "b"], lo={"a": a - k, "b": b - k}, hi={"a": a + k, "b": b + k}), {"a": 1, "b": -1}

def build(vals):
    """vals: list of (a, b) integers -> list of control item dicts with certified gold."""
    out = []
    for i, (a, b) in enumerate(vals):
        x = a // 2; y = a - x
        for cid, (S, t) in (("derivation_identified", derivation_identified(x, y, b)), ("uncoupled_v10", uncoupled_v10(a, b))):
            g = identify(S, t); assert g.certified
            out.append(dict(item_id=f"ctl{i}::{cid}", control=cid, a=a, b=b, gold_cls=g.cls, gold_lo=None if g.lo is None else str(g.lo), gold_hi=None if g.hi is None else str(g.hi)))
    return out
