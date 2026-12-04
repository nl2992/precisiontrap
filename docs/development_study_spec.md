# Development study specification (draft, dated 2026-12-03; NOT frozen, no calls made)

Purpose: descriptive instrument check of the document-grounded layer and the constructed controls. It is not a confirmation study and supports no inference about effect sizes.

## Stimuli
- Sources: the retained exemplar sources in `artifacts/feasibility/items.jsonl` (currently AAPL/2014 p38 only; one source cannot support any between-source claim). Items per source: D0, D1, D3, D9 (D3 only for inherently nonnegative quantities). All shared definitions (quantity, period, scale, basis, target) come from `doc_layer.variables`.
- Controls: `data/controls.py`, two base values (a, b) giving 6 control items: derivation-identified, V10 coupled, V10 uncoupled. Text is neutral (no diagnostic label); the V10 pair differs only in the joint cap.
- Precondition: independent two-annotator judgments on all items and their rendered stimuli (`artifacts/feasibility/stimuli.md`); changes found there are applied before any call.

## Arms and call count (per model)
- Source after the first annotation round: AAPL/2014 p38 only (both annotators: equivalent, nothing else fixes the edit, definitions correct, on all 4 items). JPM/2013 p209 was excluded (annotator disagreement on question/target validity; netting of securities sold short).
- Direct answer from each of the three representations (formal, prose, document): 3 arms x 4 variants x 1 source = 12 calls.
- Extract-then-solve from the document only: 1 arm x 4 variants = 4 calls.
- Controls, direct answer from the constraint text: 6 calls.
- Oracle formal-to-solver arm: 0 calls.
- Per model: 22 calls. Models: Qwen2.5-3B-Instruct, Phi-4-mini-instruct, SmolLM3-3B: 66 calls. No capable-model subset in this study.
- Cap: 100 calls including infrastructure retries (max 2 per call; the cap leaves 34 aggregate retry attempts). Complete grid required.

## Outputs (descriptive only)
Per-cell outcome distributions (exact, unsupported point, abstain, false infeasible, other wrong, parse fail), unit mismatches, truncation flags; per-source contrasts across representations; control accuracies with the V10 coupled-minus-uncoupled difference. No significance claims.

## Expansion rule
Expansion to a confirmation study requires all of: (a) independent audit of the development items; (b) an audited, scalable supply of independent company-year groups (a supply milestone of about 100 groups is NOT the same as power); (c) a power statement: for a 0.10 source-level effect, about 196 groups at SD 0.5 or 385 at SD 0.7, with two exemplar sources unable to estimate that SD; (d) a named primary model and a capable-model subset with a capped budget, frozen by a dated amendment. TAT-QA contributes zero demonstrated supply until validated. If (b) fails, the layer stays a descriptive diagnostic.
