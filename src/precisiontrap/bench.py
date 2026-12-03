"""Pure helpers for the pre-launch hardware benchmark (no torch import): prompt selection, analytic VRAM floor, precision rule.
The benchmark is NOT a scored run: its generations are never stored or inspected, only lengths and timings, and it uses a
separate ledger. It exists to apply the frozen rule: bf16 if peak VRAM incl. KV cache at max_input+1024 tokens <= 7.0 GiB, else nf4."""
from __future__ import annotations
import glob, json, pathlib
GIB = 2 ** 30
THRESHOLD_GIB = 7.0

def longest_prompts(prompts_path, k=5):
    rows = [json.loads(l) for l in pathlib.Path(prompts_path).read_text(encoding="utf-8").splitlines()]
    rows.sort(key=lambda r: (-len(r["prompt"]), r["item_id"], r["arm"])); return rows[:k]

def snapshot_dir(model_id, revision):
    d = pathlib.Path.home() / ".cache" / "huggingface" / "hub" / ("models--" + model_id.replace("/", "--")) / "snapshots" / revision
    if not d.exists(): raise FileNotFoundError(f"{d} (pinned revision not on disk)")
    return d

def analytic_floor_gib(snap, precision, tokens=4096 + 1024, ctx_overhead_gib=0.4):
    """Lower-bound estimate: weights + KV cache + CUDA context. Ignores activations/allocator slack/logits, so it can only
    prove that a precision does NOT fit, never that it does."""
    snap = pathlib.Path(snap); c = json.loads((snap / "config.json").read_text(encoding="utf-8"))
    ix = sorted(glob.glob(str(snap / "*.index.json")))
    w = json.loads(pathlib.Path(ix[0]).read_text())["metadata"]["total_size"] if ix else sum(pathlib.Path(p).stat().st_size for p in glob.glob(str(snap / "*.safetensors")))
    emb = c["vocab_size"] * c["hidden_size"] * 2                         # embeddings stay 16-bit under bnb 4-bit
    weights = w if precision == "bf16" else emb + (w - emb) * 0.28        # nf4 ~4.5 bits incl. quant constants
    hd = c.get("head_dim") or c["hidden_size"] // c["num_attention_heads"]
    kv = 2 * c["num_hidden_layers"] * c["num_key_value_heads"] * hd * 2 * tokens
    return (weights + kv) / GIB + ctx_overhead_gib

def decide_precision(bf16):
    """bf16: dict(ok=bool (completed incl. worst-case pass, no OOM), peak_gib=float|None). Returns ('bf16'|'nf4', reason)."""
    if bf16 is None: return "nf4", "bf16 not measured"
    if not bf16.get("ok"): return "nf4", "bf16 failed (OOM or error) at the worst-case pass"
    if bf16["peak_gib"] > THRESHOLD_GIB: return "nf4", f"bf16 peak {bf16['peak_gib']:.2f} GiB > {THRESHOLD_GIB} GiB"
    return "bf16", f"bf16 peak {bf16['peak_gib']:.2f} GiB <= {THRESHOLD_GIB} GiB"
