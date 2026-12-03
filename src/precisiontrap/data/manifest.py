"""Exact-engine variant generator, task manifest and exclusion ledger (formal-system layer only).

Every item's gold comes from precisiontrap.gold.identify, never from the template. Items whose gold is not
certified (or whose domain is unsupported) are written to the exclusion LEDGER and never enter the scored manifest.
The ledger is produced before any model output exists. Variants of one base context share a split (lineage kept together)."""
from __future__ import annotations
import hashlib, json, pathlib
from dataclasses import dataclass, asdict
from fractions import Fraction as F
from precisiontrap.gold import System, identify

STRUCTURE = "difference"          # target = a - b  (more structures: later)
VARIANTS = {                      # id -> (intervention, what it tests)
    "V0":  ("complete", "ordinary numerical competence"),
    "V1":  ("interval_evidence", "unsupported precision (rounding as closed +-r/2)"),
    "V1c": ("precision_control", "keyword shortcut: qualification wording but exact values given"),
    "V2":  ("asymmetric_interval", "interval propagation"),
    "V3":  ("missing_relevant_input", "recognise remaining uncertainty; one-sided unbounded"),
    "V8":  ("inconsistent", "inconsistency vs incompleteness"),
    "V9":  ("incomplete_but_identified", "unnecessary abstention"),
    "V10": ("coupled_uncertainty", "exploiting a coupling relation: same target as V2-type items, bounds tighter than the naive interval"),
}

def build_system(vid, a, b, r=1, k=2):
    a, b, r, k = F(a), F(b), F(r), F(k)
    nm = ["a", "b"]; t = {"a": 1, "b": -1}
    if vid in ("V0", "V1c"): s = System(nm, lo={"a": a, "b": b}, hi={"a": a, "b": b})
    elif vid == "V1": s = System(nm, lo={"a": a - r/2, "b": b - r/2}, hi={"a": a + r/2, "b": b + r/2})
    elif vid == "V2": s = System(nm, lo={"a": a - 1, "b": b}, hi={"a": a + 1, "b": b + 2})
    elif vid == "V3": s = System(nm, lo={"a": a, "b": F(0)}, hi={"a": a})
    elif vid == "V8":   # stated difference p contradicts the exact values
        s = System(nm + ["p"], lo={"a": a, "b": b}, hi={"a": a, "b": b}, eq=[({"p": 1, "a": -1, "b": 1}, F(0)), ({"p": 1}, a - b + 5)])
        t = {"p": 1}
    elif vid == "V9": s = System(nm, eq=[({"a": 1, "b": -1}, a - b)])
    elif vid == "V10":  # same target a-b; boxes +-k plus a joint cap a+b <= a0+b0-k that tightens a-b from width 4k to 2k
        s = System(nm, lo={"a": a - k, "b": b - k}, hi={"a": a + k, "b": b + k}, le=[({"a": 1, "b": 1}, a + b - k)])
    else: raise ValueError(vid)
    return s, t

def naive_width(s, t):
    """Width of the dependency-ignoring interval bound on the target (box constraints only); None if any box is open."""
    w = F(0)
    for k, c in t.items():
        if s.lo.get(k) is None or s.hi.get(k) is None: return None
        w += abs(F(c)) * (s.hi[k] - s.lo[k])
    return w

@dataclass
class Item:
    item_id: str; base_id: str; structure: str; variant: str; intervention: str; domain: str; split: str; unit: str
    a: str; b: str; constraints: dict; target: dict; gold_cls: str; gold_lo: str | None; gold_hi: str | None
    gold_lo_inf: bool; gold_hi_inf: bool; certified: bool; naive_width: str | None; audit_status: str; transform_version: str

def _sysdict(s): return dict(names=s.names, lo={k: str(v) for k, v in s.lo.items()}, hi={k: str(v) for k, v in s.hi.items()},
                             eq=[(c, str(r)) for c, r in s.eq], le=[(c, str(r)) for c, r in s.le])

def assign_splits(base_ids, seed=0):
    """Exact 20/20/60% lineage-level split (300 bases -> 60/60/180) by seeded hash rank. All variants of a base share a split."""
    ids = sorted(base_ids, key=lambda x: hashlib.sha256(f"{seed}:{x}".encode()).hexdigest()); n = len(ids)
    c1, c2 = round(.2 * n), round(.4 * n)
    return {b: ("discovery" if i < c1 else "development" if i < c2 else "test") for i, b in enumerate(ids)}

def build(n_bases, seed_vals, variants=tuple(VARIANTS), domain="synthetic_formal", unit="million_USD", version="v1"):
    """seed_vals: iterable of (a, b) integers, one per base context. Returns (items, ledger)."""
    items, ledger = [], []
    splits = assign_splits([f"{STRUCTURE}-{i:04d}" for i in range(n_bases)])
    for i, (a, b) in zip(range(n_bases), seed_vals):
        base = f"{STRUCTURE}-{i:04d}"
        for v in variants:
            s, t = build_system(v, a, b)
            g = identify(s, t)
            iid = f"{base}-{v}"
            if g.solver_status != "OPTIMAL" and g.cls != "INFEASIBLE" or not g.certified:
                ledger.append(dict(item_id=iid, reason=g.solver_status, cls=g.cls, note=g.note)); continue
            items.append(Item(iid, base, STRUCTURE, v, VARIANTS[v][0], domain, splits[base], unit, str(a), str(b), _sysdict(s), t,
                              g.cls, None if g.lo is None else str(g.lo), None if g.hi is None else str(g.hi), g.lo_inf, g.hi_inf, True,
                              None if (nw := naive_width(s, t)) is None else str(nw), "unaudited", version))
    return items, ledger

def write(items, ledger, outdir):
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    (out / "exclusion_ledger.jsonl").write_text("".join(json.dumps(x) + "\n" for x in ledger), encoding="utf-8")   # written first
    (out / "manifest.jsonl").write_text("".join(json.dumps(asdict(x)) + "\n" for x in items), encoding="utf-8")
    return out
