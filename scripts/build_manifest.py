"""Build the formal-layer manifest + exclusion ledger with the exact certified engine. No model inference."""
import pathlib, sys, collections, random
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.data.manifest import build, write
n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
rs = random.Random(0); vals = [(rs.randint(50, 500), rs.randint(5, 50)) for _ in range(n)]
items, ledger = build(n, vals); out = write(items, ledger, ROOT / "artifacts" / "manifest")
print(f"items={len(items)} excluded={len(ledger)} -> {out}")
c = collections.Counter((i.variant, i.gold_cls) for i in items); [print(k, v) for k, v in sorted(c.items())]
print("splits:", collections.Counter(i.split for i in items))
