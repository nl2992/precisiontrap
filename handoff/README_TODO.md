# What I need from you (3 files)

1. `1_adjudication_FILL_ME.csv` (24 rows). Fill ONLY the column `final_verdict(pass|repair|exclude)` (and optionally `final_note`). My proposal is in `my_proposal`: pass for all. For the 3 half-unit rows, decide after step 2.
2. `2_reaudit_rounding_FILL_ME.csv` (6 rows: 3 items x annotators A and B). Read `new_document`, then enter Y or N for q1 (text entails the closed +-0.5 constraints) and q4 (a careful reader could read it differently). Add a note if q1=N or q4=Y. Annotators A and B should be the same two people as before.
3. `3_pilot_v1_TEMPLATE.json`: edit the three false flags to true once true: `variant_choice_confirmed_by_user` (you accept the 24x8 design), `audit_adjudicated` (steps 1 and 2 done and all passed), `hardware_freeze_done` (leave false until the GPU benchmark has been run; I will tell you). Rename to `pilot_v1.json`.

Then run `uv run --frozen python scripts/apply_handoff.py <folder with your 3 filled files>` or just tell me the folder; I will validate and install them.
