# Disentangling Text and Math in Word Problems: Evidence for the Bidimensional Structure of LLM Reasoning

Source: papers/extracted/text_and_math.txt. Calais, Franco, Tang, Nikas, Meira Jr., Terzi, Crovella (UFMG, Boston University). Findings of ACL 2025, pp. 12671-12688 (header L1-2). Peer-reviewed Findings. "L###" = extracted-text line.

## Read depth
- READ closely: abstract, Sec 1-6, Limitations (L1-L770).
- SKIMMED: factor-score tables (Table 5) beyond the first rows.
- NOT READ: appendices A-C (prompts, model list, full factor table).

## Task and estimand
Not a new task. They compare accuracy on the word form of a math word problem vs a pure-math form ("Solve ... <equation>") of the same item, to separate text interpretation from equation solving (Sec 1, L90-116). Answers are open-ended point values (L380-383). Questions are assumed well-posed.

## Dataset construction (Sec 3, L273-376)
40 ENEM (Brazilian college entrance) problems from 2016-2024 and an equal-sized GSM8K sample; GPT-4 (gpt-4-turbo-2024-04-09) writes SymPy code for each problem; the code is executed and the result checked against the expected answer and manually curated (L358-376); a second GPT-4 prompt converts the SymPy to a pure-math question. ENEM items needing images/tables excluded (L364-366). Result: 80 ENEM questions (40 word + 40 math) and analogous GSM8K.

## Baselines and metrics
35 models of 1.5B-14B across 9 families, 0-shot and 2-shot, with and without CoT (L385-399). Accuracy, harmonic mean, correlation, Cronbach's alpha, exploratory factor analysis (ULS, promax, parallel analysis; L554-569).

## Headline numbers (with location)
- Abstract: word-problem accuracy drops by a factor of 2 to 7 vs math-only counterparts (small models).
- Table 1 (L454-460): GSM8K word 0.520 / math 0.705; ENEM word 0.266 / math 0.545; Pearson word-vs-math 0.515 (GSM8K), 0.426 (ENEM).
- Cronbach alpha 0.972 (ENEM), 0.978 (GSM8K) (L537-538).
- Factor analysis (Table 2, L579-583): two factors, KMO 0.767/0.791, variance explained 38.04%/43.48%, factor correlation 0.708/0.794.
- Table 3 (L668-670): ENEM 85% of math items load on F1 (equation resolution) and 80% of word items on F2 (text interpretation).
- ENEM: CoT helps math form disproportionately (Fig 3, L486-493).

## Limitations (Sec 8, L724-745)
Full disentanglement impossible because the equation itself still needs modelling; only GSM8K and ENEM; small benchmark (40 each).

## Relevance to PrecisionTrap
- Methodological precedent: SymPy as a gold generator and a controlled "text vs symbolic" pair per item. PrecisionTrap's oracle-parser vs oracle-solver split and matched variants (V0-V9) follow the same controlled-variation logic. It supports using a symbolic form as the reference object.
- The gold here is an LLM-written SymPy program checked against the dataset's expected answer, a weaker verifier than exact rational witnesses.
- No underspecification, no abstention, no bounds, no finance. Small items (n=40 per source) and 1.5-14B models limit any quantitative transfer.

## Caveats
GPT-4 both writes the symbolic form and the math-question text; leakage of its own interpretation into the "pure math" form is possible (the authors flag partial entanglement in Sec 8).
