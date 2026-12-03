"""Pre-launch hardware benchmark implementing the frozen rule in configs/pilot/protocol.yaml.

  python scripts/benchmark_hardware.py --info                      # record hardware.json only (previous behaviour)
  python scripts/benchmark_hardware.py --analytic                  # no GPU/torch: weights+KV floor per model and precision
  python scripts/benchmark_hardware.py --model Qwen --precision bf16   # real run, ONE model/precision per process
  python scripts/benchmark_hardware.py --propose                   # apply the rule to measured results -> hardware_freeze_proposal.json

Not a scored run: generations are discarded (only token counts and timings are kept), calls go to artifacts/manifests/benchmark_ledger.jsonl,
never to the pilot call ledger. Worst-case pass: 4096-token input + 1024 forced new tokens. Then the 5 longest pilot prompts, greedy, batch 1.
Needs the optional 'gpu' dependency group (torch, transformers, accelerate, bitsandbytes), NOT installed by default."""
import argparse, json, pathlib, platform, shutil, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.runner_guard import load_frozen
from precisiontrap.bench import longest_prompts, snapshot_dir, analytic_floor_gib, decide_precision, THRESHOLD_GIB, GIB
M = ROOT / "artifacts" / "manifests"; M.mkdir(parents=True, exist_ok=True)
MAX_BENCH_CALLS = 40      # 3 models x 2 precisions x (1 worst-case + 5 prompts) = 36, +4 spare

def smi():
    try: return subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"], capture_output=True, text=True, timeout=20).stdout.strip() or None
    except Exception as e: return f"unavailable: {e}"

def info():
    du = shutil.disk_usage(ROOT); d = {"platform": platform.platform(), "python": platform.python_version(), "gpu": smi(), "disk_free_gb": round(du.free / 1e9, 1)}
    (M / "hardware.json").write_text(json.dumps(d, indent=2), encoding="utf-8"); return d

def pick(proto, key):
    m = [x for x in proto["models"] if key.lower() in x["id"].lower() or key.lower() == x["family"].lower()]
    if len(m) != 1: sys.exit(f"--model {key!r} matches {len(m)} models")
    return m[0]

def run(model, precision, proto):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    import transformers
    snap = str(snapshot_dir(model["id"], model["revision"])); dec = proto["decoding"]; cap = dec["initial_max_new_tokens"]; lim = dec["max_input_tokens"]
    tok = AutoTokenizer.from_pretrained(snap); torch.manual_seed(dec["seed"])
    kw = dict(torch_dtype=torch.bfloat16, device_map={"": 0})
    if precision == "nf4": kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=False, bnb_4bit_compute_dtype=torch.bfloat16)
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats(); t0 = time.time()
    res = dict(model=model["id"], revision=model["revision"], precision=precision, torch=torch.__version__, transformers=transformers.__version__, gpu=torch.cuda.get_device_name(0),
               analytic_floor_gib=round(analytic_floor_gib(snap, precision), 2), runs=[], ok=False)
    free, total = torch.cuda.mem_get_info(); ctx_gib = (total - free) / GIB      # CUDA context before the model is loaded
    try:
        mdl = AutoModelForCausalLM.from_pretrained(snap, **kw).eval(); res["load_s"] = round(time.time() - t0, 1)
        chat = lambda text: tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True, **({"enable_thinking": False} if "SmolLM3" in model["id"] else {}))
        ledger = M / "benchmark_ledger.jsonl"
        def gen(ids, forced):
            if ledger.exists() and len(ledger.read_text().splitlines()) >= MAX_BENCH_CALLS: raise SystemExit(f"benchmark call cap {MAX_BENCH_CALLS} reached")
            with open(ledger, "a", encoding="utf-8") as f: f.write(json.dumps(dict(t=time.time(), model=model["id"], precision=precision, kind="benchmark")) + chr(10))   # reserved BEFORE generating
            torch.cuda.synchronize(); a = time.time()
            with torch.no_grad(): out = mdl.generate(ids, max_new_tokens=cap, min_new_tokens=cap if forced else 0, do_sample=False, pad_token_id=tok.pad_token_id or tok.eos_token_id)
            torch.cuda.synchronize(); n = out.shape[1] - ids.shape[1]; dt = time.time() - a
            ended = bool((out[0, ids.shape[1]:] == tok.eos_token_id).any()) if tok.eos_token_id is not None else None
            with open(ledger, "a", encoding="utf-8") as f: f.write(json.dumps(dict(t=time.time(), model=model["id"], precision=precision, kind="benchmark")) + "\n")
            return n, dt, ended
        base = tok(chat("Summarize the following filing. " + "Revenue rose 3 percent. " * 700), return_tensors="pt", truncation=True, max_length=lim).input_ids
        ids = base[:, :lim].to("cuda"); assert ids.shape[1] <= lim
        n, dt, _ = gen(ids, True); res["worst_case"] = dict(input_tokens=int(ids.shape[1]), new_tokens=n, seconds=round(dt, 1), peak_gib=round((torch.cuda.max_memory_reserved() + ctx_gib * GIB) / GIB, 2))
        for p in longest_prompts(ROOT / proto["selection"]["prompts_file"], 5):
            ids = tok(chat(p["prompt"]), return_tensors="pt").input_ids; assert ids.shape[1] <= lim, "prompt exceeds frozen input limit"
            torch.cuda.reset_peak_memory_stats(); n, dt, ended = gen(ids.to("cuda"), False)
            res["runs"].append(dict(item_id=p["item_id"], arm=p["arm"], input_tokens=int(ids.shape[1]), new_tokens=n, seconds=round(dt, 2), tok_per_s=round(n / dt, 1), truncated=(not ended) if ended is not None else None,
                                    peak_gib=round((torch.cuda.max_memory_reserved() + ctx_gib * GIB) / GIB, 2)))
        res["peak_gib"] = max(res["worst_case"]["peak_gib"], *(r["peak_gib"] for r in res["runs"])); res["ok"] = True
    except torch.cuda.OutOfMemoryError as e: res["error"] = "CUDA OOM: " + str(e)[:200]; res["peak_gib"] = None
    (M / f"bench_{model['family']}_{precision}.json").write_text(json.dumps(res, indent=1), encoding="utf-8"); print(json.dumps({k: v for k, v in res.items() if k != "runs"}, indent=1))

def propose(proto):
    out = []
    for m in proto["models"]:
        f = lambda p: json.loads((M / f"bench_{m['family']}_{p}.json").read_text()) if (M / f"bench_{m['family']}_{p}.json").exists() else None
        prec, why = decide_precision(f("bf16")); chosen = f(prec)
        trunc = None if not chosen else [r["truncated"] for r in chosen["runs"]]
        out.append(dict(model=m["id"], revision=m["revision"], precision=prec, reason=why, measured=chosen is not None and chosen.get("ok", False), peak_gib=None if not chosen else chosen.get("peak_gib"),
                        tok_per_s_median=None if not chosen or not chosen["runs"] else sorted(r["tok_per_s"] for r in chosen["runs"])[len(chosen["runs"]) // 2],
                        truncated_in_benchmark=trunc, libs=None if not chosen else dict(torch=chosen["torch"], transformers=chosen["transformers"])))
    p = M / "hardware_freeze_proposal.json"; p.write_text(json.dumps(dict(rule=proto["frozen_after_hardware_benchmark"], threshold_gib=THRESHOLD_GIB, models=out), indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1)); print("\nNOT applied. Record it as a dated amendment, then set hardware_freeze_done in the signoff file.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--info", action="store_true"); ap.add_argument("--analytic", action="store_true"); ap.add_argument("--propose", action="store_true")
    ap.add_argument("--model"); ap.add_argument("--precision", choices=["bf16", "nf4"]); a = ap.parse_args()
    if a.info or not (a.analytic or a.propose or a.model): print(info()); sys.exit()
    proto, _ = load_frozen(ROOT)                                            # refuses if the freeze was altered
    if a.analytic:
        for m in proto["models"]:
            s = snapshot_dir(m["id"], m["revision"])
            print(f"{m['family']:7s} bf16 floor {analytic_floor_gib(s, 'bf16'):.2f} GiB | nf4 floor {analytic_floor_gib(s, 'nf4'):.2f} GiB | limit {THRESHOLD_GIB} GiB",
                  "-> bf16 cannot satisfy the rule" if analytic_floor_gib(s, "bf16") > THRESHOLD_GIB else "-> bf16 not ruled out; measure")
    elif a.propose: propose(proto)
    else:
        if not a.precision: sys.exit("--precision required with --model")
        run(pick(proto, a.model), a.precision, proto)
