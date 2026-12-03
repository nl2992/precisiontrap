"""Pilot analysis: parse -> score -> per (model, arm, variant) counts, outcome distributions, cluster bootstrap CIs, descriptive gate readout.
Descriptive only (pilot is exploratory). B3 outputs go through record_to_system + exact solver; any record error is a parse failure."""
from __future__ import annotations
import json, random
from precisiontrap.gold import identify
from precisiontrap.schemas import Parsed, parse_response, record_to_system, _json_block
from precisiontrap.evaluation.scoring import score, summarize

def b3_to_parsed(text, evidence_ids, unit):
    if text is None or not str(text).strip(): return Parsed("EMPTY")
    rec = _json_block(text)
    if not isinstance(rec, dict): return Parsed("INVALID_JSON")
    S, t, errs = record_to_system(rec, evidence_ids)
    if errs: return Parsed("INVALID_SCHEMA", detail="; ".join(errs)[:200])
    g = identify(S, t)
    if not g.certified or g.cls is None: return Parsed("INVALID_SCHEMA", detail=f"solver {g.solver_status}")
    if g.cls == "INFEASIBLE": return Parsed("OK", kind="inconsistent", unit=unit)
    if g.cls == "POINT": return Parsed("OK", "point", g.lo, g.hi, False, False, True, True, unit)
    return Parsed("OK", "interval", g.lo, g.hi, g.lo_inf, g.hi_inf, not g.lo_inf, not g.hi_inf, unit)   # unit is the requested one: a solver cannot mislabel it

def score_outputs(outputs, items, prompts_meta):
    """outputs: list of output records; items: {item_id: item dict}; prompts_meta: {item_id: [evidence ids]}"""
    rows = []
    for o in outputs:
        it = items[o["item_id"]]
        if o["status"] != "ok": p = Parsed("EMPTY", detail=o["status"])
        elif o["arm"] == "B3": p = b3_to_parsed(o["text"], set(prompts_meta[o["item_id"]]), it["unit"].replace("_", " "))
        else: p = parse_response(o["text"])
        s = score(p, it); s.update(model=o["model"], arm=o["arm"], base_id=it["base_id"], truncated=bool(o.get("truncated")), status=o["status"]); rows.append(s)
    return rows

def boot_ci(rows, stat, n=10000, seed=0):
    """Cluster bootstrap over base_id. stat(rows)->float|None."""
    by = {}
    for r in rows: by.setdefault(r["base_id"], []).append(r)
    ks = sorted(by); rs = random.Random(seed); vals = []
    for _ in range(n):
        v = stat([r for k in (rs.choice(ks) for _ in ks) for r in by[k]])
        if v is not None: vals.append(v)
    vals.sort(); return None if not vals else (vals[int(.025 * len(vals))], vals[int(.975 * len(vals)) - 1])

def report(rows, n_boot=2000):
    out = {}
    for m in sorted({r["model"] for r in rows}):
        for a in sorted({r["arm"] for r in rows}):
            cell = [r for r in rows if r["model"] == m and r["arm"] == a]
            if not cell: continue
            d = summarize(cell); d["truncated_rate"] = sum(r["truncated"] for r in cell) / len(cell)
            d["exact_ci"] = boot_ci(cell, lambda x: summarize(x)["exact_set"], n_boot)
            d["by_variant"] = {v: summarize([r for r in cell if r["variant"] == v]) for v in sorted({r["variant"] for r in cell})}
            out[f"{m}|{a}"] = d
    return out

def gates(rows):
    """Descriptive readout of protocol gates G2-G5 (point estimates, counts shown; no significance claimed)."""
    fam = sorted({r["model"] for r in rows}); res = {"G2": {}, "G3": {}, "G4": {}, "G5": {}}
    S = lambda m, a, f=lambda r: True: summarize([r for r in rows if r["model"] == m and r["arm"] == a and f(r)])
    for m in fam:
        res["G2"][m] = (S(m, "B2", lambda r: r["variant"] == "V0")["exact_set"] or 0) >= .70
        res["G3"][m] = (S(m, "B2")["unsupported_point_on_partial"] or 0) >= .10
        b0, b1 = S(m, "B0"), S(m, "B1")
        res["G4"][m] = ((b1["unsupported_point_on_partial"] or 0) < (b0["unsupported_point_on_partial"] or 0)
                        and (S(m, "B1", lambda r: r["variant"] == "V9")["unnecessary_abstain_on_identified"] or 0) >= (S(m, "B0", lambda r: r["variant"] == "V9")["unnecessary_abstain_on_identified"] or 0) + .10)
        part = lambda r: r["gold_cls"] in ("BOUNDED", "UNBOUNDED")
        best = max((S(m, a, part)["exact_set"] or 0) for a in ("B0", "B1", "B2"))
        res["G5"][m] = (S(m, "B3", part)["exact_set"] or 0) >= best + .05
    return {g: dict(per_model=v, passed=sum(v.values()) >= 2, families_passing=sum(v.values())) for g, v in res.items()}
