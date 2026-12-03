"""Enforcement of the frozen pilot protocol. Any runner MUST call preflight() before the first model call and
CallBudget.reserve() before EVERY call (primary, retry, sensitivity). Nothing here talks to a model."""
from __future__ import annotations
import hashlib, json, os, pathlib, time
import yaml

class FrozenMismatch(RuntimeError): pass
class BudgetExceeded(RuntimeError): pass
class PreconditionMissing(RuntimeError): pass

def sha256_file(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def load_frozen(root, name="pilot"):
    root = pathlib.Path(root); lock = json.loads((root / "configs" / name / "LOCK.json").read_text(encoding="utf-8"))
    bad = [f for f, h in lock["files"].items() if not (root / f).exists() or sha256_file(root / f) != h]
    if bad: raise FrozenMismatch(f"files changed since freeze (amend the protocol, do not edit in place): {bad}")
    return yaml.safe_load((root / "configs" / name / "protocol.yaml").read_text(encoding="utf-8")), lock

def preflight(root, name="pilot"):
    """Frozen files intact + user sign-off bound to THIS protocol hash (variant choice, audit completed, hardware freeze done)."""
    root = pathlib.Path(root); proto, lock = load_frozen(root, name)
    so = root / "artifacts" / "signoff" / f"{name}_v1.json"
    if not so.exists(): raise PreconditionMissing(f"missing {so}: needs user sign-off on variant choice + completed human audit")
    s = json.loads(so.read_text(encoding="utf-8"))
    need = ["protocol_sha256", "variant_choice_confirmed_by_user", "audit_items", "audit_adjudicated", "hardware_freeze_done"]
    if any(k not in s for k in need): raise PreconditionMissing(f"signoff lacks fields {[k for k in need if k not in s]}")
    if s["protocol_sha256"] != lock["files"]["configs/pilot/protocol.yaml"]: raise PreconditionMissing("signoff refers to a different protocol hash")
    if not (s["variant_choice_confirmed_by_user"] and s["audit_items"] >= proto["human_audit"]["min_items"] and s["audit_adjudicated"] and s["hardware_freeze_done"]):
        raise PreconditionMissing("signoff incomplete: variant choice, >=min audit items adjudicated, hardware freeze must all hold")
    return proto

class CallBudget:
    """Append-only ledger; every call (including retries and sensitivity) consumes the same hard cap. Primary calls cannot repeat."""
    def __init__(self, ledger_path, cap, planned_primary):
        self.path = pathlib.Path(ledger_path); self.cap = cap; self.planned = planned_primary
        self.path.parent.mkdir(parents=True, exist_ok=True); self.path.touch(exist_ok=True)
    def _rows(self): return [json.loads(l) for l in self.path.read_text(encoding="utf-8").splitlines() if l.strip()]
    def used(self): return len(self._rows())
    def attempts(self, model, arm, item_id):
        """Reservations already made for this key (completed or interrupted)."""
        return sum([r["model"], r["arm"], r["item_id"]] == [model, arm, item_id] for r in self._rows())
    def reserve(self, kind, model, arm, item_id):
        rows = self._rows()
        if len(rows) >= self.cap: raise BudgetExceeded(f"cap {self.cap} reached: log it, re-plan with a stated revision, do not analyse partial results")
        key = [model, arm, item_id]
        if kind == "primary" and any(r["kind"] == "primary" and [r["model"], r["arm"], r["item_id"]] == key for r in rows):
            raise BudgetExceeded(f"primary call already made for {key}; regenerating outputs is not allowed")
        if kind == "retry":
            prior = [r for r in rows if [r["model"], r["arm"], r["item_id"]] == key]
            if not any(r["kind"] == "primary" for r in prior): raise BudgetExceeded("retry without a prior primary attempt")
            if sum(r["kind"] == "retry" for r in prior) >= 2: raise BudgetExceeded("max 2 infrastructure retries per call")
        if kind == "sensitivity" and sum(r["kind"] == "primary" for r in rows) < self.planned:
            raise BudgetExceeded(f"sensitivity calls only after all {self.planned} primary calls are done")
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(t=time.time(), kind=kind, model=model, arm=arm, item_id=item_id)) + "\n"); f.flush(); os.fsync(f.fileno())
        return len(rows) + 1
