import json, pathlib
from precisiontrap.bench import longest_prompts, analytic_floor_gib, decide_precision, snapshot_dir
from precisiontrap.runner_guard import load_frozen
ROOT = pathlib.Path(__file__).resolve().parents[2]

def test_longest_prompts_deterministic_and_longest():
    a = longest_prompts(ROOT / "configs/pilot/pilot_prompts.jsonl", 5); assert a == longest_prompts(ROOT / "configs/pilot/pilot_prompts.jsonl", 5)
    allr = [json.loads(l) for l in (ROOT / "configs/pilot/pilot_prompts.jsonl").read_text().splitlines()]
    assert len(a[0]["prompt"]) == max(len(r["prompt"]) for r in allr) and {r["arm"] for r in a} <= {"B2", "B3", "B1", "B0"}

def test_rule():
    assert decide_precision(dict(ok=True, peak_gib=6.2))[0] == "bf16" and decide_precision(dict(ok=True, peak_gib=7.3))[0] == "nf4"
    assert decide_precision(dict(ok=False, peak_gib=None))[0] == "nf4" and decide_precision(None)[0] == "nf4"

def test_analytic_floor_orders_precisions():
    import pytest
    proto, _ = load_frozen(ROOT)
    for m in proto["models"]:
        try: s = snapshot_dir(m["id"], m["revision"])
        except FileNotFoundError: pytest.skip("model not on this machine")
        assert analytic_floor_gib(s, "nf4") < analytic_floor_gib(s, "bf16")
