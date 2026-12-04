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

Supply (corrected): mechanical eligibility on dev is 11 of 883 entries (1.2%); after company-year grouping and author screening only 2 sources are retained, and none is yet independently audited. Automatic eligibility must not be read as audited yield. Extrapolating, the FinQA test split (about 1,147 entries) might give 10 to 15 candidates and perhaps 3 to 8 retained groups, which supports NO confirmatory inference (detectable effect above 0.5 at s = 0.5). TAT-QA is deferred and counts as zero available sample.

Sensitivity: detectable effect = 2.8 * s / sqrt(G). At s = 0.7: G = 25 -> 0.39; G = 100 -> 0.20; a 0.10 effect needs about 385 groups.

Bounded development study (what current supply supports): the 2 retained sources x 4 variants x 3 representations x 2 call-bearing arms (model-direct and extract-then-solve) x 3 models = 144 calls, plus the 4 control items (2 controls x 2 base values) x 3 models x 2 arms = 24 calls; cap 200 calls including at most 2 infrastructure retries per call that fails. Items per source are four (D0, D1, D3, D9; D3 only where the quantity is inherently nonnegative), not eight. It is descriptive only. Expansion to a confirmation study is conditional on (a) an independent audit of these items, (b) a scalable audited yield of at least about 100 groups from sources other than dev, and (c) a dated freeze naming the primary model and the capped budget; none of these exist yet.

Call budget: each group contributes (qualified + unqualified items) x 3 representations x 1 model call, plus the extraction arm; at the PILOT-style design of 8 items per group and 4 call-bearing arms that is 32 calls per group per model (the document layer builds 4 items per source, so its cost is lower) (the oracle arm needs none), so G = 100 costs about 3,200 calls per model and a capable-model subset capped at 25 groups costs 800. Both caps are proposals pending a dated freeze.

Controls still to be constructed: a derivation-requiring identified case, an uncoupled counterpart with V10's boxes and no joint cap, and the capable-model subset.


Update: the bounded development study is now specified in docs/development_study_spec.md (superseded: now 66 calls, cap 100 for one source; 114/150 and 168 are HISTORICAL); the controls are implemented in src/precisiontrap/data/controls.py. Where the older paragraph above budgets 168 calls with extraction on all representations, the spec supersedes it.
