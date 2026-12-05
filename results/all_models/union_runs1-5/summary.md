# Results summary (auto-generated)

Single-prompt runs: 229; models: amazon/ergo-1.0, anthropic/claude-haiku-5.5, anthropic/claude-opus-5.5, anthropic/claude-sonnet-5.5, baidu/ernie-5.5-flash-preview:free, cohere/command-a-plus, google/gemini-3.8-flash, google/gemini-4-hydrogen, minimax/minimax-m4, mistralai/mistral-large-4-0, mistralai/mistral-small-2603, moonshotai/kimi-k3.1-pro, nvidia/nemotron-3-ultra-550b-a55b:free, nvidia/nemotron-3.5-lightning:free, openai/gpt-6-luna, openai/gpt-6.2-astra, openai/gpt-6.2-sol, x-ai/grok-4.7, z-ai/glm-5.3-flash, z-ai/glm-5.4

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.949 | 0.249 | 0.700 | [0.607, 0.784] | 2.312 |
| medium | 0.780 | 0.263 | 0.517 | [0.298, 0.693] | 1.405 |
| hard | 0.776 | 0.448 | 0.328 | [0.181, 0.479] | 0.887 |

H1a (Δ > 0): mean Δ = 0.515, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.372, p = 0.001

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.375 | 0.185 | 0.730 | 0.254 [0.155, 0.340] |
| medium | 0.438 | 0.114 | 0.655 | 0.175 [0.076, 0.243] |
| hard | 0.472 | 0.145 | 0.453 | 0.320 [0.000, 0.553] |
| all | 0.430 | 0.151 | 0.624 | 0.242 [0.156, 0.309] |

H2 (wording beyond seed noise): stat = 25.300, p = 0.001

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.603 (unadjusted 0.629)
- tier-adjusted φ, same_family: 0.446 (unadjusted 0.455)
- tier-adjusted φ, diff_family: 0.323 (unadjusted 0.335)
- family excess: 0.123 [0.041, 0.203], H3 p = 0.004

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.898 | [0.836, 0.948] |
| 2 | same_family | 0.933 | [0.876, 0.979] |
| 2 | diff_family | 0.935 | [0.885, 0.976] |
| 3 | same_model | 0.919 | [0.861, 0.967] |
| 3 | same_family | 0.949 | [0.899, 0.989] |
| 3 | mixed | 0.957 | [0.916, 0.991] |
| 3 | diff_family | 0.963 | [0.926, 0.993] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 60.000 | [60.000, 60.789] | 60 | 60.000 | 1.000 |
| chapman_pairs | 58.357 | [56.400, 60.000] | 60 | 60.000 | 0.600 |
| loglinear_family | 60.000 | [60.000, 68.903] | 60 | 60.000 | 0.200 |
| loglinear_indep | 60.000 | [60.000, 60.000] | 60 | 60.000 | 0.200 |

## Holm-adjusted primary tests

- H2: 0.004
- H1b_tier_trend: 0.004
- H3: 0.004

## Baselines

- best_single_model: anthropic/claude-opus-5.5
- best_single_model_one_run_coverage: 0.9750000000000001
- mean_single_run_coverage: 0.8349344978165938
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
| anthropic | large        | closed    | anthropic/claude-sonnet-5.5            | 0.967 | 0.37  |   0.597 |      0.49  |      0.703 |     2.144 | -0.741 |            27.1   |
| anthropic | small        | closed    | anthropic/claude-haiku-5.5             | 0.91  | 0.487 |   0.423 |      0.293 |      0.543 |     1.366 | -0.65  |            39.3   |
| baidu     | small        | open      | baidu/ernie-5.5-flash-preview:free     | 0.95  | 0.383 |   0.567 |      0.433 |      0.692 |     1.904 | -0.658 |            39.375 |
| cohere    | large        | open      | cohere/command-a-plus                  | 0.433 | 0.233 |   0.2   |      0.067 |      0.317 |     0.554 |  0.444 |            21.5   |
| google    | large        | closed    | google/gemini-4-hydrogen               | 0.907 | 0.313 |   0.593 |      0.48  |      0.713 |     1.797 | -0.414 |            24.8   |
| google    | small        | closed    | google/gemini-3.8-flash                | 0.77  | 0.113 |   0.657 |      0.54  |      0.763 |     1.938 |  0.233 |            14.8   |
| minimax   | large        | open      | minimax/minimax-m4                     | 0.908 | 0.492 |   0.417 |      0.258 |      0.567 |     1.331 | -0.645 |            55.75  |
| mistral   | large        | open      | mistralai/mistral-large-4-0            | 0.914 | 0.514 |   0.4   |      0.272 |      0.536 |     1.308 | -0.689 |            31.143 |
| mistral   | small        | open      | mistralai/mistral-small-2603           | 0.533 | 0.267 |   0.267 |      0.125 |      0.408 |     0.7   |  0.267 |            20.625 |
| moonshot  | large        | open      | moonshotai/kimi-k3.1-pro               | 0.9   | 0.3   |   0.6   |      0.483 |      0.725 |     1.783 | -0.372 |            34     |
| nvidia    | large        | open      | nvidia/nemotron-3-ultra-550b-a55b:free | 0.792 | 0.367 |   0.425 |      0.283 |      0.55  |     1.142 | -0.233 |            33.125 |
| nvidia    | small        | open      | nvidia/nemotron-3.5-lightning:free     | 0.392 | 0.225 |   0.167 |      0.033 |      0.3   |     0.475 |  0.51  |            12.75  |
| openai    | flagship     | closed    | openai/gpt-6.2-astra                   | 0.858 | 0.083 |   0.775 |      0.658 |      0.883 |     2.421 |  0.151 |            32.625 |
| openai    | large        | closed    | openai/gpt-6.2-sol                     | 0.873 | 0.253 |   0.62  |      0.51  |      0.72  |     1.798 | -0.237 |            54.95  |
| openai    | small        | closed    | openai/gpt-6-luna                      | 0.77  | 0.217 |   0.553 |      0.39  |      0.697 |     1.516 |  0.022 |            26.9   |
| xai       | large        | closed    | x-ai/grok-4.7                          | 0.917 | 0.575 |   0.342 |      0.208 |      0.483 |     1.173 | -0.774 |            68.625 |
| zai       | large        | open      | z-ai/glm-5.4                           | 0.9   | 0.333 |   0.567 |      0.425 |      0.7   |     1.69  | -0.418 |            24.75  |
| zai       | small        | open      | z-ai/glm-5.3-flash                     | 0.875 | 0.417 |   0.458 |      0.325 |      0.583 |     1.344 | -0.463 |            28.5   |

### By developer

| family    |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| amazon    | 0.9   | 0.189 |   0.711 |     2.126 | -0.194 |          90 |         90 |      0.589 |      0.822 |
| anthropic | 0.944 | 0.442 |   0.503 |     1.734 | -0.721 |         720 |        720 |      0.408 |      0.592 |
| baidu     | 0.95  | 0.383 |   0.567 |     1.904 | -0.658 |         120 |        120 |      0.433 |      0.692 |
| cohere    | 0.433 | 0.233 |   0.2   |     0.554 |  0.444 |         120 |        120 |      0.067 |      0.317 |
| google    | 0.838 | 0.213 |   0.625 |     1.779 | -0.096 |         600 |        600 |      0.527 |      0.72  |
| minimax   | 0.908 | 0.492 |   0.417 |     1.331 | -0.645 |         120 |        120 |      0.258 |      0.567 |
| mistral   | 0.711 | 0.382 |   0.329 |     0.852 | -0.128 |         225 |        225 |      0.214 |      0.442 |
| moonshot  | 0.9   | 0.3   |   0.6   |     1.783 | -0.372 |         120 |        120 |      0.483 |      0.725 |
| nvidia    | 0.592 | 0.296 |   0.296 |     0.765 |  0.152 |         240 |        240 |      0.167 |      0.417 |
| openai    | 0.828 | 0.21  |   0.618 |     1.75  | -0.069 |         720 |        720 |      0.511 |      0.713 |
| xai       | 0.917 | 0.575 |   0.342 |     1.173 | -0.774 |         120 |        120 |      0.208 |      0.483 |
| zai       | 0.888 | 0.375 |   0.512 |     1.522 | -0.444 |         240 |        240 |      0.396 |      0.629 |

### By price_tier

| price_tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | 0.917 | 0.296 |   0.621 |     1.906 | -0.419 |         240 |        240 |      0.504 |      0.729 |
| large        | 0.872 | 0.346 |   0.526 |     1.532 | -0.37  |        1815 |       1815 |      0.442 |      0.61  |
| small        | 0.772 | 0.29  |   0.482 |     1.297 | -0.095 |        1380 |       1380 |      0.377 |      0.583 |

### By weights

| weights   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | 0.875 | 0.308 |   0.566 |     1.648 | -0.323 |        2160 |       2160 |      0.474 |      0.652 |
| open      | 0.768 | 0.34  |   0.428 |     1.144 | -0.159 |        1275 |       1275 |      0.335 |      0.516 |

### By price_tier × tier

| price_tier   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | easy   | 1     | 0.212 |   0.788 |     3.288 | -0.858 |          80 |         80 |      0.625 |      0.925 |
| flagship     | hard   | 0.888 | 0.438 |   0.45  |     1.344 | -0.517 |          80 |         80 |      0.262 |      0.638 |
| flagship     | medium | 0.862 | 0.238 |   0.625 |     1.775 | -0.184 |          80 |         80 |      0.387 |      0.812 |
| large        | easy   | 0.964 | 0.269 |   0.694 |     2.398 | -0.586 |         605 |        605 |      0.606 |      0.78  |
| large        | hard   | 0.826 | 0.498 |   0.329 |     0.944 | -0.466 |         605 |        605 |      0.168 |      0.505 |
| large        | medium | 0.826 | 0.271 |   0.555 |     1.547 | -0.165 |         605 |        605 |      0.38  |      0.701 |
| small        | easy   | 0.922 | 0.228 |   0.693 |     2.153 | -0.334 |         460 |        460 |      0.598 |      0.785 |
| small        | hard   | 0.689 | 0.385 |   0.304 |     0.785 | -0.1   |         460 |        460 |      0.157 |      0.441 |
| small        | medium | 0.704 | 0.257 |   0.448 |     1.188 |  0.058 |         460 |        460 |      0.157 |      0.678 |

### By weights × tier

| weights   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | easy   | 0.994 | 0.236 |   0.758 |     3.216 | -0.89  |         720 |        720 |      0.649 |      0.856 |
| closed    | hard   | 0.811 | 0.444 |   0.367 |     1.02  | -0.37  |         720 |        720 |      0.203 |      0.528 |
| closed    | medium | 0.818 | 0.244 |   0.574 |     1.597 | -0.108 |         720 |        720 |      0.38  |      0.731 |
| open      | easy   | 0.873 | 0.271 |   0.602 |     1.746 | -0.263 |         425 |        425 |      0.533 |      0.678 |
| open      | hard   | 0.715 | 0.454 |   0.261 |     0.682 | -0.226 |         425 |        425 |      0.128 |      0.396 |
| open      | medium | 0.715 | 0.294 |   0.421 |     1.107 | -0.014 |         425 |        425 |      0.16  |      0.633 |

### Output volume

Spearman over models: threats per run vs H 0.55 (p 0.012), vs F 0.48 (p 0.033), vs d′ 0.15 (p 0.514).
Open-weight models with published active parameters (n = 5): Spearman(active params, d′) = 0.67 (p 0.219).

### Family excess: all models vs the original six (same balanced runs)

- all models: 0.123 [0.041, 0.203], p 0.004
- original six: 0.007 [-0.049, 0.081], p 0.378