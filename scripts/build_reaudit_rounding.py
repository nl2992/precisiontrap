"""Targeted re-audit sheet for items whose wording changed in Amendment 5 (V1 rounding template)."""
import csv, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.rendering import render
items = {json.loads(l)["item_id"]: json.loads(l) for l in open(ROOT / "configs/pilot/pilot_items.jsonl", encoding="utf-8")}
key = json.load(open(ROOT / "artifacts/audit/audit_key.json")); sc = json.load(open(ROOT / "artifacts/audit/rounding_reaudit_scope.json"))
cols = ["audit_id", "new_document", "question", "target", "encoded_constraints"] + [f"{q}_{x}" for x in "AB" for q in ("q1_entailed_Y_or_N", "q4_alt_reading_Y_or_N", "note")]
out = ROOT / "artifacts/audit/reaudit_rounding.csv"
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, cols); w.writeheader()
    for aid in sc["audited"]:
        it = items[key[aid]]; r = render(it, it["frame"], it["template"])
        w.writerow(dict(audit_id=aid, new_document=r["document"], question=r["question"], target=r.get("target_text", ""), encoded_constraints=json.dumps(r.get("records", ""))))
print("wrote", out)
