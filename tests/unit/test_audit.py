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

def _setup(tmp_path):
    (tmp_path / "configs/pilot").mkdir(parents=True); shutil.copy(ROOT / "configs/pilot/pilot_items.jsonl", tmp_path / "configs/pilot")
    out, _ = au.build_sheets(tmp_path); A, B = au.load_sheet(out / "annotator_A.csv"), au.load_sheet(out / "annotator_B.csv"); return out, A, B, json.loads((out / "audit_key.json").read_text())

def _save(path, A):
    cols = list(next(iter(A.values())).keys())
    with open(path, "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(A.values())

def test_validation_and_agreement(tmp_path):
    out, A, B, key = _setup(tmp_path); assert len(au.validate(A)) > 100
    _fill(A); _fill(B); assert au.validate(A) == [] and au.validate(B) == []
    ids = sorted(A); A[ids[0]]["q4_alt_reading"] = "Y"
    assert "flagged answer without notes" in au.validate(A)[0]; A[ids[0]]["problem_sentences_or_notes"] = "s1 ambiguous"
    B[ids[1]].update(q1_all_encoded_entailed="N", problem_sentences_or_notes="s2 unsupported")
    ag = au.agreement(A, B, set(key)); assert ag["n"] == 64 and set(ag["to_adjudicate"]) == {ids[0], ids[1]} and ag["q1_all_encoded_entailed"]["agree"] == 63 / 64

def test_exclusion_must_reach_the_frozen_selection(tmp_path):
    import pytest
    out, A, B, key = _setup(tmp_path); _fill(A); _fill(B); ids = sorted(A)
    A[ids[0]]["q4_alt_reading"] = "Y"; A[ids[0]]["problem_sentences_or_notes"] = "s1"; B[ids[1]].update(q1_all_encoded_entailed="N", problem_sentences_or_notes="s2")
    _save(out / "annotator_A.csv", A); _save(out / "annotator_B.csv", B)
    _, p = au.write_adjudication(tmp_path, A, B, key)
    with pytest.raises(FileExistsError): au.write_adjudication(tmp_path, A, B, key)
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig"))); v = "final_verdict(pass|repair|exclude)"; assert len(rows) == 2
    assert au.adjudication_status(tmp_path, key)["pending"] == 2 and not au.adjudication_status(tmp_path, key)["audit_adjudicated"]
    rows[0][v] = "exclude"; rows[1][v] = "repair"; _save(p, {i: r for i, r in enumerate(rows)})
    st = au.adjudication_status(tmp_path, key); assert not st["audit_adjudicated"] and st["still_in_selection"] == 2       # verdicts alone change nothing
    sel = tmp_path / "configs/pilot/pilot_items.jsonl"; drop = {key[r["audit_id"]] for r in rows}
    sel.write_text("".join(l for l in sel.read_text().splitlines(True) if json.loads(l)["item_id"] not in drop))      # the amended selection
    stale = tmp_path / "configs/pilot/pilot_prompts.jsonl"; stale.write_text(json.dumps(dict(item_id=sorted(drop)[0], arm="B0", prompt="old")) + chr(10))
    assert au.adjudication_status(tmp_path, key)["still_in_selection"] >= 1                                           # a stale prompt of a removed item still blocks completion
    stale.write_text("")
    (out / "applied_exclusions.jsonl").write_text(json.dumps(dict(audit_id=rows[0]["audit_id"])) + chr(10))
    st = au.adjudication_status(tmp_path, key); assert not st["audit_adjudicated"] and st["repairs_not_reaudited"] == 1       # the repair still needs its re-audit
    (out / "applied_exclusions.jsonl").write_text(json.dumps(dict(audit_id=rows[1]["audit_id"], reaudited=True)) + chr(10))
    assert not au.adjudication_status(tmp_path, key)["audit_adjudicated"]                    # a bare reaudited=true flag is no longer enough
    keep = next(json.loads(l)["item_id"] for l in sel.read_text().splitlines() if l.strip())
    pf = tmp_path / "configs/pilot/pilot_prompts.jsonl"; pf.write_text(json.dumps(dict(item_id=keep, arm="B0", prompt="x")) + chr(10))
    rec = dict(audit_id=rows[1]["audit_id"], reaudited=True, replacement_item_id="NOT_IN_SELECTION"); (out / "applied_exclusions.jsonl").write_text(json.dumps(rec) + chr(10))
    assert not au.adjudication_status(tmp_path, key)["audit_adjudicated"]
    rec["replacement_item_id"] = keep; (out / "applied_exclusions.jsonl").write_text(json.dumps(rec) + chr(10))
    assert not au.adjudication_status(tmp_path, key)["audit_adjudicated"]                    # no completed ratings yet
    rp = out / "replacement_ratings.csv"; rp.write_text("item_id,annotator,verdict" + chr(10) + f"{keep},A,pass" + chr(10))
    assert not au.adjudication_status(tmp_path, key)["audit_adjudicated"]                    # one annotator is not a completed audit
    rp.write_text("item_id,annotator,verdict" + chr(10) + f"{keep},A,pass" + chr(10) + f"{keep},B,fail" + chr(10))
    assert not au.adjudication_status(tmp_path, key)["audit_adjudicated"]                    # a failing rating blocks
    rp.write_text("item_id,annotator,verdict" + chr(10) + f"{keep},A,pass" + chr(10) + f"{keep},B,pass" + chr(10))
    assert au.adjudication_status(tmp_path, key)["audit_adjudicated"] is True
    pf.write_text(""); assert not au.adjudication_status(tmp_path, key)["audit_adjudicated"]  # replacement absent from the amended prompt selection
    pf.write_text(json.dumps(dict(item_id=keep, arm="B0", prompt="x")) + chr(10))
    rows2 = rows[:1]; _save(p, {0: rows2[0]}); assert au.adjudication_status(tmp_path, key)["uncovered"] == 1                  # a dropped flagged row is detected
