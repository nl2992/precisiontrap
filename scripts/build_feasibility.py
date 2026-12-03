"""Build the small document-grounded feasibility set from a FinQA split (default: dev; train is incomplete locally; test is reserved for confirmation).
usage: build_feasibility.py [split] [n_sources]. Writes artifacts/feasibility/items.jsonl, eligibility.json and review.md for the human audit."""
import collections, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.data.doc_layer import build_items, candidate, stimulus
split = sys.argv[1] if len(sys.argv) > 1 else "dev"; n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
if split == "test": sys.exit("FinQA test is reserved for the confirmation study")
entries = json.loads((ROOT / f"data/raw/finqa/{split}.json").read_text(encoding="utf-8"))      # raises on a truncated download
elig = collections.Counter((candidate(e)[1] or "ELIGIBLE").split("(")[0] for e in entries)
items, excl = build_items(entries, n)
out = ROOT / "artifacts" / "feasibility"; out.mkdir(parents=True, exist_ok=True)
(out / "items.jsonl").write_text("".join(json.dumps(i) + "\n" for i in items), encoding="utf-8")
(out / "eligibility.json").write_text(json.dumps(dict(split=split, n_entries=len(entries), eligibility=dict(elig.most_common()), selection_exclusions=excl), indent=1), encoding="utf-8")
md = [f"# Feasibility review sheet ({split}, {len({i['source_id'] for i in items})} sources, {len(items)} items)\nJudge TEXT vs the stated gold. For each item: is the formal system entailed by the document, does anything else in the context state the edited quantity, is the target/period unambiguous?\n"]
for i in items:
    md.append(f"## {i['item_id']}  [{i['variant']}]  gold={i['gold_cls']} [{i['gold_lo']}, {i['gold_hi']}] lo_inf={i['gold_lo_inf']}\nQuestion: {i['question']}\nEdits: {i['edits']}\n\nPROSE: {' '.join(i['prose'])}\n\nDOCUMENT:\n```\n{i["document"]}\n```\n")
(out / "review.md").write_text("\n".join(md), encoding="utf-8")
NL = chr(10); FENCE = chr(96) * 3
(out / "stimuli.md").write_text((NL * 2).join(f"## {i['item_id']} [{i['variant']}] REP={r}" + NL + FENCE + NL + stimulus(i, r) + NL + FENCE for i in items for r in ("formal", "prose", "document")), encoding="utf-8")
print(f"entries={len(entries)} eligible={elig['ELIGIBLE']} items={len(items)}"); print(dict(elig.most_common(8)))
