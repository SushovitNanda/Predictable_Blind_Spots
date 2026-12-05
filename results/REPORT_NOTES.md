# Notes for the report (Task 4)

## Threats to validity: required items

1. **Single annotator, then an AI reviewer's labels.** The sole author labelled the disagreement
   items (Task 2) and the matcher audit sample (Task 3) alone. An AI reviewer (Claude Fable 5.2,
   not an observer or matcher in the study) then labelled every item again without seeing the
   author's labels, reading each match rule literally. Where the two differed, the reviewer's
   label was kept: 698 of 1,318 disagreement labels (53%) and 36 of 90 audit labels. The final
   labels of these items are therefore AI labels, not human annotation. The author's own sheets
   are kept as `*_original.xlsx` in the Manual Tasks folders.
   - There is no second human annotator and no inter-annotator agreement.
   - The reviewer's reading is much stricter than the author's (63% against 33% of items
     labelled none). It credited no disagreement item to C04, whose rule requires the threat to
     state that there is no reporting channel.
   - Threats on which the matchers agree keep the matchers' label, and the audit suggests the
     matchers credit more than a literal reading would (6 of 30 agreed control labels got none).
   - Report every result under four label rules: final, author, strict, lenient.
   - The reviewer is from the same developer as three observer models. It saw only the threat
     text, never the model or variant.
   - Label noise and the author's own reading of the match rules cannot be separated from
     matcher error.
   - The same person wrote the controls and match rules (Task 1) and applied them. That can make
     the rules look more consistent than an independent reader would find them.
   - **Mitigations to state:**
     - the matcher output was blind (no model names shown);
     - the rules were frozen before labelling;
     - the audit sample was labelled without suggestions;
     - results are also reported under the author's own labels and under both matcher-only rules
       (both matchers agree; either matcher), which bound the effect of the labels.
2. **Annotation provenance.** The LLM usage statement and Appendix A of the report describe
   how the Task 2 and Task 3 labels were produced (author first, then the AI review). Keep that
   wording in every later version of the report.
3. **Analysis set.** The written plan named six models and declared the extension exploratory.
   The report presents the 20-model set as the main analysis and says that this choice was
   made after provisional results were seen. Keep both analyses side by side.

4. **Forecast analyses are exploratory.** `scripts/blindspot_forecast.py` (5 Dec evening) was proposed
   by Claude after the final results were known. Say so wherever it appears (Section 4.4, Appendix B
   deviations, Appendix A.2 last item, LLM usage statement), report it under all four label rules,
   and keep the dual-use argument in Appendix A.3: the forecast helps an attacker as well as a defender.
   The held-out check (`scripts/forecast_holdout.py`, Table "tab:holdout") uses runs the forecast did not
   use (runs 3-5 and STRIDE runs of the six original models), but those runs had been seen in other
   analyses. Always call it "held-out", never "prospective" or "pre-registered".
   The prospective test (`scripts/run_prospective.py`, Appendix L) froze the forecast in
   `prereg/PROSPECTIVE_forecast.json` (5 Dec 2026 16:09 UTC) before running four closed-weight models that are not
   in the study; gemini-3.7-flash failed the inclusion rule. State its limits wherever it appears: the forecast
   method was chosen after the main results, three targets, matcher-only label rules (no hand labels), and the
   declaration is dated only by the file and run logs (no outside time stamp). Never edit that file.

5. **Family and size analyses are descriptive and post hoc.** `scripts/family_size_analysis.py` (5 Dec evening,
   at the user's request for a holistic main-text comparison) is in Section 4.5 and the appendix
   "Model Families and Sizes: Robustness". Only two flagship models exist; say so. Between size or weight
   classes, only pairs from different developers are used.
6. **LLM Usage Statement** is the last appendix section (user's decision, 5 Dec), with a pointer from
   "Code and Data" in the main text.

## Methods facts to state

- **Observer models:** 20, from 12 developers.
  - **Excluded:** liquid/lfm-3-1.7b (no answer within its endpoint's output limit) and
    google/gemma-4-31b-it (median 9 threats, below the minimum of 15).
  - **Not run:** gemini-4-carbon (blocked on the account).
- **Runs:**
  - every model has runs 1–2 of each of the 4 wording variants;
  - the six original models also have runs 3–5 and the STRIDE runs;
  - pilot passes 1–3 were separate and are not in the data.
- **amazon/ergo-1.0:** used reasoning effort "low", because every provider ignored the
  4,000-token reasoning cap.
- **Failed runs:** 3, treated as missing (ergo X2 run 2, ergo Y1 run 2, mistral-large Y2 run 2).
- **H2 needs more than 2 runs per variant** to separate wording from run-to-run noise. Test it on
  the six models with 5 runs.
- **H3 sensitivity:** report the family excess without the three weakest models.
