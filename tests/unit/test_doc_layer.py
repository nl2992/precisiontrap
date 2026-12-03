from precisiontrap.data.doc_layer import candidate, build_items, numeric_tokens, norm_num, formal
from precisiontrap.gold import identify
from fractions import Fraction as F

def entry(i="X/2010/page_1.pdf-1", prog="subtract(5829, 5735)", pre=None, post=None, ans="94"):
    return dict(id=i, filename=i.rsplit("-", 1)[0], pre_text=pre or ["The company reported results."], post_text=post or ["Management discussed liquidity."],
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
    items, excl = build_items([entry("A/p1/x-1"), entry("A/p1/y-2"), entry("B/p2/z-1")], 5); assert {i["group"] for i in items} == {"A/p1", "B/p2"} and excl.get("same_company_year", 0) == 1


def test_d3_requires_inherently_nonnegative_operand():
    e = entry(); e["table"][2][0] = "net income"; items, excl = build_items([e], 1)
    assert {i["variant"] for i in items} == {"D0", "D1", "D9"} and excl["d3_quantity_not_inherently_nonnegative"] == 1


def test_arithmetic_reconstruction_audit():
    from precisiontrap.data.doc_layer import reconstructible
    tab = [["", "2010"], ["a", "17,187"], ["b", "9,223"], ["total", "26,410"], ["other", "500"]]
    assert reconstructible(tab, (3, 1)) and reconstructible(tab, (1, 1)) and reconstructible(tab, (2, 1))           # total from parts; part from total minus the other part
    assert not reconstructible([["", "2010"], ["a", "17187"], ["b", "9111"], ["c", "50"]], (1, 1))
    e = entry(); e["table"] = [["", "2010"], ["revenue", "5829"], ["costs", "5735"], ["gap", "94"]]
    c, why = candidate(e); assert c is None and why.startswith("arithmetic_reconstruction")                            # 94 = 5829 - 5735 is itself in the table

def test_header_and_company_year_grouping():
    e = entry(); e["table"][0] = ["", "third quarter high"]; assert candidate(e)[1].startswith("header_or_row_label_not_clean")
    items, excl = build_items([entry("A/2005/page_1.pdf-1"), entry("A/2005/page_9.pdf-1")], 5); assert {i["group"] for i in items} == {"A/2005"} and excl["same_company_year"] == 1


def test_author_screen_exclusions_registered():
    from precisiontrap.data.doc_layer import SCREEN_EXCLUDE
    assert "AMT/2005/page_85.pdf-1" in SCREEN_EXCLUDE


def test_duplicated_negative_rendering_and_regressions():
    from precisiontrap.data.doc_layer import norm_num, reconstructible, SCREEN_EXCLUDE
    from fractions import Fraction as F
    assert norm_num("-1035 ( 1035 )") == F(-1035) and norm_num("(12)") == F(-12)
    tab = [["", "2015"], ["gross debt", "16296"], ["deduction", "-1035 ( 1035 )"], ["net debt", "15261"]]
    assert reconstructible(tab, (3, 1)) and reconstructible(tab, (1, 1))
    assert "IP/2005/page_19.pdf-1" in SCREEN_EXCLUDE


def test_target_stated_in_text_is_rejected():
    e = entry(); e["post_text"] = list(e.get("post_text", [])) + ["operating profits were 94 million lower in 2010"]; e["table"] = [["", "2010"], ["revenue", "5829"], ["cost", "5735"]]
    e["answer"] = "94"
    c, why = candidate(e); assert c is None


def test_duplicated_percent_rendering():
    from precisiontrap.data.doc_layer import norm_num
    from fractions import Fraction as F
    assert norm_num("14% ( 14 % )") == F(14) and norm_num("100% ( 100 % )") == F(100)


def test_three_representations_carry_same_definitions():
    from precisiontrap.data.doc_layer import stimulus
    items, _ = build_items([entry("A/2005/p.pdf-1")], 1)
    for it in items:
        outs = [stimulus(it, r) for r in ("formal", "prose", "document")]
        for o in outs: assert it["question"] in o and it["variables"]["x1"]["quantity"] in o and "The requested value is" in o
        assert "unbounded" not in outs[0] or it["variant"] == "D3"
