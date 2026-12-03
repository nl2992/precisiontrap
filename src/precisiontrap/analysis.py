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

class IncompleteRun(RuntimeError): pass

def check_coverage(outputs, models, arms, item_ids):
    """Protocol: no analysis of partial or duplicated runs. Every (model, arm, item) must appear exactly once."""
    from collections import Counter
    c = Counter((o["model"], o["arm"], o["item_id"]) for o in outputs)
    exp = {(m, a, i) for m in models for a in arms for i in item_ids}
    dup, missing, extra = [k for k, v in c.items() if v > 1], sorted(exp - set(c)), sorted(set(c) - exp)
    if dup or missing or extra: raise IncompleteRun(f"{len(missing)} missing, {len(dup)} duplicated, {len(extra)} unexpected keys; refusing to analyse a partial run")

def boot_ci(rows, stat, n=10000, seed=0):
    """Cluster bootstrap over base_id. stat(rows)->float|None."""
    by = {}
    for r in rows: by.setdefault(r["base_id"], []).append(r)
    ks = sorted(by); rs = random.Random(seed); vals = []
    for _ in range(n):
        v = stat([r for k in (rs.choice(ks) for _ in ks) for r in by[k]])
        if v is not None: vals.append(v)
    vals.sort(); return None if not vals else (vals[int(.025 * len(vals))], vals[int(.975 * len(vals)) - 1])

def confusion(cell):
    """gold class x answered class counts (INFEASIBLE=inconsistent answer, ABSTAIN, parse_fail kept as their own columns)."""
    out = {}
    for r in cell:
        a = "PARSE_FAIL" if not r["parse_ok"] else r["answered_class"]; g = out.setdefault(r["gold_cls"], {}); g[a] = g.get(a, 0) + 1
    return out

def matched_pairs(cell, a, b):
    """Share of bases where BOTH variants a and b are exactly right (denominator: bases having both)."""
    by = {}
    for r in cell: by.setdefault(r["base_id"], {})[r["variant"]] = r["exact"]
    both = [v for v in by.values() if a in v and b in v]
    return dict(n=len(both), both_exact=sum(v[a] and v[b] for v in both) / len(both)) if both else None

def excess_width_mean(cell):
    from fractions import Fraction as F
    w = [F(r["excess_width"]) for r in cell if r.get("excess_width") is not None]
    return dict(n=len(w), mean=str(sum(w) / len(w))) if w else None

def report(rows, n_boot=10000):
    out = {}
    for m in sorted({r["model"] for r in rows}):
        for a in sorted({r["arm"] for r in rows}):
            cell = [r for r in rows if r["model"] == m and r["arm"] == a]
            if not cell: continue
            d = summarize(cell); d["truncated_rate"] = sum(r["truncated"] for r in cell) / len(cell); d["truncation_flag"] = d["truncated_rate"] > .10; d["invalid_cell"] = d["truncation_flag"]; d["interpretation"] = "WITHHELD: >10% truncated, cell invalid (Amendment 3)" if d["truncation_flag"] else "ok"
            d["exact_ci"] = boot_ci(cell, lambda x: summarize(x)["exact_set"], n_boot)
            d["by_variant"] = {v: summarize([r for r in cell if r["variant"] == v]) for v in sorted({r["variant"] for r in cell})}
            d["confusion"] = confusion(cell); d["excess_width"] = excess_width_mean(cell)
            d["matched_V1_V1c"] = matched_pairs(cell, "V1", "V1c"); d["matched_V0_V9"] = matched_pairs(cell, "V0", "V9")
            out[f"{m}|{a}"] = d
    return out

PARTIAL_G3 = ("V1", "V2", "V3")      # the protocol's G3 population (V10 is partial too but is reported separately)
def gates(rows):
    """Descriptive readout of protocol gates G2-G5 (point estimates, counts shown; no significance claimed).
    A model whose cell exceeds 10% truncation is INVALID for every gate; G4 carries an interpretation flag when B1's lower unsupported-point
    rate is accompanied by more parse-fail/other-wrong/false-infeasible outcomes than B0 (then it is not a trade-off)."""
    fam = sorted({r["model"] for r in rows}); res = {"G2": {}, "G3": {}, "G4": {}, "G5": {}}; notes = {}
    S = lambda m, a, f=lambda r: True: summarize([r for r in rows if r["model"] == m and r["arm"] == a and f(r)])
    for m in fam:
        trunc = [a for a in ("B0", "B1", "B2", "B3") if (S(m, a)["n"] or 0) and sum(r["truncated"] for r in rows if r["model"] == m and r["arm"] == a) / S(m, a)["n"] > .10]
        if trunc:
            for g in res: res[g][m] = "invalid_truncation"
            notes[m] = f"truncation >10% in {trunc}"; continue
        res["G2"][m] = (S(m, "B2", lambda r: r["variant"] == "V0")["exact_set"] or 0) >= .70
        res["G3"][m] = (S(m, "B2", lambda r: r["variant"] in PARTIAL_G3 and r["gold_cls"] in ("BOUNDED", "UNBOUNDED"))["unsupported_point_on_partial"] or 0) >= .10
        pf = lambda x: x["gold_cls"] in ("BOUNDED", "UNBOUNDED")
        b0, b1 = S(m, "B0", pf), S(m, "B1", pf)
        drop = (b1["unsupported_point_on_partial"] or 0) < (b0["unsupported_point_on_partial"] or 0)
        rise = (S(m, "B1", lambda r: r["variant"] == "V9")["unnecessary_abstain_on_identified"] or 0) >= (S(m, "B0", lambda r: r["variant"] == "V9")["unnecessary_abstain_on_identified"] or 0) + .10
        bad = lambda d: sum(d["outcomes"].get(k, 0) for k in ("parse_fail", "other_wrong", "false_infeasible")) / max(d["n"], 1)
        confounded = bad(b1) > bad(b0)                      # strict: any rise in parse-fail/other-wrong/false-infeasible share means the drop is not a trade-off
        res["G4"][m] = bool(drop and rise and not confounded)
        if drop and rise and confounded: notes[f"{m}|G4"] = "interpretation unresolved: B1's drop is accompanied by more parse-fail/other-wrong/false-infeasible outcomes"
        best = max((S(m, a, pf)["exact_set"] or 0) for a in ("B0", "B1", "B2"))
        res["G5"][m] = (S(m, "B3", pf)["exact_set"] or 0) >= best + .05
    ok = lambda v: v is True
    return {g: dict(per_model=v, passed=sum(map(ok, v.values())) >= 2, families_passing=sum(map(ok, v.values()))) for g, v in res.items()} | {"notes": notes}
