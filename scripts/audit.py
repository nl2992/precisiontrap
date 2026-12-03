"""usage: audit.py build | check | agree
build: write annotator sheets (64 items, 8 per variant). check: validate both filled sheets. agree: kappa + adjudication.csv + status."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap import audit as au
cmd = sys.argv[1] if len(sys.argv) > 1 else "build"; D = ROOT / "artifacts" / "audit"
if cmd == "build":
    out, rows = au.build_sheets(ROOT); print(f"{len(rows)} items -> {out}")
else:
    A, B = au.load_sheet(D / "annotator_A.csv"), au.load_sheet(D / "annotator_B.csv")
    errs = [f"A {e}" for e in au.validate(A)] + [f"B {e}" for e in au.validate(B)]
    if errs: sys.exit("\n".join(errs[:40]) + f"\n{len(errs)} problems")
    if cmd == "check": print("both sheets valid, n =", len(A))
    elif (D / "adjudication.csv").exists():          # completion check: never recreate a possibly human-filled file
        print(au.adjudication_status(ROOT, json.loads((D / "audit_key.json").read_text())))
    else:
        ag, p = au.write_adjudication(ROOT, A, B, json.loads((D / "audit_key.json").read_text()))
        print(json.dumps({k: v for k, v in ag.items() if k != "to_adjudicate"}, indent=1, default=str)); print(len(ag["to_adjudicate"]), "rows to adjudicate ->", p)
        print(au.adjudication_status(ROOT, json.loads((D / 'audit_key.json').read_text())))
