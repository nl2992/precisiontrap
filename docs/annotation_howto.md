# How to annotate (two independent people, A and B)

1. Open `artifacts/audit/annotate.html` in Chrome (double-click). Pick **A** or **B**. Work alone; do not compare notes until both are exported. Progress autosaves in that browser.
2. **Part 1 (64 short texts, about 1.5 hours):** answer q1 to q5 per row as defined in `artifacts/audit/README_annotators.md`. Add a note with sentence ids whenever q1=N, q2=Y, q3=N or q4=Y. Click **Export Part 1 CSV**; put the file at `artifacts/audit/annotator_A.csv` or `annotator_B.csv` (overwrite the blank one).
3. **Part 2 (8 document items, about 45 minutes):** for each item compare the formal, prose and document versions and answer e1 to e3. Click **Export Part 2 CSV** and save as `artifacts/feasibility/exemplar_ratings_A.csv` or `_B.csv`.
4. Validate: `uv run --frozen python scripts/audit.py check` then `agree`. Disagreements and flagged rows go to adjudication; only then can `artifacts/signoff/pilot_v1.json` be created (by you, not by me).
