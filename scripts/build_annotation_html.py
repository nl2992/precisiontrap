"""Build ONE self-contained annotation page: artifacts/audit/annotate.html (64 pilot-audit rows + the exemplar document items).
Each annotator opens it in a browser, picks A or B, works independently (autosaves in the browser), and exports CSV files in the exact format audit.py expects."""
import csv, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.data.doc_layer import stimulus
from precisiontrap.audit import QUESTIONS, BIN
D = ROOT / "artifacts" / "audit"
rows = list(csv.DictReader(open(D / "annotator_A.csv", encoding="utf-8-sig")))
ex = [json.loads(l) for l in open(ROOT / "artifacts/feasibility/items.jsonl", encoding="utf-8")]
exemplars = [dict(item_id=i["item_id"], variant=i["variant"], question=i["question"], formal=stimulus(i, "formal"), prose=stimulus(i, "prose"), document=stimulus(i, "document")) for i in ex]
data = dict(pilot=[{k: r[k] for k in ("audit_id", "document", "question", "unit", "target_encoded", "encoded_constraints")} for r in rows], exemplars=exemplars, questions=QUESTIONS, bin=BIN,
            columns=["audit_id", "document", "question", "unit", "target_encoded", "encoded_constraints"] + QUESTIONS + ["problem_sentences_or_notes"])
HTML = open(ROOT / "scripts" / "annotate_template.html", encoding="utf-8").read().replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
(D / "annotate.html").write_text(HTML, encoding="utf-8"); print("wrote", D / "annotate.html", len(rows), "pilot rows,", len(exemplars), "exemplar items")
