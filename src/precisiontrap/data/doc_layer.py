"""Document-grounded feasibility layer over FinQA (see docs/document_layer_protocol.md). Linear programs only (add/subtract of two table numbers).
Every item carries three equivalent representations (formal / controlled prose / document) of ONE formal system whose gold comes from the exact engine,
the explicit intervention list, and the redundancy audit that guards against the edited value surviving elsewhere in the context."""
from __future__ import annotations
import re
from fractions import Fraction as F
from precisiontrap.gold import System, identify

_TOK = re.compile(r"(?<![\w.])\(?-?\$?\s?\d[\d,]*(?:\.\d+)?\)?%?(?![\w])")

def norm_num(tok):
    t = tok.strip()
    m = re.fullmatch(r"-?\s*\$?\s*([\d,]+(?:\.\d+)?)\s*\(\s*\$?\s*([\d,]+(?:\.\d+)?)\s*\)", t)         # duplicated rendering "-1035 ( 1035 )": one negative number, not 10351035
    if m and m.group(1) == m.group(2): return -F(m.group(1).replace(",", ""))
    m = re.fullmatch(r"\(?\s*\$?\s*([\d,]+(?:\.\d+)?)\s*%?\s*\)?\s*\(\s*\$?\s*([\d,]+(?:\.\d+)?)\s*%?\s*\)", t)       # "14% ( 14 % )": duplicated positive rendering
    if m and m.group(1) == m.group(2): return F(m.group(1).replace(",", ""))
    neg = t.startswith("(") and t.endswith(")") or t.startswith("-")
    t = re.sub(r"[()$%\s,\-]", "", t)
    if not re.fullmatch(r"\d+(\.\d+)?", t): return None
    v = F(t); return -v if neg else v

def numeric_tokens(text):
    return [(m.group(0), norm_num(m.group(0))) for m in _TOK.finditer(text) if norm_num(m.group(0)) is not None]

PROG = re.compile(r"^(add|subtract)\(([^,()]+),\s*([^,()]+)\)$")

def context_cells(entry):
    """list of (kind, where, text) over the WHOLE supplied context: pre-text sentences, table cells, post-text sentences."""
    out = [("pre", i, s) for i, s in enumerate(entry["pre_text"])] + [("post", i, s) for i, s in enumerate(entry["post_text"])]
    for r, row in enumerate(entry["table"]):
        for c, cell in enumerate(row): out.append(("cell", (r, c), str(cell)))
    return out

def table_values(table):
    """{(r, c): value} for every parseable numeric table cell."""
    return {(r, c): norm_num(str(x)) for r, row in enumerate(table) for c, x in enumerate(row) if norm_num(str(x)) is not None}

def reconstructible(table, loc, max_line=12):
    """Arithmetic-reconstruction audit: is the value at `loc` recoverable from the OTHER cells of its row or column as a subset sum (components -> total)
    or as another cell minus a subset sum (total - other components)? Repeated numerals are not enough: ordinary accounting totals defeat the intervention."""
    vals = table_values(table); v = vals.get(loc)
    if v is None: return False
    for line in ([k for k in vals if k[0] == loc[0] and k != loc], [k for k in vals if k[1] == loc[1] and k != loc]):
        xs = [vals[k] for k in line][:max_line]; n = len(xs)
        for mask in range(1, 1 << n):
            sub = [xs[i] for i in range(n) if mask >> i & 1]; ssum = sum(sub)
            if len(sub) >= 2 and ssum == v: return True                                    # components sum to the value
            if len(sub) >= 2:
                for i in range(n):                                                          # another cell (a total) minus the other components
                    if not mask >> i & 1 and xs[i] - ssum == v: return True
            elif len(sub) == 1:
                for i in range(n):
                    if not mask >> i & 1 and xs[i] - ssum == v and xs[i] != v: return True    # difference of two other cells (only reported when it differs from a plain copy)
    return False

CLEAN_HEADER = re.compile(r"^\s*(?:(?:december|june|september|march|january|[a-z]{3,9})\.?\s*\d{0,2},?\s*)?(?:19|20)\d\d\s*$|^\s*(?:fiscal\s*)?(?:19|20)\d\d\s*$", re.I)

def candidate(entry):
    """Return a candidate dict or (None, reason). Eligibility: single add/subtract of two non-constant operands, each value occurring exactly once
    in the whole context and located in a table cell; answer equals recomputation."""
    prog = entry["qa"].get("program", "").replace("\n", "")
    m = PROG.match(prog)
    if not m: return None, "program_not_single_add_subtract"
    op, x, y = m.group(1), m.group(2).strip(), m.group(3).strip()
    if x.startswith(("const_", "#")) or y.startswith(("const_", "#")): return None, "constant_or_reference_operand"
    va, vb = norm_num(x), norm_num(y)
    if va is None or vb is None or va == vb: return None, "operand_unparsable_or_equal"
    if "%" in x or "%" in y: return None, "percentage_operand"
    cells = context_cells(entry); loc = {}
    for key, v in (("a", va), ("b", vb)):
        hits = [(k, w, t) for k, w, t in cells for tok, val in numeric_tokens(t) if val == v or val == -v]
        if len(hits) != 1: return None, f"redundancy_audit_failed({key}:{len(hits)}_occurrences)"
        if hits[0][0] != "cell": return None, f"operand_{key}_not_in_table"
        loc[key] = hits[0][1]
    for key in ("a", "b"):
        if reconstructible(entry["table"], loc[key]): return None, f"arithmetic_reconstruction({key})"
        if not CLEAN_HEADER.match(str(entry["table"][0][loc[key][1]])) or not str(entry["table"][loc[key][0]][0]).strip() or norm_num(str(entry["table"][loc[key][0]][0])) is not None:
            return None, f"header_or_row_label_not_clean({key})"
    res = va + vb if op == "add" else va - vb
    for kind, where, text in context_cells(entry):
        if kind in ("pre", "post") and any(v is not None and abs(v) == abs(res) and res != 0 for _, v in numeric_tokens(text)): return None, "target_stated_in_text"
    try:
        if abs(F(str(entry["qa"]["exe_ans"])) - res) > F(1, 100) and abs(F(str(entry["qa"]["exe_ans"])) * 100 - res) > F(1, 10): return None, "answer_mismatch"
    except Exception: return None, "answer_unparsable"
    t = entry["table"]
    lab = lambda rc: (str(t[rc[0]][0]).strip() or f"row {rc[0]}", str(t[0][rc[1]]).strip() or f"column {rc[1]}")
    return dict(op=op, a=va, b=vb, loc_a=loc["a"], loc_b=loc["b"], label_a=lab(loc["a"]), label_b=lab(loc["b"]), result=res), None

VARIANTS = ("D0", "D1", "D3", "D9")
NONNEG = ("revenue", "sales", "expense", "cost", "asset", "liabilit", "debt", "inventor", "equipment", "property", "plant", "deposit", "loans", "capital", "shares", "stock", "payable", "receivable")
def inherently_nonnegative(label):
    """D3 asserts 'cannot be negative': only emitted when the operand's own row label names an inherently nonnegative quantity (net income, changes, etc. are not)."""
    return any(k in label[0].lower() for k in NONNEG)
def formal(c, v):
    """Formal system + target for a candidate under variant v (names x1=a, x2=b); sign s=+1 for add, -1 for subtract."""
    s = 1 if c["op"] == "add" else -1; a, b = c["a"], c["b"]; S = System(["x1", "x2"]); t = {"x1": 1, "x2": s}
    if v == "D0": S.lo = {"x1": a, "x2": b}; S.hi = {"x1": a, "x2": b}
    elif v == "D1": S.lo = {"x1": a - F(1, 2), "x2": b}; S.hi = {"x1": a + F(1, 2), "x2": b}          # operand a rounded; b exact
    elif v == "D3": S.lo = {"x1": a, "x2": F(0)}; S.hi = {"x1": a}                                      # operand b not reported, nonnegative
    elif v == "D9": S.eq = [(t, c["result"])]                                                           # only the combination is stated
    else: raise ValueError(v)
    return S, t

def notes(c, v):
    (ra, ca), (rb, cb) = c["label_a"], c["label_b"]; A, B = f"{ra} in {ca}", f"{rb} in {cb}"
    if v == "D1": return [f"Note: the figure for {A} is displayed with limited precision; the true value is within 0.5 of the displayed value."]
    if v == "D3": return [f"Note: {B} is not reported; it cannot be negative."]
    if v == "D9":
        rel = "plus" if c["op"] == "add" else "minus"
        return [f"Note: {A} and {B} are not reported separately. {A} {rel} {B} was exactly {c['result']}."]
    return []

def edited_table(entry, c, v):
    t = [list(r) for r in entry["table"]]
    if v == "D3": t[c["loc_b"][0]][c["loc_b"][1]] = "n/a"
    if v == "D9":
        for k in ("loc_a", "loc_b"): t[c[k][0]][c[k][1]] = "n/a"
    return t

def render_document(entry, c, v):
    tab = "\n".join(" | ".join(str(x) for x in r) for r in edited_table(entry, c, v))
    return "\n".join(entry["pre_text"]) + "\n\nTable:\n" + tab + "\n\n" + "\n".join(entry["post_text"] + notes(c, v))

def prose(c, v):
    (ra, ca), (rb, cb) = c["label_a"], c["label_b"]; A, B = f"{ra} in {ca}", f"{rb} in {cb}"; a, b = c["a"], c["b"]; n = lambda x: str(x.numerator) if x.denominator == 1 else str(float(x))
    if v == "D0": return [f"{A} was {n(a)}.", f"{B} was {n(b)}."]
    if v == "D1": return [f"{A} is shown as {n(a)}; the true value is within 0.5 of the displayed value.", f"{B} was {n(b)}."]
    if v == "D3": return [f"{A} was {n(a)}.", f"{B} is not reported; it cannot be negative."]
    return notes(c, v) and [notes(c, v)[0].replace("Note: ", "")]

SCALE = re.compile(r"in (thousands|millions|billions)", re.I)

def scale_of(entry):
    """Stated scale from the question or the context (first match), else 'as displayed'."""
    for t in [entry["qa"]["question"]] + list(entry["pre_text"]) + list(entry["post_text"]) + [" ".join(map(str, r)) for r in entry["table"][:2]]:
        m = SCALE.search(t)
        if m: return m.group(1).lower()
    return "as displayed"

def variables(entry, c):
    """Explicit operand meanings shared by every representation: variable -> quantity, entity/filing, period, scale."""
    (ra, ca), (rb, cb) = c["label_a"], c["label_b"]; sc = scale_of(entry); ent = "/".join(entry["filename"].split("/")[:2])
    ctx = " ".join(list(entry["pre_text"]) + list(entry["post_text"]) + [" ".join(map(str, r)) for r in entry["table"][:2]]).lower()
    basis = "average balances (as stated in the source)" if "average balance" in ctx or "average" in str(c["label_a"]).lower() else "as stated in the source"
    return {"basis": basis, "x1": dict(quantity=ra, period=str(ca), filing=ent, scale=sc), "x2": dict(quantity=rb, period=str(cb), filing=ent, scale=sc),
            "target": ("x1 + x2" if c["op"] == "add" else "x1 - x2")}

def stimulus(item, rep):
    """Prompt body for one representation (formal | prose | document). All three carry the same question, variable meanings, scale and target definition."""
    V = item["variables"]; NL = chr(10)
    head = (f"Question: {item['question']}" + NL + f"Quantities (filing {V['x1']['filing']}, scale: {V['x1']['scale']}, basis: {V['basis']}):" + NL
            + f"  x1 = {V['x1']['quantity']} in {V['x1']['period']}" + NL + f"  x2 = {V['x2']['quantity']} in {V['x2']['period']}" + NL + f"The requested value is {V['target']}." + NL)
    if rep == "document": return head + NL + "Source document:" + NL + item["document"]
    if rep == "prose": return head + NL + "Known information:" + NL + " ".join(item["prose"])
    if rep == "formal":
        F_ = item["formal"]; lines = [f"  {F_['lo'][k]} <= {k} <= {F_['hi'].get(k, 'unbounded')}" for k in F_["names"] if k in F_["lo"]] + [f"  {' + '.join(f'{v} * {k}' if v != 1 else k for k, v in c.items()).replace('+ -', '- ').replace('1 * ', '')} = {r}" for c, r in F_["eq"]]
        return head + NL + "Constraints:" + NL + NL.join(lines)
    raise ValueError(rep)

SCREEN_EXCLUDE = {"JPM/2013/page_209.pdf-3": "same filing/netting ambiguity as annotated q2 (derivative receivables minus payables on a netted basis); excluded pending review",
                  "JPM/2013/page_209.pdf-2": "annotator disagreement (e3): A judged the question/target ambiguous because the source says balances already net identical securities sold short; B judged it correct. Excluded conservatively (annotation round 1)",
                  "IP/2009/page_37.pdf-3": "target fixed: prose enumerates the components summing to the change (round-5)",
                  "MRO/2011/page_73.pdf-4": "semantics: revenue minus pretax income is not cost of goods sold (round-5)",
                  "PNC/2009/page_46.pdf-2": "reconstructible: rating shares reconstruct both operands (round-5)",
                  "C/2008/page_102.pdf-2": "component bound: total capital includes retained tier 1 value (round-5)",
                  "JPM/2013/page_209.pdf-1": "semantics: compound question (ratio-style phrasing), not a plain two-operand difference",
                  "MRO/2011/page_73.pdf-2": "semantics: question asks for a level, program is a derived sum; operand meaning unclear",
                  "IP/2005/page_19.pdf-1": "target stated: text says operating profits were $117 million lower, fixing the requested change (round-4 review)",
                  "AMT/2005/page_85.pdf-1": "recoverable: removed debt derivable from other table lines (round-3 review)",
                  "APTV/2014/page_49.pdf-3": "semantics: highest/lowest return over a series, not a two-operand period difference"}      # source id -> "reason: detail" after author screening of the review sheet (NOT an independent audit); filled below by scripts/build_feasibility.py

def build_items(entries, n_sources, seed_key=lambda e: e["id"]):
    """Deterministic: first n_sources eligible entries in sorted-id order (grouped by source filename: at most one entry per filename). Returns (items, exclusions)."""
    items, excl, seen_files = [], {}, set()
    for e in sorted(entries, key=seed_key):
        c, why = candidate(e)
        if c is None: excl[why.split("(")[0]] = excl.get(why.split("(")[0], 0) + 1; continue
        grp = "/".join(e["filename"].split("/")[:2])                    # company-year (AAA/2005), not page
        if grp in seen_files: excl["same_company_year"] = excl.get("same_company_year", 0) + 1; continue
        if e["id"] in SCREEN_EXCLUDE: excl["author_screen_" + SCREEN_EXCLUDE[e["id"]].split(":")[0]] = excl.get("author_screen_" + SCREEN_EXCLUDE[e["id"]].split(":")[0], 0) + 1; continue
        seen_files.add(grp)
        for v in VARIANTS:
            if v == "D3" and not inherently_nonnegative(c["label_b"]): excl["d3_quantity_not_inherently_nonnegative"] = excl.get("d3_quantity_not_inherently_nonnegative", 0) + 1; continue
            S, t = formal(c, v); g = identify(S, t)
            if not g.certified: excl["gold_not_certified"] = excl.get("gold_not_certified", 0) + 1; continue
            items.append(dict(item_id=f"{e['id']}::{v}", source_id=e["id"], group=grp, variant=v, op=c["op"], unit="document units",
                              question=e["qa"]["question"], variables=variables(e, c), source_answer=str(c["result"]),
                              edits=dict(table_cells_blanked=[c[k] for k, on in (("loc_b", v in ("D3", "D9")), ("loc_a", v == "D9")) if on], appended_notes=notes(c, v)),
                              document=render_document(e, c, v), prose=prose(c, v), formal=dict(names=S.names, lo={k: str(x) for k, x in S.lo.items()}, hi={k: str(x) for k, x in S.hi.items()},
                              eq=[(cc, str(r)) for cc, r in S.eq], target=t), gold_cls=g.cls, gold_lo=None if g.lo is None else str(g.lo), gold_hi=None if g.hi is None else str(g.hi),
                              gold_lo_inf=g.lo_inf, gold_hi_inf=g.hi_inf, certified=True, audit_status="unaudited"))
        if len({i["source_id"] for i in items}) >= n_sources: break
    return items, excl
