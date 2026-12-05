# Results summary (auto-generated)

Single-prompt runs: 229; models: amazon/ergo-1.0, anthropic/claude-haiku-5.5, anthropic/claude-opus-5.5, anthropic/claude-sonnet-5.5, baidu/ernie-5.5-flash-preview:free, cohere/command-a-plus, google/gemini-3.8-flash, google/gemini-4-hydrogen, minimax/minimax-m4, mistralai/mistral-large-4-0, mistralai/mistral-small-2603, moonshotai/kimi-k3.1-pro, nvidia/nemotron-3-ultra-550b-a55b:free, nvidia/nemotron-3.5-lightning:free, openai/gpt-6-luna, openai/gpt-6.2-astra, openai/gpt-6.2-sol, x-ai/grok-4.7, z-ai/glm-5.3-flash, z-ai/glm-5.4

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.940 | 0.201 | 0.739 | [0.662, 0.807] | 2.387 |
| medium | 0.748 | 0.216 | 0.533 | [0.297, 0.728] | 1.455 |
| hard | 0.721 | 0.318 | 0.403 | [0.226, 0.574] | 1.060 |

H1a (Δ > 0): mean Δ = 0.559, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.335, p = 0.004

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.383 | 0.160 | 0.751 | 0.213 [0.040, 0.316] |
| medium | 0.431 | 0.099 | 0.673 | 0.147 [0.000, 0.231] |
| hard | 0.487 | 0.107 | 0.506 | 0.211 [0.000, 0.405] |
| all | 0.436 | 0.125 | 0.651 | 0.192 [0.092, 0.264] |

H2 (wording beyond seed noise): stat = 17.340, p = 0.005

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.582 (unadjusted 0.619)
- tier-adjusted φ, same_family: 0.444 (unadjusted 0.458)
- tier-adjusted φ, diff_family: 0.330 (unadjusted 0.358)
- family excess: 0.114 [0.050, 0.190], H3 p = 0.001

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.875 | [0.808, 0.933] |
| 2 | same_family | 0.912 | [0.846, 0.965] |
| 2 | diff_family | 0.915 | [0.855, 0.964] |
| 3 | same_model | 0.899 | [0.832, 0.956] |
| 3 | same_family | 0.930 | [0.872, 0.978] |
| 3 | mixed | 0.940 | [0.889, 0.984] |
| 3 | diff_family | 0.947 | [0.900, 0.988] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 60.000 | [60.000, 61.710] | 60 | 60.000 | 1.000 |
| chapman_pairs | 57.518 | [54.585, 59.667] | 60 | 60.000 | 0.200 |
| loglinear_family | 61.417 | [60.000, 104.070] | 60 | 60.000 | 0.400 |
| loglinear_indep | 60.000 | [60.000, 60.031] | 60 | 60.000 | 0.400 |

## Holm-adjusted primary tests

- H3: 0.003
- H1b_tier_trend: 0.008
- H2: 0.008

## Baselines

- best_single_model: anthropic/claude-opus-5.5
- best_single_model_one_run_coverage: 0.9583333333333334
- mean_single_run_coverage: 0.8032023289665211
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
| anthropic | large        | closed    | anthropic/claude-sonnet-5.5            | 0.953 | 0.273 |   0.68  |      0.57  |      0.783 |     2.263 | -0.531 |            27.1   |
| anthropic | small        | closed    | anthropic/claude-haiku-5.5             | 0.857 | 0.357 |   0.5   |      0.35  |      0.643 |     1.426 | -0.347 |            39.3   |
| baidu     | small        | open      | baidu/ernie-5.5-flash-preview:free     | 0.942 | 0.308 |   0.633 |      0.492 |      0.758 |     2.034 | -0.521 |            39.375 |
| cohere    | large        | open      | cohere/command-a-plus                  | 0.417 | 0.192 |   0.225 |      0.083 |      0.358 |     0.654 |  0.536 |            21.5   |
| google    | large        | closed    | google/gemini-4-hydrogen               | 0.9   | 0.24  |   0.66  |      0.547 |      0.767 |     1.978 | -0.285 |            24.8   |
| google    | small        | closed    | google/gemini-3.8-flash                | 0.76  | 0.073 |   0.687 |      0.563 |      0.797 |     2.145 |  0.369 |            14.8   |
| minimax   | large        | open      | minimax/minimax-m4                     | 0.883 | 0.408 |   0.475 |      0.325 |      0.617 |     1.406 | -0.473 |            55.75  |
| mistral   | large        | open      | mistralai/mistral-large-4-0            | 0.895 | 0.419 |   0.476 |      0.319 |      0.626 |     1.437 | -0.516 |            31.143 |
| mistral   | small        | open      | mistralai/mistral-small-2603           | 0.458 | 0.267 |   0.192 |      0.058 |      0.325 |     0.513 |  0.36  |            20.625 |
| moonshot  | large        | open      | moonshotai/kimi-k3.1-pro               | 0.9   | 0.217 |   0.683 |      0.567 |      0.792 |     2.038 | -0.244 |            34     |
| nvidia    | large        | open      | nvidia/nemotron-3-ultra-550b-a55b:free | 0.792 | 0.283 |   0.508 |      0.358 |      0.65  |     1.372 | -0.118 |            33.125 |
| nvidia    | small        | open      | nvidia/nemotron-3.5-lightning:free     | 0.333 | 0.175 |   0.158 |      0.033 |      0.275 |     0.497 |  0.676 |            12.75  |
| openai    | flagship     | closed    | openai/gpt-6.2-astra                   | 0.808 | 0.05  |   0.758 |      0.658 |      0.85  |     2.472 |  0.374 |            32.625 |
| openai    | large        | closed    | openai/gpt-6.2-sol                     | 0.81  | 0.18  |   0.63  |      0.527 |      0.727 |     1.785 |  0.019 |            54.95  |
| openai    | small        | closed    | openai/gpt-6-luna                      | 0.723 | 0.153 |   0.57  |      0.417 |      0.717 |     1.608 |  0.213 |            26.9   |
| xai       | large        | closed    | x-ai/grok-4.7                          | 0.883 | 0.45  |   0.433 |      0.275 |      0.575 |     1.3   | -0.526 |            68.625 |
| zai       | large        | open      | z-ai/glm-5.4                           | 0.825 | 0.275 |   0.55  |      0.433 |      0.65  |     1.516 | -0.166 |            24.75  |
| zai       | small        | open      | z-ai/glm-5.3-flash                     | 0.833 | 0.333 |   0.5   |      0.35  |      0.65  |     1.383 | -0.265 |            28.5   |

### By developer

| family    |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| amazon    | 0.889 | 0.111 |   0.778 |     2.397 | -0     |          90 |         90 |      0.656 |      0.889 |
| anthropic | 0.914 | 0.331 |   0.583 |     1.799 | -0.462 |         720 |        720 |      0.475 |      0.686 |
| baidu     | 0.942 | 0.308 |   0.633 |     2.034 | -0.521 |         120 |        120 |      0.492 |      0.758 |
| cohere    | 0.417 | 0.192 |   0.225 |     0.654 |  0.536 |         120 |        120 |      0.083 |      0.358 |
| google    | 0.83  | 0.157 |   0.673 |     1.958 |  0.027 |         600 |        600 |      0.562 |      0.768 |
| minimax   | 0.883 | 0.408 |   0.475 |     1.406 | -0.473 |         120 |        120 |      0.325 |      0.617 |
| mistral   | 0.662 | 0.338 |   0.324 |     0.833 | -0     |         225 |        225 |      0.195 |      0.451 |
| moonshot  | 0.9   | 0.217 |   0.683 |     2.038 | -0.244 |         120 |        120 |      0.567 |      0.792 |
| nvidia    | 0.562 | 0.229 |   0.333 |     0.895 |  0.291 |         240 |        240 |      0.2   |      0.446 |
| openai    | 0.774 | 0.147 |   0.626 |     1.796 |  0.148 |         720 |        720 |      0.521 |      0.724 |
| xai       | 0.883 | 0.45  |   0.433 |     1.3   | -0.526 |         120 |        120 |      0.275 |      0.575 |
| zai       | 0.829 | 0.304 |   0.525 |     1.456 | -0.218 |         240 |        240 |      0.413 |      0.633 |

### By price_tier

| price_tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | 0.883 | 0.229 |   0.654 |     1.922 | -0.223 |         240 |        240 |      0.542 |      0.754 |
| large        | 0.847 | 0.265 |   0.582 |     1.65  | -0.197 |        1815 |       1815 |      0.487 |      0.667 |
| small        | 0.732 | 0.221 |   0.511 |     1.386 |  0.075 |        1380 |       1380 |      0.393 |      0.622 |

### By weights

| weights   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | 0.842 | 0.228 |   0.614 |     1.748 | -0.128 |        2160 |       2160 |      0.515 |      0.708 |
| open      | 0.737 | 0.274 |   0.464 |     1.235 | -0.017 |        1275 |       1275 |      0.362 |      0.553 |

### By price_tier × tier

| price_tier   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | easy   | 0.988 | 0.175 |   0.812 |     3.004 | -0.583 |          80 |         80 |      0.688 |      0.925 |
| flagship     | hard   | 0.85  | 0.325 |   0.525 |     1.466 | -0.285 |          80 |         80 |      0.35  |      0.7   |
| flagship     | medium | 0.812 | 0.188 |   0.625 |     1.746 | -0     |          80 |         80 |      0.363 |      0.825 |
| large        | easy   | 0.959 | 0.217 |   0.742 |     2.509 | -0.472 |         605 |        605 |      0.665 |      0.813 |
| large        | hard   | 0.785 | 0.364 |   0.421 |     1.136 | -0.22  |         605 |        605 |      0.226 |      0.604 |
| large        | medium | 0.797 | 0.215 |   0.582 |     1.616 | -0.02  |         605 |        605 |      0.385 |      0.746 |
| small        | easy   | 0.907 | 0.185 |   0.722 |     2.209 | -0.21  |         460 |        460 |      0.65  |      0.793 |
| small        | hard   | 0.615 | 0.257 |   0.359 |     0.945 |  0.18  |         460 |        460 |      0.174 |      0.548 |
| small        | medium | 0.674 | 0.222 |   0.452 |     1.214 |  0.157 |         460 |        460 |      0.154 |      0.693 |

### By weights × tier

| weights   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | easy   | 0.986 | 0.178 |   0.808 |     3.104 | -0.63  |         720 |        720 |      0.725 |      0.882 |
| closed    | hard   | 0.76  | 0.317 |   0.443 |     1.181 | -0.114 |         720 |        720 |      0.247 |      0.633 |
| closed    | medium | 0.781 | 0.189 |   0.592 |     1.653 |  0.054 |         720 |        720 |      0.378 |      0.779 |
| open      | easy   | 0.861 | 0.24  |   0.621 |     1.786 | -0.189 |         425 |        425 |      0.555 |      0.685 |
| open      | hard   | 0.656 | 0.32  |   0.336 |     0.868 |  0.032 |         425 |        425 |      0.18  |      0.485 |
| open      | medium | 0.694 | 0.261 |   0.433 |     1.144 |  0.066 |         425 |        425 |      0.167 |      0.654 |

### Output volume

Spearman over models: threats per run vs H 0.46 (p 0.041), vs F 0.45 (p 0.049), vs d′ 0.14 (p 0.544).
Open-weight models with published active parameters (n = 5): Spearman(active params, d′) = 0.36 (p 0.553).

### Family excess: all models vs the original six (same balanced runs)

- all models: 0.114 [0.050, 0.190], p 0.001
- original six: 0.026 [-0.032, 0.103], p 0.193