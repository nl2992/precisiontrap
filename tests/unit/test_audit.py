import csv, json, collections, shutil, pathlib
from precisiontrap import audit as au
ROOT = pathlib.Path(__file__).resolve().parents[2]

def test_sheet_balance_and_no_gold_leak(tmp_path):
    (tmp_path / "configs/pilot").mkdir(parents=True); shutil.copy(ROOT / "configs/pilot/pilot_items.jsonl", tmp_path / "configs/pilot")
    out, rows = au.build_sheets(tmp_path)
    items = {json.loads(l)["item_id"]: json.loads(l) for l in (tmp_path / "configs/pilot/pilot_items.jsonl").read_text().splitlines()}
    assert len(rows) == 64 and collections.Counter(items[r["item_id"]]["variant"] for r in rows) == {v: 8 for v in {i["variant"] for i in items.values()}}
    for v in {i["variant"] for i in items.values()}:
        assert len({items[r["item_id"]]["base_id"] for r in rows if items[r["item_id"]]["variant"] == v}) == 8
    txt = (out / "annotator_A.csv").read_text(encoding="utf-8-sig").lower()
    for bad in ("gold", "bounded", "infeasible", "unbounded", "variant", "v10", "difference-0"): assert bad not in txt, bad
    A, B = au.load_sheet(out / "annotator_A.csv"), au.load_sheet(out / "annotator_B.csv")
    assert set(A) == set(B) and len(A) == 64 and list(A) != list(B)                      # same items, different order
    assert all(r["encoded_constraints"] for r in A.values())

def _fill(sheet, **over):
    for r in sheet.values():
        r.update(q1_all_encoded_entailed="Y", q2_missing_constraint="N", q3_target_units_correct="Y", q4_alt_reading="N", q5_natural_1to5="4", **over)

def test_validation_agreement_and_adjudication(tmp_path):
    (tmp_path / "configs/pilot").mkdir(parents=True); shutil.copy(ROOT / "configs/pilot/pilot_items.jsonl", tmp_path / "configs/pilot")
    out, _ = au.build_sheets(tmp_path); A, B = au.load_sheet(out / "annotator_A.csv"), au.load_sheet(out / "annotator_B.csv")
    assert len(au.validate(A)) > 100                                                    # blank sheets are rejected loudly
    _fill(A); _fill(B); assert au.validate(A) == [] and au.validate(B) == []
    ids = sorted(A); A[ids[0]]["q4_alt_reading"] = "Y"
    assert "flagged answer without notes" in au.validate(A)[0]; A[ids[0]]["problem_sentences_or_notes"] = "s1 ambiguous"
    B[ids[1]].update(q1_all_encoded_entailed="N", problem_sentences_or_notes="s2 unsupported")
    ag = au.agreement(A, B); assert ag["n"] == 64 and set(ag["to_adjudicate"]) == {ids[0], ids[1]} and ag["q1_all_encoded_entailed"]["agree"] == 63 / 64
    key = json.loads((out / "audit_key.json").read_text()); _, p = au.write_adjudication(tmp_path, A, B, key)
    assert au.adjudication_status(tmp_path, set(key))["audit_adjudicated"] is False
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig"))); v = "final_verdict(pass|repair|exclude)"
    for r in rows: r[v] = "pass"
    with open(p, "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    assert au.adjudication_status(tmp_path, set(key))["audit_adjudicated"] is True


def test_missing_rows_and_overwrite_protection(tmp_path):
    import pytest
    (tmp_path / "configs/pilot").mkdir(parents=True); shutil.copy(ROOT / "configs/pilot/pilot_items.jsonl", tmp_path / "configs/pilot")
    out, _ = au.build_sheets(tmp_path); A, B = au.load_sheet(out / "annotator_A.csv"), au.load_sheet(out / "annotator_B.csv"); key = json.loads((out / "audit_key.json").read_text())
    _fill(A); _fill(B); del B[sorted(B)[0]]
    with pytest.raises(ValueError): au.agreement(A, B, set(key))
    B = au.load_sheet(out / "annotator_B.csv"); _fill(B); _, p = au.write_adjudication(tmp_path, A, B, key)
    with pytest.raises(FileExistsError): au.write_adjudication(tmp_path, A, B, key)
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    if rows:
        v = "final_verdict(pass|repair|exclude)"; rows[0][v] = "exclude"
        for r in rows[1:]: r[v] = "pass"
        with open(p, "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
        assert au.adjudication_status(tmp_path, set(key))["audit_adjudicated"] is False          # exclusion not yet applied
        (tmp_path / "artifacts/audit/applied_exclusions.jsonl").write_text(json.dumps(dict(audit_id=rows[0]["audit_id"])) + chr(10))
        assert au.adjudication_status(tmp_path, set(key))["audit_adjudicated"] is True
