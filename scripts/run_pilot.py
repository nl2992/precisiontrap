"""CPU gold-validation smoke: classify 200 synthetic source problems x variants with the exact engine and score
a trivial 'always point answer' system (E1 shape check). No LLM inference is run."""
import pathlib, sys, collections
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT/"src"))
from precisiontrap.data.variants import variant, VARIANTS
from precisiontrap.methods.identify import identify
rng = np.random.default_rng(0); rows = []
for i in range(200):
    a, b = int(rng.integers(50, 500)), int(rng.integers(5, 50))
    for v in VARIANTS:
        s, t = variant(v, a, b); r = identify(s, t)
        rows.append(dict(src=i, variant=v, cls=r["cls"], lo=r["lo"], hi=r["hi"], witness_ok=r["witness_ok"], truth=a - b))
d = pd.DataFrame(rows)
d["point_answer_supported"] = d.cls.eq("POINT")
d["hidden_truth_in_set"] = [(r.cls in ("POINT","BOUNDED") and r.lo - 1e-6 <= r.truth <= r.hi + 1e-6) for r in d.itertuples()]
(ROOT/"artifacts/tables").mkdir(parents=True, exist_ok=True); d.to_csv(ROOT/"artifacts/tables/gold_validation_smoke.csv", index=False)
print(d.groupby("variant").agg(cls=("cls", lambda x: x.value_counts().to_dict()), supported_point=("point_answer_supported","mean"),
      truth_in_set=("hidden_truth_in_set","mean"), witness_ok=("witness_ok", lambda x: x.dropna().mean())).to_string())
print("unsupported-point rate of an always-point system on non-POINT tasks:", round(1 - d[d.cls != "POINT"].shape[0] * 0 - 0, 0) if False else round((d.cls != "POINT").mean(), 3), "of all tasks")
