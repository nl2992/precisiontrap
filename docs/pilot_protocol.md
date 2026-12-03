# Pilot protocol v1 (frozen draft, 2026-12-03; amendment 1 applied before any model call)

Machine-readable twin: `configs/pilot/protocol.yaml`; hashes in `configs/pilot/LOCK.json`; enforcement in `src/precisiontrap/runner_guard.py`. Status: **FROZEN DRAFT, PENDING SIGN-OFF. Not launch-ready.** The pilot is exploratory and will not be relabelled confirmatory.

## Question
Can language models preserve exactly the numerical information a document supports when qualifications, rounding, dependencies and missing inputs change what can be inferred?

## What this pilot can and cannot show
- Items are **synthetic a-b controlled-natural-language** systems. They can inform the unsupported-precision and abstention gates; they **cannot support the document-grounding claim (C2)** in `docs/novelty_delta.md`.
- The complete-task gate is near-trivial on a single subtraction; it checks the interface, not competence.
- Gold is exact relative to the encoding. The human audit of encoding against text has **not** been done.

## Design
- 24 discovery bases (first 24 by `sha256("pilot:"+base_id)`), all 8 variants (V0, V1, V1c, V2, V3, V8, V9, V10) = 192 items. Alternative 32 bases x 6 variants has the same call count; **user must confirm the choice**.
- One fixed (frame, template) per base, identical text for every arm and model.
- Arms: B0 direct, B1 abstention-aware, B2 set-aware, B3 constraint record + trusted exact solver (record errors count as parse failures). Oracle constraints + solver needs no calls and must reach 100%. Gold-constraints-to-model is out of the pilot (would add 768 calls).
- Models (three families, snapshots pinned): Qwen2.5-3B-Instruct, Phi-4-mini-instruct, SmolLM3-3B (thinking disabled). Falcon3-3B is an empty stub and Qwen3-1.7B shares a family with Qwen2.5, so neither is used.
- 24 x 8 x 3 x 4 = **2,304 primary calls; hard cap 2,500**, enforced by `CallBudget` for every call. Primary calls are never repeated; retries only after infrastructure errors (max 2 each); malformed outputs are never regenerated. Cap hit: log, amend, no partial analysis.
- Decoding frozen now: greedy, seed 0, batch size 1, no demonstrations, single user turn, input limit 4,096 tokens (no truncation), 1,024 new tokens.
- Frozen after the hardware benchmark and before the first scored call (recorded by dated amendment): precision and library versions. Rule: bf16 if peak VRAM with KV cache is at most 7.0 GiB, else 4-bit nf4; the same rule for every model.
- Truncation (Amendment 3): a (model, arm) cell with more than 10% truncated outputs makes that model invalid for every gate and its reasoning errors are not analysed. The earlier 2,048-token sensitivity run was never implemented and is removed; a larger cap needs a new amendment. G4 does not pass for a family if B1's parse-fail/other-wrong/false-infeasible share exceeds B0's at all.

## Metrics and gates (point estimates, read descriptively)
Primary: exact-set accuracy. Also: unsupported-point rate on partial items, false infeasibility, unnecessary abstention on identified items (V9 separate), containment, excess width, matched-pair accuracy, parse and truncation rates. Paraphrase consistency is not testable here (one wording per base).

| Gate | Condition |
|---|---|
| G1 gold | all items certified; audit adjudicated (precondition) |
| G2 complete tasks | B2 exact-set on V0 >= 70% in >= 2 families |
| G3 unsupported precision | B2 unsupported-point rate on partial items (V1, V2, V3) >= 10% in >= 2 families |
| G4 abstention trade-off | B1 lowers unsupported-point rate vs B0 and raises V9 unnecessary abstention by >= 10 pp, in >= 2 families; read only with the full outcome distribution (a drop caused by parse failures or other wrong answers is not a trade-off) |
| G5 pipeline | B3 exact-set on partial items >= best of B0-B2 on the same items + 5 pp in >= 2 families; 24 B3 outputs per family hand-inspected. Without a gold-constraints-to-model arm this does not isolate text interpretation |
| G6 new method | not decidable in the pilot; informational |

Statistics: cluster bootstrap over the 24 bases (10,000 resamples, seed 0), descriptive only. No p-values. A baseline within 2 pp of another is not claimed equivalent. "CI excludes zero" applies to confirmation only.

## Launch preconditions (owned by the user)
1. Confirm 24x8 versus 32x6.
2. Two-annotator audit of at least 60 items, adjudicated.
3. Hardware benchmark and precision amendment.
4. `artifacts/signoff/pilot_v1.json` bound to this protocol's sha256; `preflight()` refuses to run otherwise.

## Changes after freeze
Edit nothing in place: `load_frozen` raises on any hash mismatch. Write a dated amendment and a new lock.

## Amendment 1 (2026-12-03, before any model call; reason in protocol.yaml, old lock in LOCK.v1.json)
From the Codex 6.1 medium review (docs/reviews/): V10 is now a genuine coupling test (same target a-b; a joint cap tightens the answer from naive width 8 to 4) instead of a copyable disclosed total; V1c uses V1's rounding wording with the exact value pinned; exact-set now requires the requested unit (exact_numeric_only also reported); point answers with a contradictory upper, empty intervals, exponent-notation numbers and malformed JSON types are recorded parse failures; containment honours endpoint closure; every rate is accompanied by counts and the outcome distribution; the serial runner (per-attempt reservation, infrastructure-only retries, resumable cache) and analysis are implemented and locked. Deferred to the confirmation design: a derivation-requiring identified case, a gold-constraints-to-model arm (768 extra calls would exceed the cap), a capable-model check, the document-grounded layer.
