# Confirmation design (draft; frozen only after pilot + feasibility results, before touching untouched sources)
Primary question: does presenting equivalent evidence as a real document (rather than explicit constraints) reduce exact-set accuracy, and is that penalty larger when the evidence carries a qualification (rounding / missing input) than when it is exact?
- Primary paired contrast (one, frozen in advance): exact-set accuracy, document representation minus formal representation, difference-in-differences between qualified (D1, D3) and unqualified (D0) items, per model, with a cluster bootstrap over source documents.
- Arms: (a) formal constraints -> model; (b) controlled prose -> model; (c) document -> model; (d) document -> extracted constraints -> exact solver; (e) oracle constraints -> exact solver (no calls; must be 100%). Arm (a) is what the synthetic pilot lacks and what separates reasoning from interpretation.
- Added controls: derivation-requiring identified-despite-gaps item; an uncoupled counterpart with V10's identical boxes; a small explicitly budgeted capable-model subset (so small-model arithmetic failure is not read as a precision failure).
- Meaningful effect size and sample size: set from the pilot/feasibility variance of the contrast (source-level SD), target a detectable difference of 10 percentage points at 80% power with the realised cluster count, frozen before any untouched data is opened. Multiplicity: one primary contrast; all else descriptive.
- Inspection: a seeded sample of 30 extracted-constraint outputs per model is read by hand including correct answers.
- Claims matrix: penalty present and larger with qualification, formal arm succeeds -> interpretation is the bottleneck (publishable finding); penalty absent -> the benchmark is not diagnostic of interpretation, report as negative; formal arm also fails -> reasoning/capability limit, no language-specific claim.


## Power and budget (round-4 addendum, analytic, not simulated)

Estimand: for each independent company-year group g, d_g = (D-minus-F accuracy gap on qualified items) minus (the same gap on unqualified items), averaged with equal weight over groups; D1 and D3 enter with equal weight per group, and a group missing a variant contributes only the contrasts it has (reported). One primary model family is named before the run; other models are secondary and not pooled.

Detectable effect at 80% power, two-sided alpha 0.05: about 2.8 * s / sqrt(G), where s is the SD of d_g. Taking s = 0.5 as a planning assumption (not a bound: the difference-in-differences can range from -2 to 2; re-estimate s from development data and show sensitivity at s = 0.7) gives: G = 25 -> 0.28; G = 50 -> 0.20; G = 100 -> 0.14; G = 200 -> 0.10.

Supply: the dev screen yields about 12 to 18 eligible sources in 883 entries (1.4 to 2%), with fewer after human audit. FinQA test (about 1,147 entries) would give roughly 15 to 25 groups, so only differences of about 0.3 or more are detectable from FinQA alone. A confirmatory claim at G >= 100 would need an extra source (TAT-QA, not yet validated) or a looser but still audited extraction. Until that supply exists the document layer is a pilot-scale diagnostic and no confirmatory claim is pre-committed.

Call budget: each group contributes (qualified + unqualified items) x 3 representations x 1 model call, plus the extraction arm; at 8 items per group and 4 call-bearing arms that is 32 calls per group per model (the oracle arm needs none), so G = 100 costs about 3,200 calls per model and a capable-model subset capped at 25 groups costs 800. Both caps are proposals pending a dated freeze.

Controls still to be constructed: a derivation-requiring identified case, an uncoupled counterpart with V10's boxes and no joint cap, and the capable-model subset.
