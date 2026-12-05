# Results summary (auto-generated)

Single-prompt runs: 157; models: amazon/ergo-1.0, anthropic/claude-haiku-5.5, anthropic/claude-opus-5.5, anthropic/claude-sonnet-5.5, baidu/ernie-5.5-flash-preview:free, cohere/command-a-plus, google/gemini-3.8-flash, google/gemini-4-hydrogen, minimax/minimax-m4, mistralai/mistral-large-4-0, mistralai/mistral-small-2603, moonshotai/kimi-k3.1-pro, nvidia/nemotron-3-ultra-550b-a55b:free, nvidia/nemotron-3.5-lightning:free, openai/gpt-6-luna, openai/gpt-6.2-astra, openai/gpt-6.2-sol, x-ai/grok-4.7, z-ai/glm-5.3-flash, z-ai/glm-5.4

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.931 | 0.270 | 0.661 | [0.566, 0.750] | 2.092 |
| medium | 0.763 | 0.274 | 0.489 | [0.270, 0.666] | 1.315 |
| hard | 0.767 | 0.450 | 0.317 | [0.180, 0.461] | 0.854 |

H1a (Δ > 0): mean Δ = 0.490, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.343, p = 0.002

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.373 | 0.191 | 0.727 | 0.263 [0.148, 0.355] |
| medium | 0.434 | 0.116 | 0.656 | 0.177 [0.000, 0.283] |
| hard | 0.466 | 0.160 | 0.459 | 0.349 [0.000, 0.566] |
| all | 0.426 | 0.159 | 0.624 | 0.254 [0.173, 0.323] |

H2 (wording beyond seed noise): stat = 28.000, p = 0.002

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.536 (unadjusted 0.546)
- tier-adjusted φ, same_family: 0.392 (unadjusted 0.388)
- tier-adjusted φ, diff_family: 0.290 (unadjusted 0.304)
- family excess: 0.102 [0.020, 0.182], H3 p = 0.005

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.876 | [0.819, 0.922] |
| 2 | same_family | 0.929 | [0.871, 0.975] |
| 2 | diff_family | 0.934 | [0.885, 0.974] |
| 3 | same_family | 0.949 | [0.901, 0.987] |
| 3 | mixed | 0.957 | [0.916, 0.990] |
| 3 | diff_family | 0.964 | [0.927, 0.992] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 60.000 | [60.000, 60.000] | 60 | 60.000 | 1.000 |
| chapman_pairs | 57.940 | [55.766, 59.727] | 60 | 60.000 | 0.000 |
| loglinear_family | 60.000 | [60.000, 60.000] | 60 | 60.000 | 0.000 |
| loglinear_indep | 60.000 | [60.000, 60.000] | 60 | 60.000 | 0.000 |

## Holm-adjusted primary tests

- H2: 0.007
- H1b_tier_trend: 0.007
- H3: 0.007

## Baselines

- best_single_model: anthropic/claude-opus-5.5
- best_single_model_one_run_coverage: 0.9750000000000001
- mean_single_run_coverage: 0.8203821656050956
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 1.0
- n_planted_items: 60

Planted flaws never found, by category: {}


## Model comparisons (descriptive, cluster-bootstrap CIs over controls)

### Per model

| family    | price_tier   | weights   | model                                  |     H |     F |   delta |   delta_lo |   delta_hi |   d_prime |      c |   threats_per_run |
|:----------|:-------------|:----------|:---------------------------------------|------:|------:|--------:|-----------:|-----------:|----------:|-------:|------------------:|
| amazon    | large        | open      | amazon/ergo-1.0                        | 0.9   | 0.189 |   0.711 |      0.589 |      0.822 |     2.126 | -0.194 |            31.167 |
| anthropic | flagship     | closed    | anthropic/claude-opus-5.5              | 0.975 | 0.508 |   0.467 |      0.3   |      0.609 |     1.876 | -0.959 |            28.625 |
| anthropic | large        | closed    | anthropic/claude-sonnet-5.5            | 0.967 | 0.358 |   0.608 |      0.483 |      0.742 |     2.144 | -0.712 |            26.625 |
| anthropic | small        | closed    | anthropic/claude-haiku-5.5             | 0.908 | 0.517 |   0.392 |      0.267 |      0.525 |     1.269 | -0.676 |            41     |
| baidu     | small        | open      | baidu/ernie-5.5-flash-preview:free     | 0.95  | 0.383 |   0.567 |      0.433 |      0.692 |     1.904 | -0.658 |            39.375 |
| cohere    | large        | open      | cohere/command-a-plus                  | 0.433 | 0.233 |   0.2   |      0.067 |      0.317 |     0.554 |  0.444 |            21.5   |
| google    | large        | closed    | google/gemini-4-hydrogen               | 0.892 | 0.283 |   0.608 |      0.483 |      0.733 |     1.786 | -0.325 |            24.125 |
| google    | small        | closed    | google/gemini-3.8-flash                | 0.75  | 0.083 |   0.667 |      0.567 |      0.758 |     2.029 |  0.346 |            14.75  |
| minimax   | large        | open      | minimax/minimax-m4                     | 0.908 | 0.492 |   0.417 |      0.258 |      0.567 |     1.331 | -0.645 |            55.75  |
| mistral   | large        | open      | mistralai/mistral-large-4-0            | 0.914 | 0.514 |   0.4   |      0.272 |      0.536 |     1.308 | -0.689 |            31.143 |
| mistral   | small        | open      | mistralai/mistral-small-2603           | 0.533 | 0.267 |   0.267 |      0.125 |      0.408 |     0.7   |  0.267 |            20.625 |
| moonshot  | large        | open      | moonshotai/kimi-k3.1-pro               | 0.9   | 0.3   |   0.6   |      0.483 |      0.725 |     1.783 | -0.372 |            34     |
| nvidia    | large        | open      | nvidia/nemotron-3-ultra-550b-a55b:free | 0.792 | 0.367 |   0.425 |      0.283 |      0.55  |     1.142 | -0.233 |            33.125 |
| nvidia    | small        | open      | nvidia/nemotron-3.5-lightning:free     | 0.392 | 0.225 |   0.167 |      0.033 |      0.3   |     0.475 |  0.51  |            12.75  |
| openai    | flagship     | closed    | openai/gpt-6.2-astra                   | 0.858 | 0.083 |   0.775 |      0.658 |      0.883 |     2.421 |  0.151 |            32.625 |
| openai    | large        | closed    | openai/gpt-6.2-sol                     | 0.875 | 0.283 |   0.592 |      0.466 |      0.708 |     1.703 | -0.284 |            54     |
| openai    | small        | closed    | openai/gpt-6-luna                      | 0.8   | 0.2   |   0.6   |      0.442 |      0.75  |     1.666 | -0     |            27.5   |
| xai       | large        | closed    | x-ai/grok-4.7                          | 0.917 | 0.575 |   0.342 |      0.208 |      0.483 |     1.173 | -0.774 |            68.625 |
| zai       | large        | open      | z-ai/glm-5.4                           | 0.9   | 0.333 |   0.567 |      0.425 |      0.7   |     1.69  | -0.418 |            24.75  |
| zai       | small        | open      | z-ai/glm-5.3-flash                     | 0.875 | 0.417 |   0.458 |      0.325 |      0.583 |     1.344 | -0.463 |            28.5   |

### By developer

| family    |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| amazon    | 0.9   | 0.189 |   0.711 |     2.126 | -0.194 |          90 |         90 |      0.589 |      0.822 |
| anthropic | 0.95  | 0.461 |   0.489 |     1.73  | -0.768 |         360 |        360 |      0.392 |      0.589 |
| baidu     | 0.95  | 0.383 |   0.567 |     1.904 | -0.658 |         120 |        120 |      0.433 |      0.692 |
| cohere    | 0.433 | 0.233 |   0.2   |     0.554 |  0.444 |         120 |        120 |      0.067 |      0.317 |
| google    | 0.821 | 0.183 |   0.638 |     1.811 | -0.008 |         240 |        240 |      0.542 |      0.729 |
| minimax   | 0.908 | 0.492 |   0.417 |     1.331 | -0.645 |         120 |        120 |      0.258 |      0.567 |
| mistral   | 0.711 | 0.382 |   0.329 |     0.852 | -0.128 |         225 |        225 |      0.214 |      0.442 |
| moonshot  | 0.9   | 0.3   |   0.6   |     1.783 | -0.372 |         120 |        120 |      0.483 |      0.725 |
| nvidia    | 0.592 | 0.296 |   0.296 |     0.765 |  0.152 |         240 |        240 |      0.167 |      0.417 |
| openai    | 0.844 | 0.189 |   0.656 |     1.888 | -0.065 |         360 |        360 |      0.544 |      0.756 |
| xai       | 0.917 | 0.575 |   0.342 |     1.173 | -0.774 |         120 |        120 |      0.208 |      0.483 |
| zai       | 0.888 | 0.375 |   0.512 |     1.522 | -0.444 |         240 |        240 |      0.396 |      0.629 |

### By price_tier

| price_tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | 0.917 | 0.296 |   0.621 |     1.906 | -0.419 |         240 |        240 |      0.504 |      0.729 |
| large        | 0.853 | 0.359 |   0.493 |     1.406 | -0.343 |        1275 |       1275 |      0.405 |      0.582 |
| small        | 0.744 | 0.299 |   0.445 |     1.182 | -0.064 |         840 |        840 |      0.349 |      0.538 |

### By weights

| weights   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | 0.882 | 0.321 |   0.561 |     1.649 | -0.361 |        1080 |       1080 |      0.469 |      0.648 |
| open      | 0.768 | 0.34  |   0.428 |     1.144 | -0.159 |        1275 |       1275 |      0.335 |      0.516 |

### By price_tier × tier

| price_tier   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | easy   | 1     | 0.212 |   0.788 |     3.288 | -0.858 |          80 |         80 |      0.625 |      0.925 |
| flagship     | hard   | 0.888 | 0.438 |   0.45  |     1.344 | -0.517 |          80 |         80 |      0.262 |      0.638 |
| flagship     | medium | 0.862 | 0.238 |   0.625 |     1.775 | -0.184 |          80 |         80 |      0.387 |      0.812 |
| large        | easy   | 0.951 | 0.301 |   0.649 |     2.16  | -0.56  |         425 |        425 |      0.556 |      0.745 |
| large        | hard   | 0.802 | 0.496 |   0.306 |     0.856 | -0.419 |         425 |        425 |      0.15  |      0.479 |
| large        | medium | 0.805 | 0.28  |   0.525 |     1.437 | -0.137 |         425 |        425 |      0.327 |      0.686 |
| small        | easy   | 0.882 | 0.239 |   0.643 |     1.885 | -0.237 |         280 |        280 |      0.55  |      0.732 |
| small        | hard   | 0.679 | 0.382 |   0.296 |     0.761 | -0.082 |         280 |        280 |      0.175 |      0.421 |
| small        | medium | 0.671 | 0.275 |   0.396 |     1.038 |  0.077 |         280 |        280 |      0.121 |      0.621 |

### By weights × tier

| weights   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | easy   | 1     | 0.269 |   0.731 |     3.605 | -1.19  |         360 |        360 |      0.603 |      0.847 |
| closed    | hard   | 0.828 | 0.444 |   0.383 |     1.081 | -0.401 |         360 |        360 |      0.217 |      0.547 |
| closed    | medium | 0.819 | 0.25  |   0.569 |     1.582 | -0.119 |         360 |        360 |      0.4   |      0.719 |
| open      | easy   | 0.873 | 0.271 |   0.602 |     1.746 | -0.263 |         425 |        425 |      0.533 |      0.678 |
| open      | hard   | 0.715 | 0.454 |   0.261 |     0.682 | -0.226 |         425 |        425 |      0.128 |      0.396 |
| open      | medium | 0.715 | 0.294 |   0.421 |     1.107 | -0.014 |         425 |        425 |      0.16  |      0.633 |

### Output volume

Spearman over models: threats per run vs H 0.55 (p 0.012), vs F 0.55 (p 0.012), vs d′ 0.09 (p 0.719).
Open-weight models with published active parameters (n = 5): Spearman(active params, d′) = 0.67 (p 0.219).

### Family excess: all models vs the original six (same balanced runs)

- all models: 0.102 [0.020, 0.182], p 0.005
- original six: 0.046 [-0.050, 0.149], p 0.118