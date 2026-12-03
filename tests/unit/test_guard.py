import json, pathlib, pytest
from precisiontrap.runner_guard import load_frozen, preflight, CallBudget, BudgetExceeded, PreconditionMissing, FrozenMismatch
ROOT = pathlib.Path(__file__).resolve().parents[2]

def test_lock_intact_and_numbers():
    p, lock = load_frozen(ROOT); assert p["planned_primary_calls"] == 2304 and p["hard_cap"] == 2500 and len(p["selection"]["bases"]) == 24
    assert len(p["models"]) == 3 and len({m["family"] for m in p["models"]}) == 3

def test_preflight_refuses_without_signoff():
    if not (ROOT / "artifacts/signoff/pilot_v1.json").exists():
        with pytest.raises(PreconditionMissing): preflight(ROOT)

def test_tampering_detected(tmp_path):
    import shutil; r = tmp_path / "r"; shutil.copytree(ROOT / "configs", r / "configs")
    (r / "src/precisiontrap/gold").mkdir(parents=True); 
    with pytest.raises(FrozenMismatch): load_frozen(r)       # source files absent/changed => mismatch

def test_budget_cap_and_no_regeneration(tmp_path):
    b = CallBudget(tmp_path / "l.jsonl", cap=3, planned_primary=2)
    b.reserve("primary", "m", "B0", "i1")
    with pytest.raises(BudgetExceeded): b.reserve("primary", "m", "B0", "i1")           # no regeneration
    with pytest.raises(BudgetExceeded): b.reserve("retry", "m", "B0", "i1")            # retries only after all primaries
    b.reserve("primary", "m", "B0", "i2"); b.reserve("retry", "m", "B0", "i1")
    with pytest.raises(BudgetExceeded): b.reserve("retry", "m", "B0", "i1")            # cap reached
    assert b.used() == 3
