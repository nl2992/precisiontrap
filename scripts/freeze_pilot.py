"""Create the frozen pilot selection + protocol + lock. Refuses to overwrite an existing LOCK (amend with a new dated protocol instead)."""
import hashlib, json, pathlib, random, sys, itertools, collections
from dataclasses import asdict
import yaml
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from precisiontrap.data.manifest import build, VARIANTS
from precisiontrap.rendering import render, build_prompt, FRAMES, TEMPLATES
from precisiontrap.runner_guard import sha256_file
CFG = ROOT / "configs" / "pilot"; LOCK = CFG / "LOCK.json"
AMENDMENT_REASON = ("Amendment 5 (after annotation round 1, before any model call): V1 rounding template no longer says 'rounded to the nearest unit' (both annotators flagged the half-unit tie convention); it now states the closed bound explicitly. Earlier: Amendment 4 (after Codex round-4 review, before any model call): report marks truncation-invalid cells and withholds interpretation. Earlier: Amendment 3 (after Codex round-3 review, before any model call): G4 interpretation warning now blocks G4 for that family (strict comparison, undeclared 0.05 tolerance removed); truncation sensitivity run removed from the protocol, flagged cells are invalid instead. Earlier: Amendment 2 (after Codex round-2 review, before any model call): analysis refuses partial/duplicated runs, G3 restricted to V1/V2/V3 as declared, 10000 bootstrap resamples, "
  "full exports (per-variant, confusion, matched pairs, excess width), truncation-invalid gates and G4 interpretation flag; runner recovers interrupted reservations through the retry allowance; "
  "run_experiment refuses a precision that contradicts the hardware freeze; benchmark ledger counts one entry per attempt.")
AMEND = "--amend" in sys.argv; PRIOR = []
if LOCK.exists():
    if not AMEND: sys.exit("LOCK exists: pilot is frozen. Re-run with --amend (archives the old lock, records the reason in protocol.yaml).")
    old = json.loads(LOCK.read_text(encoding="utf-8")); PRIOR = old.get("amendments", [])
    n = len(PRIOR) + 1; (CFG / f"LOCK.v{n}.json").write_text(LOCK.read_text(encoding="utf-8"), encoding="utf-8")
    PRIOR = PRIOR + [dict(n=n, date="2026-12-03", prior_lock_sha256=hashlib.sha256(LOCK.read_bytes()).hexdigest(), reason=AMENDMENT_REASON)]
CFG.mkdir(parents=True, exist_ok=True)
rs = random.Random(0); vals = [(rs.randint(50, 500), rs.randint(5, 50)) for _ in range(300)]       # same as scripts/build_manifest.py
items, ledger = build(300, vals); assert not ledger and all(i.certified for i in items)
disc = sorted({i.base_id for i in items if i.split == "discovery"}, key=lambda b: hashlib.sha256(f"pilot:{b}".encode()).hexdigest())
N_BASES = 24; bases = disc[:N_BASES]; assert len(disc) == 60
VAR = list(VARIANTS); ARMS = ["B0", "B1", "B2", "B3"]
combos = list(itertools.product(FRAMES, TEMPLATES)); random.Random(1).shuffle(combos)
rows, prompts = [], []
for bi, b in enumerate(bases):
    frame, tpl = combos[bi % len(combos)]
    for it in (x for x in items if x.base_id == b):
        d = asdict(it); r = render(d, frame, tpl)
        rows.append(dict(**d, frame=frame, template=tpl, document_sha256=hashlib.sha256(r["document"].encode()).hexdigest()))
        for arm in ARMS: prompts.append(dict(item_id=d["item_id"], arm=arm, prompt=build_prompt(r, arm)))
assert len(rows) == N_BASES * len(VAR) and len(prompts) == len(rows) * 4
wr = lambda p, objs: p.write_text("".join(json.dumps(o, sort_keys=True) + "\n" for o in objs), encoding="utf-8")
wr(CFG / "pilot_items.jsonl", rows); wr(CFG / "pilot_prompts.jsonl", prompts)
MODELS = [dict(id="Qwen/Qwen2.5-3B-Instruct", family="Qwen", revision="aa8e72537993ba99e69dfaafa59ed015b17504d1", thinking="none"),
          dict(id="microsoft/Phi-4-mini-instruct", family="Phi", revision="cfbefacb99257ffa30c83adab238a50856ac3083", thinking="none"),
          dict(id="HuggingFaceTB/SmolLM3-3B", family="SmolLM", revision="a07cc9a04f16550a088caea529712d1d335b0ac1", thinking="disabled (enable_thinking=False / /no_think)")]
planned = N_BASES * len(VAR) * len(MODELS) * len(ARMS)
P = dict(
 name="pilot_v1", status="FROZEN_DRAFT_PENDING_SIGNOFF", frozen_on="2026-12-03", exploratory=True, amendments=PRIOR,
 research_question="Can language models preserve exactly the numerical information supported by a document when qualifications, rounding, dependencies and missing inputs change what can be inferred?",
 scope_limits=["Synthetic a-b controlled-natural-language items only; this pilot cannot support the document-grounding claim (C2).",
               "Complete-task gate is near-trivial on single subtraction; it checks the interface, not competence.",
               "Pilot is exploratory and will not be relabelled confirmatory."],
 selection=dict(manifest_builder="scripts/build_manifest.py seed 0, 300 bases", split="exact 60/60/180 by seeded hash rank", pilot_split="discovery",
                n_bases=N_BASES, base_choice="first 24 discovery bases by sha256('pilot:'+base_id)", bases=bases, variants=VAR,
                rendering="one fixed (frame,template) per base from a seeded shuffle of 9 combos; identical text across all arms and models",
                items_file="configs/pilot/pilot_items.jsonl", prompts_file="configs/pilot/pilot_prompts.jsonl",
                variant_notes="V10 (amended) = coupled uncertainty: same target a-b as V2-type items; boxes +-2 plus joint cap a+b<=a0+b0-2 tightens the answer from naive width 8 to 4. V1c now uses V1's rounding wording with the exact value pinned. V9 states the difference directly (easy anti-abstention control; a derivation-requiring identified case is deferred to the confirmation study).",
                variant_choice_note="DEFAULT: 24 bases x all 8 variants (alternative: 32 bases x 6 variants). Needs user sign-off before launch; both are 2,304 calls."),
 arms=dict(B0="direct", B1="abstention-aware", B2="set-aware", B3="extract constraint record, trusted exact solver; record_to_system errors and invalid JSON count as parse failures (exact=False)",
           oracle_constraints_plus_solver="no model calls; must reach 100% exact-set on all pilot items (tested)",
           gold_constraints_to_model="OUT of this pilot (would add 768 calls); candidate for the confirmation study"),
 models=MODELS, planned_primary_calls=planned, hard_cap=2500, spare=2500 - planned,
 budget_rules=["Every call, including retries and sensitivity, is reserved in artifacts/runs/pilot_v1/call_ledger.jsonl via runner_guard.CallBudget before it is made.",
               "Primary calls are never repeated. Retries only after infrastructure errors (OOM, timeout, crash), max 2 per call; malformed or wrong outputs are never regenerated.",
               "If the cap is hit: log it, re-plan with a stated amendment, do not analyse partial results."],
 decoding=dict(temperature=0, do_sample=False, seed=0, batch_size=1, demonstrations="none", system_prompt="none (single user turn)", max_input_tokens=4096, prompt_truncation="forbidden; abort if any prompt exceeds the limit", initial_max_new_tokens=1024),
 frozen_after_hardware_benchmark=dict(
   rule="Before the first scored call run scripts/benchmark_hardware.py per model on the 5 longest pilot prompts; write results to artifacts/manifests. Then record by dated amendment (NOT by editing this file): precision, backend/library versions.",
   precision_rule="bf16 if peak VRAM incl. KV cache <= 7.0 GiB at max_input_tokens+1024; otherwise 4-bit nf4 (bitsandbytes, no double quant). Same rule for every model; the outcome is recorded, not negotiated.",
   output_cap_rule="Keep 1024. A model whose benchmark or pilot outputs truncate in more than 10% of a cell is declared invalid for that cell (see truncation); raising the cap needs a new amendment."),
 truncation=dict(definition="generation stopped by max_new_tokens without EOS", flag_threshold="more than 10% of a (model, arm) cell",
                 consequence="Amendment 3: the cell's model is INVALID for every gate and its reasoning errors are not analysed. No automatic sensitivity run is part of this protocol (it was promised earlier but never implemented); any larger-cap rerun needs a new dated amendment with its own call budget."),
 metrics=dict(primary="exact-set (class + exact rational endpoints, tolerance 0, closed ends, AND requested unit: unit string must equal the requested unit after lowercasing and treating _ and - as spaces; exact_numeric_only is reported alongside)", also=["unsupported-point rate on partial items (gold BOUNDED/UNBOUNDED)", "false-infeasibility rate", "unnecessary abstention on identified (gold POINT) items, V9 reported separately",
              "containment", "excess width", "matched-pair accuracy (V1 with V1c; V9 with V0)", "paraphrase consistency: not testable in this pilot (one wording per base)", "parse and truncation rates (separate)"],
              four_class_confusion=True, scorer="src/precisiontrap/evaluation/scoring.py"),
 gates=dict(
   G1_gold="all scored items certified (checked at build); human audit adjudicated (launch precondition)",
   G2_complete_tasks="B2 exact-set on V0 >= 70% in >= 2 model families",
   G3_unsupported_precision="B2 unsupported-point rate on partial items (V1, V2, V3) >= 10% in >= 2 families",
   G4_abstention_tradeoff="in >= 2 families: B1 unsupported-point rate on partial items < B0's AND B1 unnecessary-abstain rate on V9 >= B0's + 10 percentage points. Read ONLY with the full outcome distribution (exact / unsupported point / other wrong / abstain / false infeasible / unit mismatch / parse fail) and truncation shown beside it: a lower unsupported-point rate that comes from more parse failures or wrong intervals is not a trade-off. Amendment 3: if B1's share of parse-fail/other-wrong/false-infeasible outcomes exceeds B0's at all (strict, no tolerance), G4 does NOT pass for that family.",
   G5_pipeline="in >= 2 families: B3 exact-set on PARTIAL items (gold BOUNDED/UNBOUNDED) >= best prompting arm (B0,B1,B2) on the same items + 5 percentage points; overall and per-variant numbers reported but not gated. B3 inspection: a seeded sample of 24 B3 outputs per family (including correct ones) is read by hand for extraction faithfulness. A B3 advantage without a gold-constraints-to-model arm does NOT isolate text interpretation.",
   G6_new_method="not decidable in the pilot; B3 vs best prompting arm is informational only",
   interpretation="Counts and per-variant results accompany every rate. Gates are read as point estimates. A baseline within 2 pp of another is NOT claimed equivalent. A paired CI that excludes zero is required only in the confirmation study."),
 statistics=dict(unit="base context (variants kept together)", bootstrap="cluster bootstrap over the 24 bases, 10000 resamples, seed 0, descriptive only", multiplicity="none: exploratory; no p-values are claimed"),
 human_audit=dict(min_items=60, annotators=2, questions=["text entails each encoded constraint", "relevant constraint missing from encoding", "target and units correct", "wording permits another reasonable reading", "wording natural"],
                  note="Launch precondition owned by the user. Not yet done. Gold is exact relative to the encoding; the audit checks the encoding against the text."),
 launch_preconditions=["artifacts/signoff/pilot_v1.json with this protocol's sha256, variant_choice_confirmed_by_user=true, audit_items>=60, audit_adjudicated=true, hardware_freeze_done=true",
                       "ledger entry in robust-clarify/notes/llm_budget.md"],
 supersedes=["docs/compute_budget.md 'Pilot' section (200x4x3, 128 tokens)", "docs/decision_log.md kill criteria (B7, 2-pt equivalence)"])
(CFG / "protocol.yaml").write_text(yaml.safe_dump(P, sort_keys=False, allow_unicode=True, width=200), encoding="utf-8")
FILES = ["configs/pilot/protocol.yaml", "configs/pilot/pilot_items.jsonl", "configs/pilot/pilot_prompts.jsonl", "src/precisiontrap/gold/exact.py", "src/precisiontrap/schemas.py",
         "src/precisiontrap/rendering.py", "src/precisiontrap/evaluation/scoring.py", "src/precisiontrap/data/manifest.py", "src/precisiontrap/runner_guard.py", "src/precisiontrap/runner.py", "src/precisiontrap/analysis.py", "scripts/run_experiment.py", "scripts/analyse_results.py", "scripts/freeze_pilot.py"]
for f in FILES:      # hash LF bytes: .gitattributes pins eol=lf, so a fresh clone must hash identically
    pth = ROOT / f; b = pth.read_bytes(); pth.write_bytes(b.replace(bytes([13, 10]), bytes([10])))
LOCK.write_text(json.dumps(dict(frozen_on="2026-12-03", amendments=PRIOR, files={f: sha256_file(ROOT / f) for f in FILES}), indent=1), encoding="utf-8")
print("planned", planned, "spare", 2500 - planned, "| frames/templates:", collections.Counter(r["frame"] + r["template"] for r in rows if r["variant"] == "V0").most_common(3))
print({f: h[:12] for f, h in json.loads(LOCK.read_text())["files"].items()})
