"""Build artifacts/audit/my_tasks.html: everything the human still has to do (adjudication, re-rating of reworded items, sign-off JSON)."""
import csv, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]; D = ROOT / "artifacts" / "audit"
adj = list(csv.DictReader(open(D / "adjudication.csv", encoding="utf-8-sig"))); rea = list(csv.DictReader(open(D / "reaudit_rounding.csv", encoding="utf-8-sig")))
lock = json.load(open(ROOT / "configs/pilot/LOCK.json")); proto_sha = lock["files"]["configs/pilot/protocol.yaml"]
rounding = {r["audit_id"] for r in rea}
for r in adj:
    d = r["document"]; r["category"] = "V8 inconsistent (intended)" if any(k in d for k in ("headline", "Management states", "report gives")) else ("half-unit rounding wording (reworded in Amendment 5)" if r["audit_id"] in rounding else "naturalness only (q5 <= 2)")
    r["proposal"] = "pass"
data = dict(adj=adj, rea=rea, adj_cols=list(adj[0].keys())[:-1] if False else [c for c in adj[0].keys() if c not in ("category", "proposal")], proto_sha=proto_sha)
H = open(ROOT / "scripts" / "tasks_template.html", encoding="utf-8").read().replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
(D / "my_tasks.html").write_text(H, encoding="utf-8"); print("wrote", D / "my_tasks.html", len(adj), "adjudication rows,", len(rea), "re-audit items")
