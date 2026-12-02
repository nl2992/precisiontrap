# Comparator registry

B0 direct, B1 CoT, B2 uncertainty prompting, B3 PoT, B4 symbolic tools, B5 interval prompting, B6 extraction+interval propagation, B7 extraction+solver, B8 abstention prompting, B9 FinVerBench/AnTBench/QuestBench competitor, Oracle (gold constraints + exact solver) with oracle-parser/oracle-solver split. Implemented: Oracle solver only.

Parity rule: every comparator gets equivalent inference, token, supervision and calibration budget. Distinguish exact reproduction from adapted implementation. No comparator has been reproduced yet.
