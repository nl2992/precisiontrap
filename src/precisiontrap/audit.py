"""Human audit of the text-to-encoding mapping: sheet builder, rating validation, agreement, adjudication list.
Annotators see the rendered text and the constraints each sentence is MEANT to encode, never the gold class or answer.
Gold is exact relative to the encoding; this audit checks whether the encoding represents the text."""
from __future__ import annotations
import csv, hashlib, json, pathlib, random
from fractions import Fraction as F
from precisiontrap.rendering import render

QUESTIONS = ["q1_all_encoded_entailed", "q2_missing_constraint", "q3_target_units_correct", "q4_alt_reading", "q5_natural_1to5"]
BIN = {"q1_all_encoded_entailed": "Y/N: does the text entail EVERY encoded constraint?",
       "q2_missing_constraint": "Y/N: does the text state a constraint relevant to the target that the encoding omits?",
       "q3_target_units_correct": "Y/N: are the target and unit correct for the question asked?",
       "q4_alt_reading": "Y/N: could a careful reader reasonably interpret the wording differently from the encoding?"}
def _n(x): x = F(x); return str(x.numerator) if x.denominator == 1 else str(float(x))
def fmt_record(rec):
    if rec[0] == "range":
        _, v, lo, hi = rec
        if lo is not None and hi is not None: return f"{v} = {_n(lo)}" if F(lo) == F(hi) else f"{_n(lo)} <= {v} <= {_n(hi)}"
        return f"{v} >= {_n(lo)}" if lo is not None else f"{v} <= {_n(hi)}"
    return " + ".join(f"{_n(c)}*{k}" for k, c in rec[1].items()).replace("+ -", "- ") + (f" <= {_n(rec[2])}" if rec[0] == "le" else f" = {_n(rec[2])}")

def target_text(r, it):
    fr = r["frame_vars"]; v = it["variant"]
    return {"V8": fr["vt"]}.get(v, f"{fr['va']} - {fr['vb']}")

def select(items, per_variant=8, seed=0):
    """Balanced: per_variant items per variant, distinct bases within a variant, spread over (frame, template)."""
    rs = random.Random(seed); out = []
    for v in sorted({i["variant"] for i in items}):
        pool = [i for i in items if i["variant"] == v]; rs.shuffle(pool)
        pool.sort(key=lambda i: 0)                                    # stable; rely on shuffle
        seen, picked, combos = set(), [], {}
        for i in pool:
            c = (i["frame"], i["template"])
            if i["base_id"] in seen: continue
            if combos.get(c, 0) >= max(1, -(-per_variant // 9)) and len(picked) < per_variant and any(combos.get((j["frame"], j["template"]), 0) == 0 for j in pool if j["base_id"] not in seen): continue
            picked.append(i); seen.add(i["base_id"]); combos[c] = combos.get(c, 0) + 1
            if len(picked) == per_variant: break
        assert len(picked) == per_variant, v
        out += picked
    return out

def build_sheets(root, per_variant=8, seed=0, annotators=("A", "B")):
    root = pathlib.Path(root); items = [json.loads(l) for l in (root / "configs/pilot/pilot_items.jsonl").read_text(encoding="utf-8").splitlines()]
    chosen = select(items, per_variant, seed); out = root / "artifacts" / "audit"; out.mkdir(parents=True, exist_ok=True)
    rows = []
    for it in chosen:
        r = render(it, it["frame"], it["template"])
        enc = "\n".join(f"[{cid}] " + " ; ".join(fmt_record(x) for x in recs) if recs else f"[{cid}] (no constraint intended)" for cid, recs in r["evidence_constraints"].items())
        rows.append(dict(audit_id=hashlib.sha256(it["item_id"].encode()).hexdigest()[:8], item_id=it["item_id"], document=r["document"], question=r["question"],
                         unit=r["unit"].replace("_", " "), target_encoded=target_text(r, it), encoded_constraints=enc))
    (out / "audit_key.json").write_text(json.dumps({r["audit_id"]: r["item_id"] for r in rows}, indent=1), encoding="utf-8")
    cols = ["audit_id", "document", "question", "unit", "target_encoded", "encoded_constraints"] + QUESTIONS + ["problem_sentences_or_notes"]
    for k, a in enumerate(annotators):
        order = rows[:]; random.Random(f"{seed}:{a}").shuffle(order)
        with open(out / f"annotator_{a}.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader()
            for r in order: w.writerow({**r, **{q: "" for q in QUESTIONS}, "problem_sentences_or_notes": ""})
    (out / "README_annotators.md").write_text(README, encoding="utf-8")
    return out, rows

README = """# Audit instructions (annotators work independently; do not discuss items before adjudication)
For each row read `document` and `question`. `encoded_constraints` shows what each sentence is MEANT to say as a formal constraint; `target_encoded` is the quantity asked for.
Fill, per row (Y or N; q5 is 1-5):
- q1_all_encoded_entailed: Y if the text entails EVERY encoded constraint (a constraint the text does not support, or states more weakly, is N).
- q2_missing_constraint: Y if the text states something relevant to the target that the encoding leaves out.
- q3_target_units_correct: Y if the encoded target and the unit match what the question asks.
- q4_alt_reading: Y if a careful reader could reasonably read the wording differently from the encoding (e.g. 'about', 'within', ambiguous direction).
- q5_natural_1to5: 1 = stilted or unnatural, 5 = reads like real financial prose.
Put sentence ids (s1, s2 ...) and a short reason in problem_sentences_or_notes whenever you answer q1=N, q2=Y, q3=N or q4=Y. Judge the TEXT, not whether the answer is easy. Do not look for the answer.
"""

def load_sheet(path):
    with open(path, newline="", encoding="utf-8-sig") as f: return {r["audit_id"]: r for r in csv.DictReader(f)}

def validate(sheet):
    errs = []
    for aid, r in sheet.items():
        for q in BIN:
            if r[q].strip().upper() not in ("Y", "N"): errs.append(f"{aid}: {q} must be Y or N, got {r[q]!r}")
        if r["q5_natural_1to5"].strip() not in {"1", "2", "3", "4", "5"}: errs.append(f"{aid}: q5 must be 1-5")
        flagged = r["q1_all_encoded_entailed"].upper() == "N" or r["q2_missing_constraint"].upper() == "Y" or r["q3_target_units_correct"].upper() == "N" or r["q4_alt_reading"].upper() == "Y"
        if flagged and not r["problem_sentences_or_notes"].strip(): errs.append(f"{aid}: flagged answer without notes")
    return errs

def kappa(a, b, labels):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return None if pe == 1 else (po - pe) / (1 - pe)

def issue(r):
    return (r["q1_all_encoded_entailed"].upper() == "N" or r["q2_missing_constraint"].upper() == "Y" or r["q3_target_units_correct"].upper() == "N"
            or r["q4_alt_reading"].upper() == "Y" or int(r["q5_natural_1to5"]) <= 2)

def agreement(A, B, expected=None):
    """If `expected` (the audit_key ids) is given, both sheets must contain exactly those ids: a missing row can never silently drop out."""
    if expected is not None and (set(A) != set(expected) or set(B) != set(expected)):
        raise ValueError(f"sheets must cover exactly the {len(expected)} audited items; A missing {len(set(expected) - set(A))}, B missing {len(set(expected) - set(B))}")
    ids = sorted(set(A) & set(B)); out = dict(n=len(ids))
    for q in BIN:
        a = [A[i][q].upper() for i in ids]; b = [B[i][q].upper() for i in ids]
        out[q] = dict(agree=sum(x == y for x, y in zip(a, b)) / len(ids), kappa=kappa(a, b, ["Y", "N"]), rate_A=a.count(("N" if q in ("q1_all_encoded_entailed", "q3_target_units_correct") else "Y")) / len(ids))
    a = [int(A[i]["q5_natural_1to5"]) for i in ids]; b = [int(B[i]["q5_natural_1to5"]) for i in ids]
    out["q5"] = dict(exact=sum(x == y for x, y in zip(a, b)) / len(ids), within1=sum(abs(x - y) <= 1 for x, y in zip(a, b)) / len(ids), mean_A=sum(a) / len(ids), mean_B=sum(b) / len(ids))
    ia, ib = [issue(A[i]) for i in ids], [issue(B[i]) for i in ids]
    out["any_issue"] = dict(agree=sum(x == y for x, y in zip(ia, ib)) / len(ids), kappa=kappa(ia, ib, [True, False]), flagged_either=sum(x or y for x, y in zip(ia, ib)))
    out["to_adjudicate"] = [i for i in ids if issue(A[i]) or issue(B[i]) or any(A[i][q].upper() != B[i][q].upper() for q in BIN)]
    return out

def write_adjudication(root, A, B, key, force=False):
    root = pathlib.Path(root); ag = agreement(A, B, set(key)); p = root / "artifacts" / "audit" / "adjudication.csv"
    if p.exists() and not force: raise FileExistsError(f"{p} exists: completed adjudication is never overwritten (pass force=True to replace)")
    cols = ["audit_id", "item_id", "document", "notes_A", "notes_B"] + [f"{q}_{x}" for q in QUESTIONS for x in "AB"] + ["final_verdict(pass|repair|exclude)", "final_note"]
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, cols); w.writeheader()
        for i in ag["to_adjudicate"]:
            w.writerow({"audit_id": i, "item_id": key[i], "document": A[i]["document"], "notes_A": A[i]["problem_sentences_or_notes"], "notes_B": B[i]["problem_sentences_or_notes"],
                        **{f"{q}_A": A[i][q] for q in QUESTIONS}, **{f"{q}_B": B[i][q] for q in QUESTIONS}})
    return ag, p

def adjudication_status(root, key):
    """audit_adjudicated is True only if all of: (1) the adjudication file covers EVERY item flagged by either annotator or on which they disagree
    (recomputed from the two sheets); (2) every row has a verdict; (3) every repair/exclude item has been removed from the ACTUAL frozen
    selection (configs/pilot/pilot_items.jsonl no longer lists its item_id); (4) every repair has a record in applied_exclusions.jsonl with
    reaudited=true (the replacement was audited in the amended selection). `key` maps audit_id -> item_id."""
    root = pathlib.Path(root); D = root / "artifacts" / "audit"; p = D / "adjudication.csv"; n = len(key)
    if not p.exists(): return dict(audit_items=n, audit_adjudicated=False, pending=None, reason="no adjudication file")
    A, B = load_sheet(D / "annotator_A.csv"), load_sheet(D / "annotator_B.csv"); flagged = set(agreement(A, B, set(key))["to_adjudicate"])
    rows = list(csv.DictReader(open(p, newline="", encoding="utf-8-sig"))); v = "final_verdict(pass|repair|exclude)"; have = {r["audit_id"] for r in rows}
    uncovered = sorted(flagged - have); bad = [r for r in rows if r[v].strip() not in ("pass", "repair", "exclude")]
    sel = {json.loads(l)["item_id"] for l in (root / "configs/pilot/pilot_items.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    act = [r for r in rows if r[v].strip() in ("repair", "exclude")]
    pf0 = root / "configs/pilot/pilot_prompts.jsonl"; pr0 = {json.loads(l)["item_id"] for l in pf0.read_text(encoding="utf-8").splitlines() if l.strip()} if pf0.exists() else set()
    still_scored = [r["audit_id"] for r in act if key[r["audit_id"]] in sel or key[r["audit_id"]] in pr0]         # removed from items AND prompts (the runner consumes prompts)
    ap = D / "applied_exclusions.jsonl"
    applied = {j["audit_id"]: j for j in (json.loads(l) for l in ap.read_text(encoding="utf-8").splitlines() if l.strip())} if ap.exists() else {}
    pf_ = root / "configs/pilot/pilot_prompts.jsonl"; pr = {json.loads(l)["item_id"] for l in pf_.read_text(encoding="utf-8").splitlines() if l.strip()} if pf_.exists() else set()
    rp = D / "replacement_ratings.csv"; rat = {}
    if rp.exists():
        for r in csv.DictReader(open(rp, newline="", encoding="utf-8-sig")): rat.setdefault(r["item_id"], {})[r["annotator"].strip()] = r["verdict"].strip().lower()
    def repaired_ok(j):         # a repair needs a NAMED replacement in the amended scored items AND prompts, with completed 'pass' ratings from >= 2 annotators in replacement_ratings.csv
        rep = j.get("replacement_item_id"); rr = rat.get(rep, {})
        return bool(j.get("reaudited") and rep and rep in sel and rep in pr and rep != j.get("item_id_removed") and len(rr) >= 2 and all(x == "pass" for x in rr.values()))
    unreaudited = [r["audit_id"] for r in act if r[v].strip() == "repair" and not repaired_ok(applied.get(r["audit_id"], {}))]
    ok = not uncovered and not bad and not still_scored and not unreaudited
    return dict(audit_items=n, audit_adjudicated=ok, pending=len(bad), uncovered=len(uncovered), still_in_selection=len(still_scored), repairs_not_reaudited=len(unreaudited),
                repair=sum(r[v] == "repair" for r in rows), exclude=sum(r[v] == "exclude" for r in rows))
