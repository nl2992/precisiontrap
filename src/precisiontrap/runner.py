"""Serial, resumable pilot runner core. `generate` is injected (real HF generation lives in scripts/run_experiment.py), so the
accounting is testable without a model. Every ATTEMPT is reserved in the call ledger BEFORE generation. Only InfrastructureError
is retried (max 2, each reserved). Outputs are cached once, append-only; a cached key is never regenerated."""
from __future__ import annotations
import json, pathlib, time
from precisiontrap.runner_guard import CallBudget

class InfrastructureError(RuntimeError):
    """OOM, timeout, process crash. Anything else (bad output, bug) must propagate or be recorded, never retried."""

def _keys(path):
    p = pathlib.Path(path)
    return {(r["model"], r["arm"], r["item_id"]) for r in map(json.loads, p.read_text(encoding="utf-8").splitlines())} if p.exists() else set()

def run(prompts, model, generate, out_path, budget: CallBudget, precision, only_arms=None):
    done = _keys(out_path); n_new = 0; out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    for pr in prompts:
        if only_arms and pr["arm"] not in only_arms: continue
        key = (model, pr["arm"], pr["item_id"])
        if key in done: continue
        # Reservations without a cached output are INTERRUPTED attempts (process died mid-call): each counts as one failed
        # infrastructure attempt, so a restart resumes through the declared retry allowance and never exceeds 3 attempts per call.
        attempts, rec = budget.attempts(model, pr["arm"], pr["item_id"]), None
        while attempts <= 2:
            budget.reserve("primary" if attempts == 0 else "retry", model, pr["arm"], pr["item_id"])
            try:
                g = generate(pr["prompt"]); rec = dict(g, status="ok"); break
            except InfrastructureError as e:
                rec = dict(status="infrastructure_failure", error=str(e)[:200]); attempts += 1
        if rec is None: rec = dict(status="infrastructure_failure", error="interrupted attempts exhausted the retry allowance")
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(model=model, arm=pr["arm"], item_id=pr["item_id"], precision=precision, attempts=attempts + (rec["status"] == "ok"), t=time.time(), **rec)) + "\n"); f.flush()
        n_new += 1
    return n_new
