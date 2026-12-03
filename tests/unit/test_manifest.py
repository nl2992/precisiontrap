from fractions import Fraction as F
from precisiontrap.data.manifest import build, build_system, naive_width, assign_splits, write, VARIANTS
from precisiontrap.gold import identify

def test_expected_classes_and_values():
    exp = {"V0": "POINT", "V1": "BOUNDED", "V1c": "POINT", "V2": "BOUNDED", "V3": "UNBOUNDED", "V8": "INFEASIBLE", "V9": "POINT", "V10": "BOUNDED"}
    for v, cls in exp.items():
        s, t = build_system(v, 100, 30); r = identify(s, t); assert r.cls == cls and r.certified, v
    assert identify(*build_system("V1", 100, 30, r=2)).lo == 68 and identify(*build_system("V1", 100, 30, r=2)).hi == 72   # a,b +-1
    assert identify(*build_system("V9", 100, 30)).lo == 70 and (identify(*build_system("V10", 100, 30)).lo, identify(*build_system("V10", 100, 30)).hi) == (68, 72)

def test_dependency_loss_measured():
    s, t = build_system("V10", 100, 30); g = identify(s, t); assert naive_width(s, t) == 8 and g.hi - g.lo == 4 and t == {"a": 1, "b": -1}
    assert naive_width(*build_system("V3", 100, 30)) is None

def test_build_ledger_and_lineage(tmp_path):
    items, ledger = build(40, [(100 + i, 10 + i % 7) for i in range(40)])
    assert not ledger and len(items) == 40 * len(VARIANTS) and all(i.certified for i in items)
    by = {}
    for i in items: by.setdefault(i.base_id, set()).add(i.split)
    assert all(len(v) == 1 for v in by.values())            # all variants of a base share a split
    out = write(items, [dict(item_id="x", reason="TIMEOUT")], tmp_path)
    assert (out / "exclusion_ledger.jsonl").read_text().count("\n") == 1 and (out / "manifest.jsonl").exists()
    sp = assign_splits([f"b{i}" for i in range(300)]); import collections
    assert collections.Counter(sp.values()) == {"discovery": 60, "development": 60, "test": 180} and sp == assign_splits([f"b{i}" for i in range(300)])
