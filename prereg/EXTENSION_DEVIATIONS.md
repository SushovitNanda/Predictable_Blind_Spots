# Deviations from the pre-declared extension (prereg/EXTENSION.md)

This log was started on 4 Dec 2026. Each entry was recorded before any outcome data from the
affected model was looked at. The confirmatory H1–H4 (frozen six observers) are not affected.

## D1. amazon/ergo-1.0: reasoning set by effort, not by token cap

- **Under the shared protocol.** The request asked for at most 4000 reasoning tokens. Every provider
  ignored this. All 4 calls (X1 and Y1, run 1, each with its retry) reasoned for about 30k tokens,
  hit the 32k output limit and returned no JSON.
  - Under the inclusion rule this means the model is excluded.
  - The failed outputs are archived in `runs/extension_superseded/`.
- **Change.** For this model only, the request now sends `reasoning: {effort: low}` in place of
  `reasoning: {max_tokens: 4000}`. This is set in `config/models_extension_overrides.yaml`.
  - Prompt, variants, temperature, max_tokens (32000), seed, matchers and the inclusion rule are
    unchanged.
- **Probe (X1, seed 1, not used as data).** 21,177 reasoning tokens, finished normally, valid JSON.
  This was checked for completion only. Detection was not looked at.
- **Reporting.** The model is reported with this deviation flagged. Results are also shown without
  it.

## D2. liquid/lfm-3-1.7b:free: excluded, no fix possible

- **Limits.** The endpoint caps output at 8192 tokens and makes reasoning mandatory: requests that
  disable reasoning get HTTP 400.
- **Settings tried.** The following were each probed on X1 and Y1 (the first two on X1 only), with
  no data kept:
  - effort "low";
  - effort "minimal";
  - a 1024-token reasoning cap.
- **Result.** In every probe all 8192 tokens went to reasoning, and no answer was produced.
- **Status.** The model stays excluded under the inclusion rule. This is reported as a finding:
  the tiny reasoning model could not complete the task within its endpoint limits.

## D3. google/gemma-4-31b-it:free: rate-limited

- **Problem.** The free endpoint returned HTTP 429 upstream on most attempts. A retry loop ran
  every 40 min, up to 8 tries.
- **Fallback if the loop gives up.** Use the paid endpoint of the same model,
  `google/gemma-4-31b-it`. It has the same weights and is reported as paid, not free tier.

## D4. google/gemini-4-carbon: blocked by HTTP 403 "model is banned"

- **Status.** Not run while blocked. It will be run with the declared protocol, 1 run per
  variant, if access is restored.

## D5. Failed runs are treated as missing data

- **Rule.** An included model's run that does not parse after its retry is dropped. It is not
  counted as "detected nothing".
- **So far.** One such run: mistral-large-4-0, Y2, run 2. The handling is implemented in
  `scripts/analyze_extension.py`.

## Outcomes and later decisions (added 5 Dec 2026)

- **D1 outcome.** With effort "low", 6 of the 8 ergo-1.0 runs completed. Two (X2 run 2, Y1 run 2)
  hit the output limit and are treated as missing (D5).
- **D3 outcome.** The free gemma endpoint stayed rate-limited. The paid endpoint
  `google/gemma-4-31b-it` ran its two screen runs and produced a median of 9 threats, below the
  minimum of 15. The model is excluded under the inclusion rule.
- **D4 outcome.** `google/gemini-4-carbon` stayed blocked and was not run.
- **D5 outcome.** Three runs in total are missing: ergo-1.0 X2 run 2, ergo-1.0 Y1 run 2 and
  mistral-large-4-0 Y2 run 2.

## D6. Flagship models: two runs per variant instead of one

- gpt-6.2-astra and claude-opus-5.5 were run twice per variant, so that every included model has
  the same balanced design (runs 1–2 of each variant).

## D7. The 20-model set is reported as the main analysis

- **Declared.** `EXTENSION.md` declares the extension exploratory, with the confirmatory tests on
  the six frozen observers only and no p-values for the extension.
- **Change.** The sprint report presents the 20-model set (balanced runs 1–2) as its main analysis,
  applies the three primary tests and the Holm correction to it, and gives the six-model analysis
  alongside it.
- **Timing.** This choice was made on 5 Dec 2026, after provisional results of both sets had been
  seen. The report states this in its methods section and in its appendix on deviations.
- **RQ4 for the 20-model set.** Lists are pooled by developer (12 lists). The six-list analysis of
  the frozen observers is unchanged.
