"""Validate and install the three filled handoff files. usage: apply_handoff.py <folder>"""
import csv, json, pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; src = pathlib.Path(sys.argv[1]); v = "final_verdict(pass|repair|exclude)"
adj = list(csv.DictReader(open(src / "1_adjudication_FILL_ME.csv", encoding="utf-8-sig")))
bad = [r["audit_id"] for r in adj if r[v].strip() not in ("pass", "repair", "exclude")]
rea = list(csv.DictReader(open(src / "2_reaudit_rounding_FILL_ME.csv", encoding="utf-8-sig")))
badr = [(r["audit_id"], r["annotator"]) for r in rea if r["q1_entailed_Y_or_N"].strip().upper() not in ("Y", "N") or r["q4_alt_reading_Y_or_N"].strip().upper() not in ("Y", "N")]
print(f"adjudication rows {len(adj)}, missing verdicts {len(bad)}; re-rating rows {len(rea)}, incomplete {len(badr)}")
if bad or badr: sys.exit("incomplete: nothing installed")
cols = [c for c in adj[0] if c not in ("category", "my_proposal")]
with open(ROOT / "artifacts/audit/adjudication.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows([{c: r[c] for c in cols} for r in adj])
shutil.copy(src / "2_reaudit_rounding_FILL_ME.csv", ROOT / "artifacts/audit/reaudit_rounding_filled.csv")
so = src / "pilot_v1.json"
if so.exists(): (ROOT / "artifacts/signoff").mkdir(exist_ok=True); shutil.copy(so, ROOT / "artifacts/signoff/pilot_v1.json"); print("installed signoff", json.loads(so.read_text(encoding="utf-8")))
print("installed adjudication + re-rating; re-run: uv run --frozen python scripts/audit.py agree")
