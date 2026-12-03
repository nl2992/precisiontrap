"""Typed response + constraint-record schemas. Parsing fails LOUDLY: every failure has a status, nothing is silently repaired.
Infinity is the explicit strings "-inf"/"inf", never a JSON number. `abstain` and `inconsistent` are model responses, not gold classes."""
from __future__ import annotations
import json, re
from dataclasses import dataclass
from fractions import Fraction as F
from precisiontrap.gold import System, parse_rational

KINDS = {"point", "interval", "inconsistent", "abstain"}
ANSWER_SCHEMA = ('{"kind": "point" | "interval" | "inconsistent" | "abstain", "lower": "<decimal or -inf>" | null, '
                 '"upper": "<decimal or inf>" | null, "lower_closed": true|false, "upper_closed": true|false, "unit": "<unit>"}')

@dataclass
class Parsed:
    status: str                    # OK | EMPTY | NO_JSON | INVALID_JSON | INVALID_SCHEMA
    kind: str | None = None
    lo: F | None = None; hi: F | None = None      # None with *_inf flag = infinite
    lo_inf: bool = False; hi_inf: bool = False
    lo_closed: bool = True; hi_closed: bool = True
    unit: str | None = None
    detail: str = ""

def _bound(v, side):
    if isinstance(v, str) and v.strip().lower() in ("-inf", "-infinity") and side == "lo": return None, True
    if isinstance(v, str) and v.strip().lower() in ("inf", "+inf", "infinity") and side == "hi": return None, True
    return parse_rational(v), False

def _json_block(text):
    dec = json.JSONDecoder(); i = text.find("{")
    while i != -1:
        try: return dec.raw_decode(text[i:])[0]
        except json.JSONDecodeError: i = text.find("{", i + 1)
    return None

def parse_response(text) -> Parsed:
    if text is None or not str(text).strip(): return Parsed("EMPTY")
    if "{" not in text: return Parsed("NO_JSON")
    obj = _json_block(text)
    if not isinstance(obj, dict): return Parsed("INVALID_JSON")
    kind = obj.get("kind")
    if not isinstance(kind, str) or kind not in KINDS: return Parsed("INVALID_SCHEMA", detail=f"kind={kind!r}")
    if kind in ("inconsistent", "abstain"): return Parsed("OK", kind=kind, unit=obj.get("unit"))
    try:
        if kind == "point":
            v = obj.get("value", obj.get("lower")); lo, li = _bound(v, "lo"); hi, hi_i = lo, li
            if li: return Parsed("INVALID_SCHEMA", detail="infinite point")
            up = obj.get("upper")
            if up is not None and _bound(up, "hi") != (lo, False): return Parsed("INVALID_SCHEMA", detail="point with contradictory upper")
            return Parsed("OK", "point", lo, hi, False, False, True, True, obj.get("unit"))
        lo, li = _bound(obj.get("lower"), "lo"); hi, hi_i = _bound(obj.get("upper"), "hi")
        lc, uc = obj.get("lower_closed", True), obj.get("upper_closed", True)
        if not isinstance(lc, bool) or not isinstance(uc, bool): return Parsed("INVALID_SCHEMA", detail="closed flags must be bool")
        if (li and lc) or (hi_i and uc): lc, uc = (False if li else lc), (False if hi_i else uc)   # infinite ends are open
        if not li and not hi_i and lo > hi: return Parsed("INVALID_SCHEMA", detail="lower>upper")
        if not li and not hi_i and lo == hi and not (lc and uc): return Parsed("INVALID_SCHEMA", detail="empty interval (equal endpoints, open end)")
        return Parsed("OK", "interval", lo, hi, li, hi_i, lc, uc, obj.get("unit"))
    except Exception as e:      # any malformed field is a recorded schema failure, never a crash
        return Parsed("INVALID_SCHEMA", detail=str(e)[:120])

# ---- B3 constraint record -> System (validated, inert; nothing is executed) ----
RELATIONS = {"=", "<=", ">="}
def record_to_system(rec, evidence_ids):
    """Returns (System, target, errors). Unsupported content is reported, never guessed."""
    errs = []
    if not isinstance(rec, dict): return None, None, ["record is not an object"]
    vs = rec.get("variables"); cs = rec.get("constraints"); tg = rec.get("target")
    if not isinstance(vs, list) or not vs or not all(isinstance(v, str) and re.fullmatch(r"[A-Za-z_]\w*", v) for v in vs) or len(set(vs)) != len(vs):
        return None, None, ["bad variables"]
    if not isinstance(cs, list) or not isinstance(tg, dict): return None, None, ["bad constraints/target"]
    S = System(list(vs)); target = {}
    try:
        for k, a in tg.items():
            if k not in vs: errs.append(f"target variable {k} undeclared")
            target[k] = parse_rational(a)
        for j, c in enumerate(cs):
            co = {k: parse_rational(a) for k, a in c["coefficients"].items()}
            if any(k not in vs for k in co): errs.append(f"constraint {j}: undeclared variable"); continue
            if c.get("relation") not in RELATIONS: errs.append(f"constraint {j}: relation {c.get('relation')!r}"); continue
            if c.get("evidence_id") not in evidence_ids: errs.append(f"constraint {j}: unknown evidence_id {c.get('evidence_id')!r}"); continue
            rhs = parse_rational(c["rhs"]); rel = c["relation"]
            if rel == "=": S.eq.append((co, rhs))
            elif rel == "<=": S.le.append((co, rhs))
            else: S.le.append(({k: -a for k, a in co.items()}, -rhs))
    except Exception as e:
        errs.append(f"malformed: {e!r}"[:160])
    return (None, None, errs) if errs else (S, target, [])
