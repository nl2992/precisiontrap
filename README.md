# PrecisionTrap (Paper 9)
ACL 2027 Main / Findings (benchmark + method). Status: **Phase 0 documents + Phase 1 CPU scaffold. No LLM inference has been run. Not ready for confirmatory work.**

**Question.** Can LMs tell point-identified, partially identified, unbounded and inconsistent quantities apart, and can an identification-aware pipeline return sharp answer sets instead of unsupported points or blanket abstention?

Layout follows `PLAN.md`. Run tests: `uv run pytest -q`. Pilot smoke: `uv run python scripts/run_pilot.py`.
Papers: `papers/manifest.csv`, `fetch_report.csv`, `extract_report.csv` (PDFs and extracted text are gitignored).
Style: STYLE.md at workspace root (humanizer for prose, figures4papers via shared/figstyle.py for figures).
