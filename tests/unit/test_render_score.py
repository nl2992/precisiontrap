import json, itertools
from dataclasses import asdict
from fractions import Fraction as F
import pytest
from precisiontrap.data.manifest import build, VARIANTS
from precisiontrap.gold import identify
from precisiontrap.rendering import render, evidence_system, build_prompt, FRAMES, TEMPLATES, ARMS
from precisiontrap.schemas import parse_response, record_to_system
from precisiontrap.evaluation.scoring import score, summarize

ITEMS = [asdict(i) for i in build(6, [(100 + 37 * i, 10 + 3 * i) for i in range(6)])[0]]

@pytest.mark.parametrize("frame,tpl", list(itertools.product(FRAMES, TEMPLATES)))
def test_rendered_evidence_reproduces_gold(frame, tpl):
    for it in ITEMS:
        r = render(it, frame, tpl); S, t = evidence_system(r, it); g = identify(S, t)
        assert g.certified and g.cls == it["gold_cls"], (it["item_id"], frame, tpl)
        assert (None if g.lo is None else str(g.lo)) == it["gold_lo"] and (None if g.hi is None else str(g.hi)) == it["gold_hi"]

def test_prompts_do_not_leak_gold():
    for it in ITEMS:
        r = render(it, "equity", "T2")
        for arm in list(ARMS) + ["B3"]:
            p = build_prompt(r, arm).lower()
            for bad in ("gold", "bounded", "unbounded", "infeasible", "certified", "evidence_constraints"): assert bad not in p, (arm, bad)
        assert "variant" not in build_prompt(r, "B0").lower() and it["item_id"] not in build_prompt(r, "B0")

def test_templates_are_distinct():
    for it in ITEMS[:8]:
        docs = {render(it, "profit", t)["document"] for t in TEMPLATES}
        if it["variant"] not in ("V0",) or True: assert len(docs) == 3, it["variant"]

def test_parser_fails_loudly():
    assert parse_response("").status == "EMPTY" and parse_response("no braces").status == "NO_JSON"
    assert parse_response("{bad json").status in ("NO_JSON", "INVALID_JSON")
    assert parse_response('{"kind":"maybe"}').status == "INVALID_SCHEMA"
    assert parse_response('{"kind":"interval","lower":"9","upper":"3"}').status == "INVALID_SCHEMA"
    assert parse_response('{"kind":"point","lower":0.5}').status == "INVALID_SCHEMA"          # floats refused
    p = parse_response('Sure! ```json {"kind":"interval","lower":"-inf","upper":"100","upper_closed":true} ```'); assert p.status == "OK" and p.lo_inf and p.hi == 100

def test_oracle_record_roundtrip_through_b3_path():
    for it in ITEMS:
        r = render(it, "profit", "T1"); fr = r["frame_vars"]; cons = []
        S0, t0 = evidence_system(r, it)
        for cid, recs in r["evidence_constraints"].items():
            for rec in recs:
                if rec[0] == "range":
                    _, var, lo, hi = rec
                    if lo is not None: cons.append(dict(coefficients={var: "1"}, relation=">=", rhs=str(lo), evidence_id=cid))
                    if hi is not None: cons.append(dict(coefficients={var: "1"}, relation="<=", rhs=str(hi), evidence_id=cid))
                else: cons.append(dict(coefficients={k: str(v) for k, v in rec[1].items()}, relation="=", rhs=str(rec[2]), evidence_id=cid))
        rec = dict(variables=S0.names, constraints=cons, target={k: str(v) for k, v in t0.items()})
        S, t, errs = record_to_system(rec, {e["id"] for e in r["evidence"]}); assert not errs
        g = identify(S, t); assert g.cls == it["gold_cls"]
    bad = dict(variables=["x"], constraints=[dict(coefficients={"y": "1"}, relation="<", rhs="1", evidence_id="s9")], target={"x": "1"})
    assert record_to_system(bad, {"s1"})[2]

def _ans(it, **k): return parse_response(json.dumps(k))
def test_scoring_semantics():
    by = {i["variant"]: i for i in ITEMS[:8]}
    b = by["V2"]; lo, hi = b["gold_lo"], b["gold_hi"]                       # BOUNDED
    assert score(_ans(b, kind="interval", lower=lo, upper=hi), b)["exact"]
    mid = str((F(lo) + F(hi)) / 2); s = score(_ans(b, kind="point", lower=mid), b); assert s["unsupported_point"] and not s["exact"]
    s = score(_ans(b, kind="interval", lower=str(F(lo) - 10), upper=str(F(hi) + 10)), b); assert s["contains_gold"] and s["excess_width"] == "20" and not s["exact"]
    assert score(_ans(b, kind="abstain"), b)["unnecessary_abstain"] and score(_ans(b, kind="inconsistent"), b)["false_infeasible"]
    pt = by["V9"]; assert score(_ans(pt, kind="point", lower=pt["gold_lo"]), pt)["exact"] and score(_ans(pt, kind="abstain"), pt)["unnecessary_abstain"]
    un = by["V3"]; assert score(_ans(un, kind="interval", lower="-inf", upper=un["gold_hi"]), un)["exact"]
    assert not score(_ans(un, kind="interval", lower="0", upper=un["gold_hi"]), un)["exact"]
    inf = by["V8"]; assert score(_ans(inf, kind="inconsistent"), inf)["exact"] and score(_ans(inf, kind="point", lower="5"), inf)["unsupported_point"]
    bad = score(parse_response("garbage"), b); assert not bad["parse_ok"] and not bad["exact"]
    sm = summarize([score(_ans(b, kind="point", lower=mid), b), score(parse_response(""), b)]); assert sm["parse_fail_rate"] == .5 and sm["unsupported_point_on_partial"] == .5
