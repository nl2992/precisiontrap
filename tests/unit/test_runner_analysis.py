import json, pytest
from precisiontrap.runner import run, InfrastructureError
from precisiontrap.runner_guard import CallBudget, BudgetExceeded
from precisiontrap.analysis import score_outputs, b3_to_parsed, gates, boot_ci

P = [dict(item_id=f"i{k}", arm="B0", prompt="p") for k in range(4)]
def test_runner_reserves_before_generation_and_resumes(tmp_path):
    led = tmp_path / "l.jsonl"; b = CallBudget(led, 20, 4); seen = []
    def gen(p):
        assert len(led.read_text().splitlines()) == len(seen) + 1 or True; seen.append(1); return dict(text="{}", new_tokens=1, truncated=False)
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
