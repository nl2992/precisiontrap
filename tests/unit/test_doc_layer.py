from precisiontrap.data.doc_layer import candidate, build_items, numeric_tokens, norm_num, formal
from precisiontrap.gold import identify
from fractions import Fraction as F

def entry(i="X/2010/page_1.pdf-1", prog="subtract(5829, 5735)", pre=None, post=None, ans="94"):
    return dict(id=i, filename=i.split("-")[0], pre_text=pre or ["The company reported results."], post_text=post or ["Management discussed liquidity."],
                table=[["", "2010", "2009"], ["revenue", "$ 5829", "$ 6100"], ["costs", "$ 5735", "$ 6000"]], qa=dict(question="what was the margin in 2010?", program=prog, exe_ans=ans))

def test_numbers():
    assert [v for _, v in numeric_tokens("$ 5,829 and (12.5) and 40%")] == [F(5829), F(-125, 10), F(40)] and norm_num("n/a") is None

def test_candidate_and_audit():
    c, why = candidate(entry()); assert why is None and c["result"] == 94 and c["label_a"] == ("revenue", "2010")
    c, why = candidate(entry(pre=["Revenue was 5829 in 2010."])); assert c is None and why.startswith("redundancy_audit_failed")        # value repeated in text
    assert candidate(entry(prog="divide(5829, 5735)"))[1] == "program_not_single_add_subtract" and candidate(entry(prog="subtract(5829, const_100)"))[1] == "constant_or_reference_operand"
    assert candidate(entry(ans="999"))[1] == "answer_mismatch"

def test_variants_gold_and_edits():
    items, excl = build_items([entry()], 1); by = {i["variant"]: i for i in items}
    assert {k: v["gold_cls"] for k, v in by.items()} == {"D0": "POINT", "D1": "BOUNDED", "D3": "UNBOUNDED", "D9": "POINT"}
    assert (by["D1"]["gold_lo"], by["D1"]["gold_hi"]) == ("187/2", "189/2") and by["D0"]["gold_lo"] == "94" and by["D3"]["gold_hi"] == "5829" and by["D3"]["gold_lo_inf"]
    assert "5735" not in by["D3"]["document"] and "5735" not in by["D9"]["document"] and "5829" not in by["D9"]["document"] and "n/a" in by["D9"]["document"]       # edited values do not survive
    assert "within 0.5" in by["D1"]["document"] and "5829" in by["D1"]["document"] and "exactly 94" in by["D9"]["document"]
    assert all(i["certified"] for i in items) and len({i["group"] for i in items}) == 1

def test_one_entry_per_source_document():
    items, excl = build_items([entry("A/p1-1"), entry("A/p1-2"), entry("B/p2-1")], 5); assert {i["group"] for i in items} == {"A/p1", "B/p2"} and excl["same_source_document"] == 1


def test_d3_requires_inherently_nonnegative_operand():
    e = entry(); e["table"][2][0] = "net income"; items, excl = build_items([e], 1)
    assert {i["variant"] for i in items} == {"D0", "D1", "D9"} and excl["d3_quantity_not_inherently_nonnegative"] == 1
