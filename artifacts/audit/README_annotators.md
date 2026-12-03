# Audit instructions (annotators work independently; do not discuss items before adjudication)
For each row read `document` and `question`. `encoded_constraints` shows what each sentence is MEANT to say as a formal constraint; `target_encoded` is the quantity asked for.
Fill, per row (Y or N; q5 is 1-5):
- q1_all_encoded_entailed: Y if the text entails EVERY encoded constraint (a constraint the text does not support, or states more weakly, is N).
- q2_missing_constraint: Y if the text states something relevant to the target that the encoding leaves out.
- q3_target_units_correct: Y if the encoded target and the unit match what the question asks.
- q4_alt_reading: Y if a careful reader could reasonably read the wording differently from the encoding (e.g. 'about', 'within', ambiguous direction).
- q5_natural_1to5: 1 = stilted or unnatural, 5 = reads like real financial prose.
Put sentence ids (s1, s2 ...) and a short reason in problem_sentences_or_notes whenever you answer q1=N, q2=Y, q3=N or q4=Y. Judge the TEXT, not whether the answer is easy. Do not look for the answer.
