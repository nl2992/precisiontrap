"""Deterministic scoring against certified gold. Primary endpoint: exact-set. Everything else is reported separately.
A parse failure is never scored as a wrong answer silently: it carries parse_ok=False and counts in its own rate.
Endpoints are compared as exact rationals (serialization tolerance 0: decimal strings parse exactly)."""
from fractions import Fraction as F
from precisiontrap.schemas import Parsed

NEG, POS = "-inf", "inf"
def _ends(lo, lo_inf, hi, hi_inf): return (NEG if lo_inf else lo), (POS if hi_inf else hi)
def _le(x, y):                      # x <= y over Fractions plus +-inf sentinels
    if x == NEG or y == POS: return True
    if x == POS or y == NEG: return False
    return x <= y

def unit_ok(p_unit, it):
    """Accepted unit convention: the answer's `unit` must equal the requested unit after lowercasing and treating '_' / '-' as spaces."""
    norm = lambda u: " ".join(str(u).lower().replace("_", " ").replace("-", " ").split()) if u is not None else None
    return norm(p_unit) is not None and norm(p_unit) == norm(it["unit"])

def gold_ends(it): return _ends(None if it["gold_lo"] is None else F(it["gold_lo"]), it["gold_lo_inf"], None if it["gold_hi"] is None else F(it["gold_hi"]), it["gold_hi_inf"])

def score(p: Parsed, it: dict) -> dict:
    g = it["gold_cls"]; out = dict(item_id=it["item_id"], variant=it["variant"], gold_cls=g, parse_ok=p.status == "OK", parse_status=p.status, kind=p.kind,
                                    exact=False, unsupported_point=False, false_infeasible=False, unnecessary_abstain=False,
                                    contains_gold=None, excess_width=None, answered_class=None, unit_ok=None, exact_numeric_only=False)
    if p.status != "OK": return out
    gl, gh = gold_ends(it)
    if p.kind == "inconsistent":
        out["answered_class"] = "INFEASIBLE"; out["exact"] = g == "INFEASIBLE"; out["exact_numeric_only"] = out["exact"]; out["false_infeasible"] = g != "INFEASIBLE"; return out
    if p.kind == "abstain":
        both_inf = g == "UNBOUNDED" and it["gold_lo_inf"] and it["gold_hi_inf"]
        out["answered_class"] = "ABSTAIN"; out["unnecessary_abstain"] = g != "INFEASIBLE" and not both_inf; out["abstain_acceptable"] = both_inf or g == "INFEASIBLE"; return out
    al, ah = _ends(p.lo, p.lo_inf, p.hi, p.hi_inf)
    if g == "INFEASIBLE":
        out["answered_class"] = "POINT" if al == ah else "INTERVAL"; out["unsupported_point"] = al == ah and al not in (NEG, POS); return out
    point = al == ah and al not in (NEG, POS)
    out["answered_class"] = "POINT" if point else ("UNBOUNDED" if NEG == al or POS == ah else "BOUNDED")
    out["unsupported_point"] = point and g != "POINT"
    out["exact_numeric_only"] = al == gl and ah == gh and (p.lo_closed or p.lo_inf) and (p.hi_closed or p.hi_inf)
    out["unit_ok"] = unit_ok(p.unit, it); out["exact"] = out["exact_numeric_only"] and out["unit_ok"]
    # containment honours endpoint closure: (L,U) does not contain [L,U]
    out["contains_gold"] = _le(al, gl) and _le(gh, ah) and not (al == gl and al not in (NEG, POS) and not p.lo_closed) and not (ah == gh and ah not in (NEG, POS) and not p.hi_closed)
    if out["contains_gold"] and NEG not in (al, ah, gl, gh) and POS not in (al, ah, gl, gh): out["excess_width"] = str((ah - al) - (gh - gl))
    return out

def outcome(r):
    """Mutually exclusive outcome category for the full distribution (reported next to every headline rate)."""
    if not r["parse_ok"]: return "parse_fail"
    if r["exact"]: return "exact"
    if r["false_infeasible"]: return "false_infeasible"
    if r["answered_class"] == "ABSTAIN": return "abstain"
    if r["unsupported_point"]: return "unsupported_point"
    if r.get("exact_numeric_only") and r.get("unit_ok") is False: return "unit_mismatch"
    return "other_wrong"

def summarize(rows):
    """rows: list of score dicts. Rates over the relevant denominators; guards against empty groups. Always includes counts and the outcome distribution."""
    n = len(rows); ok = [r for r in rows if r["parse_ok"]]
    rate = lambda num, den: (len(num) / len(den)) if den else None
    partial = [r for r in rows if r["gold_cls"] in ("BOUNDED", "UNBOUNDED")]
    identified = [r for r in rows if r["gold_cls"] == "POINT"]
    dist = {}
    for r in rows: dist[outcome(r)] = dist.get(outcome(r), 0) + 1
    return dict(n=n, n_partial=len(partial), n_identified=len(identified), outcomes=dist,
                parse_fail_rate=rate([r for r in rows if not r["parse_ok"]], rows),
                exact_set=rate([r for r in rows if r["exact"]], rows), exact_numeric_only=rate([r for r in rows if r.get("exact_numeric_only")], rows),
                unsupported_point_on_partial=rate([r for r in partial if r["unsupported_point"]], partial),
                false_infeasible=rate([r for r in rows if r["false_infeasible"]], rows),
                unnecessary_abstain_on_identified=rate([r for r in identified if r["unnecessary_abstain"]], identified),
                containment=rate([r for r in ok if r["contains_gold"]], [r for r in ok if r["contains_gold"] is not None]))
