"""CPU gold-validation smoke on the EXACT certified engine (no LLM inference). Prints class by variant and certification."""
import pathlib, sys, random, collections
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.data.manifest import build
rs = random.Random(0); vals = [(rs.randint(50, 500), rs.randint(5, 50)) for _ in range(200)]
items, ledger = build(200, vals)
c = collections.defaultdict(collections.Counter)
for i in items: c[i.variant][i.gold_cls] += 1
for v, k in sorted(c.items()): print(v, dict(k))
print("excluded:", len(ledger), "| all certified:", all(i.certified for i in items))
