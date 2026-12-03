from fractions import Fraction as F
from precisiontrap.data.controls import build

def test_controls_gold_and_neutral_text():
    items = {i["control"]: i for i in build([(100, 30)])}
    d, c, u = items["derivation_identified"], items["v10_coupled"], items["v10_uncoupled"]
    assert d["gold_cls"] == "POINT" and F(d["gold_lo"]) == 115 and "a + b = 130" in d["text"]       # a, b individually unresolved
    assert F(u["gold_hi"]) - F(u["gold_lo"]) == 8 and F(c["gold_hi"]) - F(c["gold_lo"]) == 4        # same boxes; the joint cap halves the width
    for i in items.values(): assert not any(w in i["text"].lower() for w in ("control", "coupled", "derivation", "identified"))
    strip = lambda x: [l for l in x["text"].splitlines() if "<= 128" not in l and "a + b <=" not in l]
    assert strip(c) == strip(u)                                                                      # differ only in the joint-cap line
