"""Serial pilot runner. Requires preflight (frozen files intact + signoff) and the 'gpu' requirements. One model per process.
  python scripts/run_experiment.py --model Qwen
Reserves every attempt in artifacts/runs/pilot_v1/call_ledger.jsonl before generating; outputs append to outputs_<family>.jsonl and are never regenerated."""
import argparse, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.runner_guard import preflight, CallBudget
from precisiontrap.runner import run, InfrastructureError
from precisiontrap.bench import snapshot_dir
ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--precision", choices=["bf16", "nf4"], required=True); a = ap.parse_args()
proto = preflight(ROOT)
m = [x for x in proto["models"] if a.model.lower() in (x["family"].lower(), x["id"].lower())]; assert len(m) == 1; m = m[0]
prop = ROOT / "artifacts/manifests/hardware_freeze_proposal.json"
if not prop.exists(): sys.exit("no hardware freeze proposal: run scripts/benchmark_hardware.py --propose and record the amendment first")
pm = [x for x in json.loads(prop.read_text())["models"] if x["model"] == m["id"]][0]
if not pm["measured"] or pm["precision"] != a.precision: sys.exit(f"--precision {a.precision} contradicts the hardware freeze ({pm['precision']}, measured={pm['measured']})")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
snap = str(snapshot_dir(m["id"], m["revision"])); tok = AutoTokenizer.from_pretrained(snap); d = proto["decoding"]; torch.manual_seed(d["seed"])
kw = dict(torch_dtype=torch.bfloat16, device_map={"": 0})
if a.precision == "nf4": kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=False, bnb_4bit_compute_dtype=torch.bfloat16)
mdl = AutoModelForCausalLM.from_pretrained(snap, **kw).eval()
def generate(prompt):
    chat = tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True, **({"enable_thinking": False} if "SmolLM3" in m["id"] else {}))
    ids = tok(chat, return_tensors="pt").input_ids
    if ids.shape[1] > d["max_input_tokens"]: raise ValueError("prompt exceeds the frozen input limit (truncation forbidden)")
    try:
        with torch.no_grad(): out = mdl.generate(ids.to("cuda"), max_new_tokens=d["initial_max_new_tokens"], do_sample=False, pad_token_id=tok.pad_token_id or tok.eos_token_id)
    except torch.cuda.OutOfMemoryError as e: torch.cuda.empty_cache(); raise InfrastructureError(f"OOM {e}")
    new = out[0, ids.shape[1]:]; ended = bool((new == tok.eos_token_id).any())
    return dict(text=tok.decode(new, skip_special_tokens=True), new_tokens=int(new.shape[0]), truncated=not ended, input_tokens=int(ids.shape[1]))
prompts = [json.loads(l) for l in (ROOT / proto["selection"]["prompts_file"]).read_text(encoding="utf-8").splitlines()]
budget = CallBudget(ROOT / "artifacts/runs/pilot_v1/call_ledger.jsonl", proto["hard_cap"], proto["planned_primary_calls"])
n = run(prompts, m["id"], generate, ROOT / f"artifacts/runs/pilot_v1/outputs_{m['family']}.jsonl", budget, a.precision)
print("new outputs:", n, "| ledger used:", budget.used(), "/", proto["hard_cap"])
