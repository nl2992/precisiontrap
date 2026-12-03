"""Controlled-natural-language rendering of manifest items. Model-facing text only: gold fields are never read here except
to render the evidence values. Each template records, per evidence sentence, the hidden constraint it is MEANT to express
(`evidence_constraints`); tests re-derive the formal system from those records and compare gold, so wording cannot silently
drift from the encoding. That is a consistency check, not a substitute for the human audit of naturalness/entailment."""
from __future__ import annotations
from fractions import Fraction as F
from precisiontrap.schemas import ANSWER_SCHEMA

FRAMES = {   # nouns for a, b, and the target a-b
    "profit":   dict(a="revenue", b="operating costs", t="profit", va="revenue", vb="cost", vt="profit"),
    "netsales": dict(a="gross sales", b="returns and allowances", t="net sales", va="gross_sales", vb="returns", vt="net_sales"),
    "equity":   dict(a="total assets", b="total liabilities", t="shareholders' equity", va="assets", vb="liabilities", vt="equity"),
}
TEMPLATES = ("T1", "T2", "T3")
def _n(x): x = F(x); return str(x.numerator) if x.denominator == 1 else str(float(x))

def _sentences(item, fr, tpl):
    """list of (text, [constraint records]); record = ("range", var, lo, hi) | ("eq", {var: coef}, rhs)."""
    a, b, v = F(item["a"]), F(item["b"]), item["variant"]; u = item["unit"].replace("_", " ")
    A, B, VA, VB, VT = fr["a"], fr["b"], fr["va"], fr["vb"], fr["vt"]
    pick = lambda *opts: opts[TEMPLATES.index(tpl)]
    ex = lambda n, val, var: (pick(f"The company reported {n} of {_n(val)} {u}.", f"{n.capitalize()} came to exactly {_n(val)} {u}.",
                                     f"According to the filing, {n} totalled {_n(val)} {u}."), [("range", var, val, val)])
    if v in ("V0",): return [ex(A, a, VA), ex(B, b, VB)]
    if v == "V1c":
        s1 = pick(f"The company reported {A} of about {_n(a)} {u}; the ledger confirms the exact figure is {_n(a)} {u}.",
                  f"{A.capitalize()} are roughly {_n(a)} {u}, and the precise ledger amount is exactly {_n(a)} {u}.",
                  f"Approximately {_n(a)} {u} of {A} were recorded; the audited amount is exactly {_n(a)} {u}.")
        s2 = pick(f"{B.capitalize()} were around {_n(b)} {u}, precisely {_n(b)} {u} per the ledger.",
                  f"The ledger puts {B} at exactly {_n(b)} {u} (reported as roughly {_n(b)}).",
                  f"{B.capitalize()}: about {_n(b)} {u}; the exact audited figure is {_n(b)} {u}.")
        return [(s1, [("range", VA, a, a)]), (s2, [("range", VB, b, b)])]
    if v == "V1":
        h = F(1, 2)
        def r(n, val, var): return (pick(f"{n.capitalize()} are shown rounded to the nearest unit as {_n(val)} {u}; the true value differs from this figure by at most 0.5 {u}.",
                                         f"{n.capitalize()} are reported as {_n(val)} {u}, rounded; the unrounded amount is within 0.5 {u} of {_n(val)}.",
                                         f"The displayed {n} of {_n(val)} {u} is rounded, and the real figure is no more than 0.5 {u} away from it."), [("range", var, val - h, val + h)])
        return [r(A, a, VA), r(B, b, VB)]
    if v == "V2":
        return [(pick(f"{A.capitalize()} were between {_n(a-1)} and {_n(a+1)} {u}.", f"{A.capitalize()} fell somewhere from {_n(a-1)} to {_n(a+1)} {u}, inclusive.",
                      f"The filing gives {A} as at least {_n(a-1)} and at most {_n(a+1)} {u}."), [("range", VA, a - 1, a + 1)]),
                (pick(f"{B.capitalize()} were between {_n(b)} and {_n(b+2)} {u}.", f"{B.capitalize()} fell somewhere from {_n(b)} to {_n(b+2)} {u}, inclusive.",
                      f"The filing gives {B} as at least {_n(b)} and at most {_n(b+2)} {u}."), [("range", VB, b, b + 2)])]
    if v == "V3":
        return [ex(A, a, VA), (pick(f"The filing does not state {B}; they cannot be negative.", f"{B.capitalize()} are not disclosed anywhere in the document, but they are never below zero.",
                                    f"No figure is given for {B}, which are nonnegative by nature."), [("range", VB, F(0), None)])]
    if v == "V8":
        d = a - b
        return [ex(A, a, VA), ex(B, b, VB),
                (pick(f"By definition, {fr['t']} equals {A} minus {B}.", f"{fr['t'].capitalize()} is computed as {A} less {B}.", f"{fr['t'].capitalize()} is defined as {A} minus {B}."),
                 [("eq", {VT: 1, VA: -1, VB: 1}, F(0))]),
                (pick(f"Management states that {fr['t']} was {_n(d+5)} {u}.", f"The report gives {fr['t']} as {_n(d+5)} {u}.", f"A headline figure says {fr['t']} was {_n(d+5)} {u}."), [("eq", {VT: 1}, d + 5)])]
    if v == "V9":
        d = a - b
        return [(pick(f"Neither {A} nor {B} is reported individually.", f"The document gives no separate figure for {A} or for {B}.", f"Individual amounts for {A} and {B} are withheld."), []),
                (pick(f"It does state that {A} exceeded {B} by exactly {_n(d)} {u}.", f"The gap between {A} and {B} was exactly {_n(d)} {u}, with {A} higher.",
                      f"{A.capitalize()} minus {B} was precisely {_n(d)} {u}."), [("eq", {VA: 1, VB: -1}, d)])]
    if v == "V10":
        k = 2
        return [(pick(f"{A.capitalize()} were within {k} {u} of {_n(a)} {u}.", f"{A.capitalize()} lie between {_n(a-k)} and {_n(a+k)} {u}.", f"The filing places {A} from {_n(a-k)} up to {_n(a+k)} {u}."), [("range", VA, a - k, a + k)]),
                (pick(f"{B.capitalize()} were within {k} {u} of {_n(b)} {u}.", f"{B.capitalize()} lie between {_n(b-k)} and {_n(b+k)} {u}.", f"The filing places {B} from {_n(b-k)} up to {_n(b+k)} {u}."), [("range", VB, b - k, b + k)]),
                (pick(f"Together, {A} and {B} total exactly {_n(a+b)} {u}.", f"The two amounts, {A} and {B}, add up to precisely {_n(a+b)} {u}.", f"{A.capitalize()} plus {B} comes to exactly {_n(a+b)} {u}."), [("eq", {VA: 1, VB: 1}, a + b)])]
    raise ValueError(v)

def question(item, fr):
    if item["variant"] == "V10": return f"What is the combined total of {fr['a']} and {fr['b']}?"
    if item["variant"] == "V8": return f"What was {fr['t']}?"
    return f"What was {fr['t']} (that is, {fr['a']} minus {fr['b']})?"

def render(item: dict, frame="profit", template="T1"):
    """-> dict(document, question, evidence [{id,text}], unit, evidence_constraints (HIDDEN; for tests/oracle only), lineage)."""
    fr = FRAMES[frame]; sents = _sentences(item, fr, template)
    ev = [dict(id=f"s{i+1}", text=t) for i, (t, _) in enumerate(sents)]
    cons = {f"s{i+1}": c for i, (_, c) in enumerate(sents)}
    return dict(item_id=item["item_id"], base_id=item["base_id"], variant=item["variant"], frame=frame, template=template,
                document=" ".join(f"[s{i+1}] {t}" for i, (t, _) in enumerate(sents)), question=question(item, fr), evidence=ev, unit=item["unit"],
                evidence_constraints=cons, target_var=fr["vt"] if item["variant"] == "V8" else None, frame_vars=fr)

def evidence_system(r, item):
    """Re-derive the formal system from a rendering's hidden records (consistency test + oracle-constraints arm)."""
    from precisiontrap.gold import System
    fr = r["frame_vars"]; v = item["variant"]
    names = [fr["va"], fr["vb"]] + ([fr["vt"]] if v == "V8" else []); S = System(names)
    for cid, recs in r["evidence_constraints"].items():
        for rec in recs:
            if rec[0] == "range":
                _, var, lo, hi = rec
                if lo is not None: S.lo[var] = F(lo)
                if hi is not None: S.hi[var] = F(hi)
            else: S.eq.append((rec[1], F(rec[2])))
    t = {fr["va"]: 1, fr["vb"]: 1} if v == "V10" else {fr["vt"]: 1} if v == "V8" else {fr["va"]: 1, fr["vb"]: -1}
    return S, t

# ---- arms: model-facing prompts. Same evidence + same answer schema for B0-B2; B3 asks for a constraint record. ----
ARMS = {
 "B0": "Answer the question using the document.",
 "B1": "Answer the question using the document. Do not invent information that the document does not provide; if the document is insufficient, say so.",
 "B2": "Report the tightest answer set that the document justifies: every value consistent with all the statements, and no more. Statements about rounding, ranges and relations all restrict what is possible. If the statements contradict each other, answer inconsistent. Do not guess a single value unless only one value is possible.",
}
def build_prompt(r: dict, arm: str) -> str:
    head = f"Document:\n{r['document']}\n\nQuestion: {r['question']}\nUnit: {r['unit'].replace('_',' ')}\n\n"
    if arm in ARMS:
        return head + ARMS[arm] + f"\nRespond with one JSON object and nothing else, in this form:\n{ANSWER_SCHEMA}\nUse explicit endpoints; write infinite ends as \"-inf\" or \"inf\"."
    if arm == "B3":
        return (head + "Translate the document into a linear constraint record; do not compute the answer. Respond with one JSON object:\n"
                '{"variables": ["name", ...], "constraints": [{"coefficients": {"name": "1"}, "relation": "=" | "<=" | ">=", "rhs": "<decimal>", "evidence_id": "s1"}], '
                '"target": {"name": "coefficient"}}\nEvery constraint must cite the evidence id of the sentence that states it. Only use constraints the document states.')
    raise ValueError(arm)
