# Results summary (auto-generated)

Single-prompt runs: 229; models: amazon/ergo-1.0, anthropic/claude-haiku-5.5, anthropic/claude-opus-5.5, anthropic/claude-sonnet-5.5, baidu/ernie-5.5-flash-preview:free, cohere/command-a-plus, google/gemini-3.8-flash, google/gemini-4-hydrogen, minimax/minimax-m4, mistralai/mistral-large-4-0, mistralai/mistral-small-2603, moonshotai/kimi-k3.1-pro, nvidia/nemotron-3-ultra-550b-a55b:free, nvidia/nemotron-3.5-lightning:free, openai/gpt-6-luna, openai/gpt-6.2-astra, openai/gpt-6.2-sol, x-ai/grok-4.7, z-ai/glm-5.3-flash, z-ai/glm-5.4

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.923 | 0.069 | 0.854 | [0.812, 0.890] | 2.904 |
| medium | 0.715 | 0.144 | 0.571 | [0.318, 0.773] | 1.629 |
| hard | 0.625 | 0.207 | 0.418 | [0.267, 0.560] | 1.135 |

H1a (Δ > 0): mean Δ = 0.615, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.435, p = 0.001

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.313 | 0.107 | 0.856 | 0.125 [0.000, 0.212] |
| medium | 0.409 | 0.061 | 0.700 | 0.087 [0.000, 0.233] |
| hard | 0.471 | 0.057 | 0.503 | 0.113 [0.000, 0.412] |
| all | 0.403 | 0.078 | 0.702 | 0.111 [0.000, 0.221] |

H2 (wording beyond seed noise): stat = 6.780, p = 0.173

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.589 (unadjusted 0.636)
- tier-adjusted φ, same_family: 0.458 (unadjusted 0.482)
- tier-adjusted φ, diff_family: 0.367 (unadjusted 0.416)
- family excess: 0.091 [0.028, 0.155], H3 p = 0.002

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.837 | [0.761, 0.904] |
| 2 | diff_family | 0.875 | [0.802, 0.936] |
| 2 | same_family | 0.877 | [0.799, 0.939] |
| 3 | same_model | 0.869 | [0.797, 0.934] |
| 3 | same_family | 0.903 | [0.832, 0.961] |
| 3 | mixed | 0.910 | [0.845, 0.966] |
| 3 | diff_family | 0.914 | [0.849, 0.970] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 59.306 | [57.258, 61.847] | 60 | 59.000 | 1.000 |
| chapman_pairs | 55.607 | [51.678, 59.000] | 60 | 59.000 | 0.000 |
| loglinear_family | 61.446 | [58.262, 108.100] | 60 | 59.000 | 0.800 |
| loglinear_indep | 59.000 | [57.000, 60.000] | 60 | 59.000 | 0.800 |

## Holm-adjusted primary tests

- H1b_tier_trend: 0.002
- H3: 0.004
- H2: 0.173

## Baselines

- best_single_model: anthropic/claude-opus-5.5
- best_single_model_one_run_coverage: 0.925
- mean_single_run_coverage: 0.7545851528384279
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 0.9833333333333333
- n_planted_items: 60

Planted flaws never found, by category: {}


## Model comparisons (descriptive, cluster-bootstrap CIs over controls)

### Per model

| family    | price_tier   | weights   | model                                  |     H |     F |   delta |   delta_lo |   delta_hi |   d_prime |      c |   threats_per_run |
|:----------|:-------------|:----------|:---------------------------------------|------:|------:|--------:|-----------:|-----------:|----------:|-------:|------------------:|
| amazon    | large        | open      | amazon/ergo-1.0                        | 0.789 | 0.056 |   0.733 |      0.622 |      0.822 |     2.343 |  0.38  |            31.167 |
| anthropic | flagship     | closed    | anthropic/claude-opus-5.5              | 0.925 | 0.25  |   0.675 |      0.541 |      0.8   |     2.083 | -0.374 |            28.625 |
| anthropic | large        | closed    | anthropic/claude-sonnet-5.5            | 0.913 | 0.133 |   0.78  |      0.68  |      0.873 |     2.458 | -0.124 |            27.1   |
| anthropic | small        | closed    | anthropic/claude-haiku-5.5             | 0.827 | 0.19  |   0.637 |      0.517 |      0.757 |     1.811 | -0.031 |            39.3   |
| baidu     | small        | open      | baidu/ernie-5.5-flash-preview:free     | 0.867 | 0.175 |   0.692 |      0.533 |      0.833 |     2.021 | -0.086 |            39.375 |
| cohere    | large        | open      | cohere/command-a-plus                  | 0.358 | 0.117 |   0.242 |      0.092 |      0.375 |     0.816 |  0.768 |            21.5   |
| google    | large        | closed    | google/gemini-4-hydrogen               | 0.893 | 0.133 |   0.76  |      0.663 |      0.853 |     2.343 | -0.066 |            24.8   |
| google    | small        | closed    | google/gemini-3.8-flash                | 0.74  | 0.06  |   0.68  |      0.557 |      0.79  |     2.184 |  0.451 |            14.8   |
| minimax   | large        | open      | minimax/minimax-m4                     | 0.817 | 0.233 |   0.583 |      0.45  |      0.708 |     1.614 | -0.086 |            55.75  |
| mistral   | large        | open      | mistralai/mistral-large-4-0            | 0.819 | 0.2   |   0.619 |      0.476 |      0.761 |     1.732 | -0.034 |            31.143 |
| mistral   | small        | open      | mistralai/mistral-small-2603           | 0.433 | 0.142 |   0.292 |      0.133 |      0.433 |     0.893 |  0.613 |            20.625 |
| moonshot  | large        | open      | moonshotai/kimi-k3.1-pro               | 0.833 | 0.142 |   0.692 |      0.592 |      0.792 |     2.016 |  0.052 |            34     |
| nvidia    | large        | open      | nvidia/nemotron-3-ultra-550b-a55b:free | 0.733 | 0.175 |   0.558 |      0.433 |      0.675 |     1.541 |  0.154 |            33.125 |
| nvidia    | small        | open      | nvidia/nemotron-3.5-lightning:free     | 0.3   | 0.083 |   0.217 |      0.108 |      0.333 |     0.841 |  0.94  |            12.75  |
| openai    | flagship     | closed    | openai/gpt-6.2-astra                   | 0.758 | 0.008 |   0.75  |      0.642 |      0.85  |     2.939 |  0.775 |            32.625 |
| openai    | large        | closed    | openai/gpt-6.2-sol                     | 0.733 | 0.11  |   0.623 |      0.517 |      0.72  |     1.84  |  0.3   |            54.95  |
| openai    | small        | closed    | openai/gpt-6-luna                      | 0.647 | 0.097 |   0.55  |      0.4   |      0.68  |     1.668 |  0.459 |            26.9   |
| xai       | large        | closed    | x-ai/grok-4.7                          | 0.833 | 0.275 |   0.558 |      0.425 |      0.675 |     1.549 | -0.182 |            68.625 |
| zai       | large        | open      | z-ai/glm-5.4                           | 0.775 | 0.2   |   0.575 |      0.467 |      0.667 |     1.581 |  0.042 |            24.75  |
| zai       | small        | open      | z-ai/glm-5.3-flash                     | 0.775 | 0.183 |   0.592 |      0.425 |      0.742 |     1.641 |  0.073 |            28.5   |

### By developer

| family    |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| amazon    | 0.789 | 0.056 |   0.733 |     2.343 |  0.38  |          90 |         90 |      0.622 |      0.822 |
| anthropic | 0.879 | 0.176 |   0.703 |     2.096 | -0.12  |         720 |        720 |      0.6   |      0.801 |
| baidu     | 0.867 | 0.175 |   0.692 |     2.021 | -0.086 |         120 |        120 |      0.533 |      0.833 |
| cohere    | 0.358 | 0.117 |   0.242 |     0.816 |  0.768 |         120 |        120 |      0.092 |      0.375 |
| google    | 0.817 | 0.097 |   0.72  |     2.198 |  0.198 |         600 |        600 |      0.62  |      0.812 |
| minimax   | 0.817 | 0.233 |   0.583 |     1.614 | -0.086 |         120 |        120 |      0.45  |      0.708 |
| mistral   | 0.613 | 0.169 |   0.444 |     1.239 |  0.333 |         225 |        225 |      0.317 |      0.559 |
| moonshot  | 0.833 | 0.142 |   0.692 |     2.016 |  0.052 |         120 |        120 |      0.592 |      0.792 |
| nvidia    | 0.517 | 0.129 |   0.388 |     1.165 |  0.541 |         240 |        240 |      0.271 |      0.496 |
| openai    | 0.701 | 0.088 |   0.614 |     1.88  |  0.413 |         720 |        720 |      0.504 |      0.71  |
| xai       | 0.833 | 0.275 |   0.558 |     1.549 | -0.182 |         120 |        120 |      0.425 |      0.675 |
| zai       | 0.775 | 0.192 |   0.583 |     1.619 |  0.058 |         240 |        240 |      0.458 |      0.692 |

### By price_tier

| price_tier   |     H |     F |   delta |   d_prime |     c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|------:|------:|--------:|----------:|------:|------------:|-----------:|-----------:|-----------:|
| flagship     | 0.842 | 0.129 |   0.712 |     2.119 | 0.064 |         240 |        240 |      0.608 |      0.804 |
| large        | 0.794 | 0.152 |   0.642 |     1.846 | 0.104 |        1815 |       1815 |      0.551 |      0.721 |
| small        | 0.688 | 0.126 |   0.562 |     1.633 | 0.327 |        1380 |       1380 |      0.451 |      0.668 |

### By weights

| weights   |     H |     F |   delta |   d_prime |     c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|------:|------------:|-----------:|-----------:|-----------:|
| closed    | 0.8   | 0.13  |   0.67  |     1.966 | 0.142 |        2160 |       2160 |      0.575 |      0.756 |
| open      | 0.678 | 0.157 |   0.521 |     1.467 | 0.273 |        1275 |       1275 |      0.416 |      0.611 |

### By price_tier × tier

| price_tier   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | easy   | 0.95  | 0.062 |   0.888 |     3.085 | -0.051 |          80 |         80 |      0.837 |      0.95  |
| flagship     | hard   | 0.825 | 0.25  |   0.575 |     1.584 | -0.127 |          80 |         80 |      0.4   |      0.75  |
| flagship     | medium | 0.75  | 0.075 |   0.675 |     2.068 |  0.369 |          80 |         80 |      0.438 |      0.862 |
| large        | easy   | 0.945 | 0.081 |   0.864 |     2.99  | -0.101 |         605 |        605 |      0.823 |      0.906 |
| large        | hard   | 0.683 | 0.23  |   0.453 |     1.212 |  0.132 |         605 |        605 |      0.309 |      0.577 |
| large        | medium | 0.754 | 0.145 |   0.608 |     1.738 |  0.184 |         605 |        605 |      0.381 |      0.785 |
| small        | easy   | 0.889 | 0.054 |   0.835 |     2.813 |  0.189 |         460 |        460 |      0.787 |      0.88  |
| small        | hard   | 0.515 | 0.17  |   0.346 |     0.991 |  0.457 |         460 |        460 |      0.165 |      0.528 |
| small        | medium | 0.659 | 0.154 |   0.504 |     1.423 |  0.303 |         460 |        460 |      0.204 |      0.748 |

### By weights × tier

| weights   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | easy   | 0.965 | 0.062 |   0.903 |     3.336 | -0.139 |         720 |        720 |      0.864 |      0.939 |
| closed    | hard   | 0.686 | 0.215 |   0.471 |     1.271 |  0.151 |         720 |        720 |      0.303 |      0.632 |
| closed    | medium | 0.749 | 0.112 |   0.636 |     1.88  |  0.271 |         720 |        720 |      0.403 |      0.838 |
| open      | easy   | 0.852 | 0.08  |   0.772 |     2.439 |  0.179 |         425 |        425 |      0.713 |      0.831 |
| open      | hard   | 0.522 | 0.193 |   0.329 |     0.92  |  0.404 |         425 |        425 |      0.197 |      0.448 |
| open      | medium | 0.659 | 0.198 |   0.461 |     1.256 |  0.22  |         425 |        425 |      0.174 |      0.685 |

### Output volume

Spearman over models: threats per run vs H 0.43 (p 0.058), vs F 0.41 (p 0.075), vs d′ 0.17 (p 0.482).
Open-weight models with published active parameters (n = 5): Spearman(active params, d′) = 0.36 (p 0.553).

### Family excess: all models vs the original six (same balanced runs)

- all models: 0.091 [0.028, 0.155], p 0.002
- original six: 0.048 [-0.010, 0.139], p 0.058