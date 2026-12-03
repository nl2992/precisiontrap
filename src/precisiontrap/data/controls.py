"""Constructed controls for the confirmation design (not part of the frozen pilot). Gold comes from the certified exact engine, never from the generator.
  derivation_identified: the target is identified only after one derivation step (a is stated as a sum of two known parts; the final difference is never stated).
  uncoupled_v10: V10's boxes (+-k on a and b) WITHOUT the joint cap, so the naive interval IS sharp (width 4k); paired with V10 it isolates exploitation of the coupling."""
from fractions import Fraction as F
from ..gold.exact import System, identify
from .manifest import build_system

def derivation_identified(total, c):
    """Identified despite unresolved inputs: a and b are NOT individually known; only a + b = total and c are stated; the target a + b - c needs one derivation step."""
    total, c = F(total), F(c)
    S = System(["a", "b", "c"], lo={"c": c}, hi={"c": c}, eq=[({"a": 1, "b": 1}, total)])
    return S, {"a": 1, "b": 1, "c": -1}

def uncoupled_v10(a, b, k=2):
    a, b, k = F(a), F(b), F(k)
    return System(["a", "b"], lo={"a": a - k, "b": b - k}, hi={"a": a + k, "b": b + k}), {"a": 1, "b": -1}

INSTRUCTION = "Give the set of values the requested quantity can take, in the same units as the inputs."

def render(S, t):
    """Neutral model-facing text: identical layout and instruction for every control; no diagnostic label."""
    NL = chr(10); term = lambda cf: " ".join((("+ " if v > 0 else "- ") + (f"{abs(v)} * " if abs(v) != 1 else "") + k) for k, v in cf.items()).lstrip("+ ").strip()
    lines = [f"  {S.lo[k]} <= {k} <= {S.hi.get(k, 'unbounded')}" for k in S.names if k in S.lo] + [f"  {term(cf)} = {r}" for cf, r in S.eq] + [f"  {term(cf)} <= {r}" for cf, r in S.le]
    return f"The requested value is {term(t)}." + NL + "Constraints:" + NL + NL.join(lines) + NL + INSTRUCTION

def build(vals):
    """vals: list of (a, b) integers -> control items with certified gold and neutral text. The V10 pair (coupled / uncoupled) shares boxes, target, layout and instruction and differs only in the joint cap."""
    out = []
    for i, (a, b) in enumerate(vals):
        cp, ct = build_system("V10", a, b)
        for cid, (S, t) in (("derivation_identified", derivation_identified(a + b, b // 2)), ("v10_coupled", (cp, ct)), ("v10_uncoupled", uncoupled_v10(a, b))):
            g = identify(S, t); assert g.certified
            out.append(dict(item_id=f"ctl{i}::{cid}", control=cid, a=a, b=b, gold_cls=g.cls, gold_lo=None if g.lo is None else str(g.lo), gold_hi=None if g.hi is None else str(g.hi), unit="document units", text=render(S, t)))
    return out
