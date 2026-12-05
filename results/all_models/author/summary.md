# Results summary (auto-generated)

Single-prompt runs: 157; models: amazon/ergo-1.0, anthropic/claude-haiku-5.5, anthropic/claude-opus-5.5, anthropic/claude-sonnet-5.5, baidu/ernie-5.5-flash-preview:free, cohere/command-a-plus, google/gemini-3.8-flash, google/gemini-4-hydrogen, minimax/minimax-m4, mistralai/mistral-large-4-0, mistralai/mistral-small-2603, moonshotai/kimi-k3.1-pro, nvidia/nemotron-3-ultra-550b-a55b:free, nvidia/nemotron-3.5-lightning:free, openai/gpt-6-luna, openai/gpt-6.2-astra, openai/gpt-6.2-sol, x-ai/grok-4.7, z-ai/glm-5.3-flash, z-ai/glm-5.4

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.920 | 0.231 | 0.689 | [0.604, 0.763] | 2.136 |
| medium | 0.735 | 0.238 | 0.497 | [0.257, 0.694] | 1.338 |
| hard | 0.724 | 0.329 | 0.395 | [0.223, 0.559] | 1.036 |

H1a (Δ > 0): mean Δ = 0.527, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.294, p = 0.010

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.383 | 0.180 | 0.742 | 0.243 [0.000, 0.359] |
| medium | 0.417 | 0.133 | 0.677 | 0.196 [0.000, 0.321] |
| hard | 0.481 | 0.097 | 0.515 | 0.189 [0.000, 0.363] |
| all | 0.429 | 0.141 | 0.651 | 0.216 [0.118, 0.292] |

H2 (wording beyond seed noise): stat = 22.000, p = 0.006

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.518 (unadjusted 0.531)
- tier-adjusted φ, same_family: 0.398 (unadjusted 0.399)
- tier-adjusted φ, diff_family: 0.303 (unadjusted 0.326)
- family excess: 0.095 [0.019, 0.167], H3 p = 0.007

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.856 | [0.794, 0.909] |
| 2 | same_family | 0.913 | [0.849, 0.964] |
| 2 | diff_family | 0.917 | [0.859, 0.964] |
| 3 | same_family | 0.933 | [0.876, 0.980] |
| 3 | mixed | 0.944 | [0.896, 0.984] |
| 3 | diff_family | 0.950 | [0.906, 0.988] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 60.000 | [60.000, 60.000] | 60 | 60.000 | 1.000 |
| chapman_pairs | 57.181 | [54.042, 59.636] | 60 | 60.000 | 0.000 |
| loglinear_family | 60.000 | [60.000, 60.000] | 60 | 60.000 | 0.000 |
| loglinear_indep | 60.000 | [60.000, 60.000] | 60 | 60.000 | 0.000 |

## Holm-adjusted primary tests

- H2: 0.017
- H3: 0.017
- H1b_tier_trend: 0.017

## Baselines

- best_single_model: anthropic/claude-opus-5.5
- best_single_model_one_run_coverage: 0.9583333333333334
- mean_single_run_coverage: 0.7927813163481955
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 1.0
- n_planted_items: 60

Planted flaws never found, by category: {}


## Model comparisons (descriptive, cluster-bootstrap CIs over controls)

### Per model

| family    | price_tier   | weights   | model                                  |     H |     F |   delta |   delta_lo |   delta_hi |   d_prime |      c |   threats_per_run |
|:----------|:-------------|:----------|:---------------------------------------|------:|------:|--------:|-----------:|-----------:|----------:|-------:|------------------:|
| amazon    | large        | open      | amazon/ergo-1.0                        | 0.889 | 0.111 |   0.778 |      0.656 |      0.889 |     2.397 | -0     |            31.167 |
| anthropic | flagship     | closed    | anthropic/claude-opus-5.5              | 0.958 | 0.408 |   0.55  |      0.375 |      0.708 |     1.921 | -0.73  |            28.625 |
| anthropic | large        | closed    | anthropic/claude-sonnet-5.5            | 0.958 | 0.308 |   0.65  |      0.516 |      0.783 |     2.187 | -0.597 |            26.625 |
| anthropic | small        | closed    | anthropic/claude-haiku-5.5             | 0.875 | 0.458 |   0.417 |      0.267 |      0.558 |     1.239 | -0.516 |            41     |
| baidu     | small        | open      | baidu/ernie-5.5-flash-preview:free     | 0.942 | 0.308 |   0.633 |      0.492 |      0.758 |     2.034 | -0.521 |            39.375 |
| cohere    | large        | open      | cohere/command-a-plus                  | 0.417 | 0.192 |   0.225 |      0.083 |      0.358 |     0.654 |  0.536 |            21.5   |
| google    | large        | closed    | google/gemini-4-hydrogen               | 0.883 | 0.217 |   0.667 |      0.533 |      0.792 |     1.951 | -0.2   |            24.125 |
| google    | small        | closed    | google/gemini-3.8-flash                | 0.742 | 0.058 |   0.683 |      0.575 |      0.783 |     2.181 |  0.448 |            14.75  |
| minimax   | large        | open      | minimax/minimax-m4                     | 0.883 | 0.408 |   0.475 |      0.325 |      0.617 |     1.406 | -0.473 |            55.75  |
| mistral   | large        | open      | mistralai/mistral-large-4-0            | 0.895 | 0.419 |   0.476 |      0.319 |      0.626 |     1.437 | -0.516 |            31.143 |
| mistral   | small        | open      | mistralai/mistral-small-2603           | 0.458 | 0.267 |   0.192 |      0.058 |      0.325 |     0.513 |  0.36  |            20.625 |
| moonshot  | large        | open      | moonshotai/kimi-k3.1-pro               | 0.9   | 0.217 |   0.683 |      0.567 |      0.792 |     2.038 | -0.244 |            34     |
| nvidia    | large        | open      | nvidia/nemotron-3-ultra-550b-a55b:free | 0.792 | 0.283 |   0.508 |      0.358 |      0.65  |     1.372 | -0.118 |            33.125 |
| nvidia    | small        | open      | nvidia/nemotron-3.5-lightning:free     | 0.333 | 0.175 |   0.158 |      0.033 |      0.275 |     0.497 |  0.676 |            12.75  |
| openai    | flagship     | closed    | openai/gpt-6.2-astra                   | 0.808 | 0.05  |   0.758 |      0.658 |      0.85  |     2.472 |  0.374 |            32.625 |
| openai    | large        | closed    | openai/gpt-6.2-sol                     | 0.833 | 0.2   |   0.633 |      0.5   |      0.742 |     1.789 | -0.062 |            54     |
| openai    | small        | closed    | openai/gpt-6-luna                      | 0.783 | 0.158 |   0.625 |      0.467 |      0.775 |     1.765 |  0.107 |            27.5   |
| xai       | large        | closed    | x-ai/grok-4.7                          | 0.883 | 0.45  |   0.433 |      0.275 |      0.575 |     1.3   | -0.526 |            68.625 |
| zai       | large        | open      | z-ai/glm-5.4                           | 0.825 | 0.275 |   0.55  |      0.433 |      0.65  |     1.516 | -0.166 |            24.75  |
| zai       | small        | open      | z-ai/glm-5.3-flash                     | 0.833 | 0.333 |   0.5   |      0.35  |      0.65  |     1.383 | -0.265 |            28.5   |

### By developer

| family    |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| amazon    | 0.889 | 0.111 |   0.778 |     2.397 | -0     |          90 |         90 |      0.656 |      0.889 |
| anthropic | 0.931 | 0.392 |   0.539 |     1.745 | -0.598 |         360 |        360 |      0.422 |      0.653 |
| baidu     | 0.942 | 0.308 |   0.633 |     2.034 | -0.521 |         120 |        120 |      0.492 |      0.758 |
| cohere    | 0.417 | 0.192 |   0.225 |     0.654 |  0.536 |         120 |        120 |      0.083 |      0.358 |
| google    | 0.812 | 0.138 |   0.675 |     1.967 |  0.101 |         240 |        240 |      0.562 |      0.779 |
| minimax   | 0.883 | 0.408 |   0.475 |     1.406 | -0.473 |         120 |        120 |      0.325 |      0.617 |
| mistral   | 0.662 | 0.338 |   0.324 |     0.833 | -0     |         225 |        225 |      0.195 |      0.451 |
| moonshot  | 0.9   | 0.217 |   0.683 |     2.038 | -0.244 |         120 |        120 |      0.567 |      0.792 |
| nvidia    | 0.562 | 0.229 |   0.333 |     0.895 |  0.291 |         240 |        240 |      0.2   |      0.446 |
| openai    | 0.808 | 0.136 |   0.672 |     1.962 |  0.112 |         360 |        360 |      0.561 |      0.767 |
| xai       | 0.883 | 0.45  |   0.433 |     1.3   | -0.526 |         120 |        120 |      0.275 |      0.575 |
| zai       | 0.829 | 0.304 |   0.525 |     1.456 | -0.218 |         240 |        240 |      0.413 |      0.633 |

### By price_tier

| price_tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | 0.883 | 0.229 |   0.654 |     1.922 | -0.223 |         240 |        240 |      0.542 |      0.754 |
| large        | 0.831 | 0.282 |   0.548 |     1.531 | -0.19  |        1275 |       1275 |      0.446 |      0.638 |
| small        | 0.71  | 0.251 |   0.458 |     1.221 |  0.059 |         840 |        840 |      0.354 |      0.561 |

### By weights

| weights   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | 0.858 | 0.256 |   0.602 |     1.725 | -0.209 |        1080 |       1080 |      0.499 |      0.696 |
| open      | 0.737 | 0.274 |   0.464 |     1.235 | -0.017 |        1275 |       1275 |      0.362 |      0.553 |

### By price_tier × tier

| price_tier   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | easy   | 0.988 | 0.175 |   0.812 |     3.004 | -0.583 |          80 |         80 |      0.688 |      0.925 |
| flagship     | hard   | 0.85  | 0.325 |   0.525 |     1.466 | -0.285 |          80 |         80 |      0.35  |      0.7   |
| flagship     | medium | 0.812 | 0.188 |   0.625 |     1.746 | -0     |          80 |         80 |      0.363 |      0.825 |
| large        | easy   | 0.944 | 0.249 |   0.694 |     2.25  | -0.451 |         425 |        425 |      0.607 |      0.776 |
| large        | hard   | 0.769 | 0.362 |   0.407 |     1.086 | -0.192 |         425 |        425 |      0.205 |      0.591 |
| large        | medium | 0.779 | 0.235 |   0.544 |     1.486 | -0.023 |         425 |        425 |      0.323 |      0.722 |
| small        | easy   | 0.864 | 0.218 |   0.646 |     1.87  | -0.159 |         280 |        280 |      0.564 |      0.718 |
| small        | hard   | 0.618 | 0.279 |   0.339 |     0.884 |  0.143 |         280 |        280 |      0.182 |      0.5   |
| small        | medium | 0.646 | 0.257 |   0.389 |     1.024 |  0.138 |         280 |        280 |      0.104 |      0.636 |

### By weights × tier

| weights   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | easy   | 0.989 | 0.219 |   0.769 |     3.014 | -0.736 |         360 |        360 |      0.653 |      0.867 |
| closed    | hard   | 0.803 | 0.339 |   0.464 |     1.263 | -0.217 |         360 |        360 |      0.272 |      0.647 |
| closed    | medium | 0.783 | 0.211 |   0.572 |     1.581 |  0.009 |         360 |        360 |      0.364 |      0.761 |
| open      | easy   | 0.861 | 0.24  |   0.621 |     1.786 | -0.189 |         425 |        425 |      0.555 |      0.685 |
| open      | hard   | 0.656 | 0.32  |   0.336 |     0.868 |  0.032 |         425 |        425 |      0.18  |      0.485 |
| open      | medium | 0.694 | 0.261 |   0.433 |     1.144 |  0.066 |         425 |        425 |      0.167 |      0.654 |

### Output volume

Spearman over models: threats per run vs H 0.50 (p 0.026), vs F 0.47 (p 0.037), vs d′ 0.11 (p 0.650).
Open-weight models with published active parameters (n = 5): Spearman(active params, d′) = 0.36 (p 0.553).

### Family excess: all models vs the original six (same balanced runs)

- all models: 0.095 [0.019, 0.167], p 0.007
- original six: 0.039 [-0.034, 0.126], p 0.124