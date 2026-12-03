"""Score cached pilot outputs and print the descriptive report + gate readout. No model calls."""
import glob, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.analysis import score_outputs, report, gates
from precisiontrap.runner_guard import load_frozen
proto, _ = load_frozen(ROOT)
items = {r["item_id"]: r for r in map(json.loads, (ROOT / proto["selection"]["items_file"]).read_text(encoding="utf-8").splitlines())}
import re
meta = {}
for r in map(json.loads, (ROOT / proto["selection"]["prompts_file"]).read_text(encoding="utf-8").splitlines()):
    if r["arm"] == "B2": meta[r["item_id"]] = re.findall(r"\[(s\d+)\]", r["prompt"])
outs = [json.loads(l) for f in glob.glob(str(ROOT / "artifacts/runs/pilot_v1/outputs_*.jsonl")) for l in open(f, encoding="utf-8")]
if not outs: sys.exit("no outputs yet")
rows = score_outputs(outs, items, meta); (ROOT / "artifacts/runs/pilot_v1/scored.json").write_text(json.dumps(rows), encoding="utf-8")
rep = report(rows); print(json.dumps({k: {x: v[x] for x in ("n", "outcomes", "exact_set", "exact_ci", "parse_fail_rate", "truncated_rate")} for k, v in rep.items()}, indent=1)); print(json.dumps(gates(rows), indent=1))
