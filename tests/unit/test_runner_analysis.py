import json, pytest
from precisiontrap.runner import run, InfrastructureError
from precisiontrap.runner_guard import CallBudget, BudgetExceeded
from precisiontrap.analysis import score_outputs, b3_to_parsed, gates, boot_ci

P = [dict(item_id=f"i{k}", arm="B0", prompt="p") for k in range(4)]
def test_runner_reserves_before_generation_and_resumes(tmp_path):
    led = tmp_path / "l.jsonl"; b = CallBudget(led, 20, 4); seen = []
    def gen(p):
        assert len(led.read_text().splitlines()) == len(seen) + 1      # the attempt is reserved BEFORE generation
        seen.append(1); return dict(text="{}", new_tokens=1, truncated=False)
    assert run(P, "m", gen, tmp_path / "o.jsonl", b, "bf16") == 4 and b.used() == 4
    assert run(P, "m", gen, tmp_path / "o.jsonl", b, "bf16") == 0 and b.used() == 4                  # resumed: nothing regenerated

def test_only_infrastructure_errors_are_retried(tmp_path):
    b = CallBudget(tmp_path / "l.jsonl", 20, 4); n = {"c": 0}
    def flaky(p):
        n["c"] += 1
        if n["c"] <= 2: raise InfrastructureError("oom")
        return dict(text="x", new_tokens=1, truncated=False)
    run(P[:1], "m", flaky, tmp_path / "o.jsonl", b, "bf16"); assert b.used() == 3                      # 1 primary + 2 retries
    rec = json.loads((tmp_path / "o.jsonl").read_text()); assert rec["status"] == "ok" and rec["attempts"] == 3
    def bug(p): raise KeyError("bug")
    with pytest.raises(KeyError): run(P[1:2], "m", bug, tmp_path / "o2.jsonl", CallBudget(tmp_path / "l2.jsonl", 20, 4), "bf16")   # not swallowed
    def always(p): raise InfrastructureError("dead")
    b3 = CallBudget(tmp_path / "l3.jsonl", 20, 4); run(P[:1], "m", always, tmp_path / "o3.jsonl", b3, "bf16")
    assert b3.used() == 3 and json.loads((tmp_path / "o3.jsonl").read_text())["status"] == "infrastructure_failure"

def test_cap_stops_runner(tmp_path):
    b = CallBudget(tmp_path / "l.jsonl", 2, 4)
    with pytest.raises(BudgetExceeded): run(P, "m", lambda p: dict(text="{}", new_tokens=1, truncated=False), tmp_path / "o.jsonl", b, "bf16")

def test_b3_pathway_and_failures():
    rec = dict(variables=["a", "b"], constraints=[dict(coefficients={"a": "1"}, relation="=", rhs="10", evidence_id="s1"), dict(coefficients={"b": "1"}, relation="=", rhs="4", evidence_id="s2")], target={"a": "1", "b": "-1"})
    p = b3_to_parsed(json.dumps(rec), {"s1", "s2"}, "million USD"); assert p.status == "OK" and p.kind == "point" and p.lo == 6
    assert b3_to_parsed("nope", {"s1"}, "u").status == "INVALID_JSON" and b3_to_parsed(json.dumps(dict(rec, constraints=[])), {"s1"}, "u").status == "OK"   # unconstrained -> unbounded interval, not a crash
    assert b3_to_parsed(json.dumps(dict(rec, target={"a": "oops"})), {"s1", "s2"}, "u").status == "INVALID_SCHEMA"

def test_boot_ci_clusters():
    rows = [dict(base_id=f"b{i % 5}", x=i % 2) for i in range(50)]
    lo, hi = boot_ci(rows, lambda r: sum(x["x"] for x in r) / len(r), 500); assert 0 <= lo <= .5 <= hi <= 1


def test_interrupted_reservation_recovers_through_retry_allowance(tmp_path):
    led, out = tmp_path / "l.jsonl", tmp_path / "o.jsonl"; b = CallBudget(led, 20, 4)
    class Crash(BaseException): pass
    def die(p): raise Crash()
    with pytest.raises(Crash): run(P[:1], "m", die, out, b, "bf16")            # process dies after reserving, before any output
    assert b.used() == 1 and not out.exists()
    b2 = CallBudget(led, 20, 4); assert run(P[:1], "m", lambda p: dict(text="{}", new_tokens=1, truncated=False), out, b2, "bf16") == 1
    rec = json.loads(out.read_text()); assert rec["status"] == "ok" and rec["attempts"] == 2 and b2.used() == 2        # interrupted attempt counted
    for _ in range(2):                                                          # three interruptions exhaust the allowance: failure record, no 4th attempt
        with pytest.raises(Crash): run(P[1:2], "m", die, tmp_path / "o2.jsonl", CallBudget(led, 20, 4), "bf16")
    assert run(P[1:2], "m", lambda p: (_ for _ in ()).throw(AssertionError("must not generate")) if False else dict(text="{}", new_tokens=1, truncated=False), tmp_path / "o2.jsonl", CallBudget(led, 20, 4), "bf16") == 1
    with pytest.raises(Crash): run(P[2:3], "m", die, tmp_path / "o3.jsonl", CallBudget(led, 20, 4), "bf16")
    for _ in range(2):
        with pytest.raises(Crash): run(P[2:3], "m", die, tmp_path / "o3.jsonl", CallBudget(led, 20, 4), "bf16")
    n = CallBudget(led, 20, 4).used(); run(P[2:3], "m", die, tmp_path / "o3.jsonl", CallBudget(led, 20, 4), "bf16")
    assert CallBudget(led, 20, 4).used() == n and json.loads((tmp_path / "o3.jsonl").read_text())["status"] == "infrastructure_failure"


def test_coverage_gates_and_truncation():
    import pytest
    from precisiontrap.analysis import check_coverage, IncompleteRun
    outs = [dict(model="m", arm="B0", item_id=f"i{k}") for k in range(3)]
    check_coverage(outs, ["m"], ["B0"], ["i0", "i1", "i2"])
    with pytest.raises(IncompleteRun): check_coverage(outs[:2], ["m"], ["B0"], ["i0", "i1", "i2"])
    with pytest.raises(IncompleteRun): check_coverage(outs + outs[:1], ["m"], ["B0"], ["i0", "i1", "i2"])
    def row(m, a, v, gold, exact=False, up=False, trunc=False, ok=True, cls="BOUNDED"):
        return dict(model=m, arm=a, base_id="b", variant=v, gold_cls=gold, exact=exact, unsupported_point=up, parse_ok=ok, answered_class=cls, truncated=trunc,
                    false_infeasible=False, unnecessary_abstain=False, contains_gold=True, excess_width=None, exact_numeric_only=exact, unit_ok=True)
    rows = []
    for m in ("m1", "m2"):
        rows += [row(m, "B2", "V10", "BOUNDED", up=True)]                       # V10 must NOT count toward G3
        rows += [row(m, "B2", "V2", "BOUNDED", up=False), row(m, "B2", "V0", "POINT", exact=True, cls="POINT")]
        for a in ("B0", "B1", "B3"): rows += [row(m, a, "V2", "BOUNDED", exact=True)]
    g = gates(rows); assert g["G3"]["per_model"] == {"m1": False, "m2": False}      # 0/1 on V1-V3, the V10 point guess is excluded
    rows2 = [dict(r, truncated=True) if (r["model"] == "m1" and r["arm"] == "B2") else r for r in rows]
    assert gates(rows2)["G2"]["per_model"]["m1"] == "invalid_truncation"


def test_g4_blocked_when_confounded():
    from precisiontrap.analysis import gates
    def mk(conf):
        rows = []
        for m in ("M1", "M2"):
            for arm in ("B0", "B1", "B2", "B3"):
                for i in range(10):
                    v = "V9" if i < 5 else "V2"; ident = v == "V9"
                    r = dict(model=m, arm=arm, variant=v, gold_cls="POINT" if ident else "BOUNDED", truncated=False, parse_ok=True, exact=False, exact_numeric_only=False, unit_ok=True,
                             false_infeasible=False, answered_class="POINT", unsupported_point=(not ident and arm != "B1"), unnecessary_abstain=(ident and arm == "B1"), contains_gold=False)
                    if arm == "B1" and ident: r["answered_class"] = "ABSTAIN"
                    if arm == "B1" and not ident:
                        if conf: r["parse_ok"] = False                  # lower unsupported-point rate bought with parse failures
                        else: r["answered_class"] = "ABSTAIN"
                    rows.append(r)
        return rows
    ok, bad = gates(mk(False)), gates(mk(True))
    assert ok["G4"]["families_passing"] == 2 and ok["G4"]["passed"]
    assert bad["G4"]["families_passing"] == 0 and not bad["G4"]["passed"] and any("G4" in k for k in bad["notes"])
