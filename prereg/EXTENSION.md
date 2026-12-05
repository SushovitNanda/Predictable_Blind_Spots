# Pre-declared exploratory extension: more developers and sizes

Declared 4 Dec 2026, after the freeze (`FROZEN_sl5_facility.json`, 07:48 UTC) and before any
extension run. **Exploratory only.**
- The confirmatory tests H1–H4 use the six frozen observers alone, exactly as pre-registered.
- Nothing in this extension changes a frozen file, a frozen claim or the Holm family.

## Why

The six frozen observers give 3 developers × 2 sizes, which makes only 3 cross-developer pairs
for the shared-blind-spot comparison. The extension asks whether the sprint findings hold across:
- more developers (6 new), including open-weight and free-tier models;
- more sizes, including a premium "flagship" tier for the three primary developers and a tiny
  model.

## Models and runs

The full list is in `config/models_extension.yaml`. In summary:

| Group | Models | Runs per variant |
|---|---|---|
| Flagship tier, primary developers | gpt-6.2-astra, claude-opus-5.5, gemini-4-carbon | 1 (cost) |
| Everything else | 14 models, 5 of them free | 2 |

- **Developers:** OpenAI, Anthropic, Google, Mistral, Z.ai, NVIDIA, xAI, Moonshot, MiniMax, Amazon,
  Cohere, Baidu, Liquid.
- **Excluded as observers:** DeepSeek and Qwen, because they are the matchers.
- **Kept identical to the frozen protocol:** variants, prompt, sampling parameters, matchers,
  match rules and the matcher instruction.
- **Storage:** outputs go to `runs/extension/`, which has its own cache namespace and is never
  mixed into the confirmatory capture table.

## Inclusion (same rule as the frozen observers)

- **Screen runs:** each model first runs X1 and Y1, run 1. A model is included only if both runs
  parse (after one retry), the median is ≥ 15 threats and ≥ 90% of evidence quotes are verbatim.
- **Failing models** stop after the screen and are reported as excluded, with the reason.
- **Detection rates are never used for inclusion.**
- **Free endpoints** that are unavailable or rate-limited past the retry budget are reported as
  "not run".

## Exploratory analyses

All analyses are descriptive, with cluster-bootstrap CIs over controls (stratified by tier). There
are no p-values and no Holm correction.

| | What we estimate |
|---|---|
| E1 | H, F, Δ, d′ and c per model and tier, compared across sizes within a developer (small / large / flagship) and across developers |
| E2 | Tier-adjusted φ by pair class (same model, same developer, different developer) over all included models, and the family excess with its CI. Compared with the frozen 6-model estimate |
| E3 | Output volume: threats per run against H and F across models |
| E4 | Union coverage: adding a run of the same model vs a model of the same developer vs a model of a new developer |

## Budget

About $6 of the $15.38 top-up, after the confirmatory grid.
- Cheap and free models run first; flagships run last.
- Every step has a hard spending cap.
- If the confirmatory work needs the money, flagships are dropped first.
