# Document-grounded layer: construction protocol (v0, 2026-12-03)
Goal: items whose evidence is a real FinQA/TAT-QA context, with an exact certified answer set, and three **equivalent** representations of the same formal system, so a document penalty can be separated from a reasoning penalty. Status: protocol + a small feasibility set (see `scripts/build_feasibility.py`, `artifacts/feasibility/`). Nothing here is confirmatory.

## Eligibility (exclusion criteria are recorded, never silently applied)
- Source program is a chain of `add` / `subtract` over 2-3 operands, each a number that appears in the context table or text. Programs with `divide`, `multiply` by a non-constant, `exp`, percentages-of-total, or table aggregates (`table_sum`, ...) are out of scope for v0 (linear only; ratios need a separately validated extension).
- Each operand must occur as exactly one numeric token in the **whole supplied context** (pre-text, table, post-text). If the same value occurs elsewhere (a repeated figure, a rounded copy, a derived total), the item is excluded by the redundancy audit: editing one occurrence would leave an exact value that contradicts the intended intervention.
- Units and scale: the answer unit is "document units" (the table's stated scale); items whose scale or period is ambiguous between operands are excluded.
- The source answer must equal the recomputed program result (checked), and the program must not rely on a constant (`const_*`).

## Interventions (each is an explicit edit, listed in the item record; the original is kept)
- D0 complete: unedited context. Gold POINT.
- D1 rounding: the operand's table cell is kept, and one sentence is appended: "The figure for <row>, <column> is rounded to the nearest unit; the true value is within 0.5 of the displayed value." Closed interval +-0.5. Bare "about" / "approximately" is NEVER given an invented tolerance: no item uses it without an explicit numeric tolerance.
- D3 missing input: the operand's cell is replaced by "n/a" and one sentence states it cannot be negative. Gold UNBOUNDED one-sided.
- D9 identified-despite-gaps: both operands' cells become "n/a" and one sentence states the exact difference (the answer is derivable but neither operand is). Gold POINT.
(Deferred to confirmation: inconsistent, coupled-uncoupled pair with identical boxes, a derivation-requiring identified case where the stated relation involves a third quantity.)

## Equivalent representations of one formal system
1. formal: explicit constraint list (variables, relations, target) as in `schemas.record_to_system`;
2. controlled prose: only the evidence sentences about the operands (no distractor context);
3. document: the full edited context. The system's constraints must be **entailed by the document and nothing else in it relevant to the target** (the redundancy audit above covers other numeric occurrences; a human audit covers non-numeric statements).

## Grouping and splits
Group by company-year (e.g. AMT/2005), not page: all pages of a filing share a group and at most one source per group enters the set. The feasibility set is drawn from **FinQA dev**, which is DEVELOPMENT data here (train was not fully downloadable). It is used to build and debug the layer, never for confirmatory claims. FinQA test and TAT-QA stay untouched until the confirmation design is frozen.

Screening budget: 18 of 883 dev entries are eligible after all filters (25 more were rejected specifically for arithmetic reconstruction; about 2% yield), so 300 confirmatory candidates would need roughly 10,000 entries screened; the FinQA test split alone cannot supply that, so the confirmation size must be set from the achievable yield, not the other way round. Every manual screen exclusion (`SCREEN_EXCLUDE` in `doc_layer.py`) is an author screen, not an independent audit.

## Audit
Every document item is checked by two annotators with the same five questions as the synthetic audit plus: (6) does any other part of the context state or imply a value for the edited quantity? (7) is the target (and period) unambiguous? Disagreements are adjudicated; failed items are excluded in the ledger.
