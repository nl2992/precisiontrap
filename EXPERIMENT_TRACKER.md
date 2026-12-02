# Experiment tracker
| id | description | type | status | artifact |
|---|---|---|---|---|
| S0 | PrecisionTrap gold-validation smoke (CPU, synthetic seed). | synthetic/CPU smoke | done | artifacts/tables/ |
| P1 | Pilot (real model outputs) | pilot | NOT STARTED | n/a |

Smoke result: Gold validation on 200 synthetic sources x 7 variants (artifacts/tables/gold_validation_smoke.csv): V0 POINT, V1/V2 BOUNDED, V1c POINT (control), V3 UNBOUNDED, V8 INFEASIBLE, **V9 POINT** (levels unknown, difference disclosed). All finite endpoints passed the exact witness check; hidden truth lies in the gold set for every POINT/BOUNDED task. An always-point system is wrong on 4/7 of tasks by construction (not an empirical result).
