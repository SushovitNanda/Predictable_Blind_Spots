# Results summary (auto-generated)

Single-prompt runs: 157; models: amazon/ergo-1.0, anthropic/claude-haiku-5.5, anthropic/claude-opus-5.5, anthropic/claude-sonnet-5.5, baidu/ernie-5.5-flash-preview:free, cohere/command-a-plus, google/gemini-3.8-flash, google/gemini-4-hydrogen, minimax/minimax-m4, mistralai/mistral-large-4-0, mistralai/mistral-small-2603, moonshotai/kimi-k3.1-pro, nvidia/nemotron-3-ultra-550b-a55b:free, nvidia/nemotron-3.5-lightning:free, openai/gpt-6-luna, openai/gpt-6.2-astra, openai/gpt-6.2-sol, x-ai/grok-4.7, z-ai/glm-5.3-flash, z-ai/glm-5.4

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.924 | 0.074 | 0.850 | [0.805, 0.888] | 2.869 |
| medium | 0.718 | 0.162 | 0.557 | [0.302, 0.763] | 1.563 |
| hard | 0.683 | 0.203 | 0.480 | [0.325, 0.622] | 1.306 |

H1a (Δ > 0): mean Δ = 0.629, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.368, p = 0.003

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.284 | 0.133 | 0.875 | 0.152 [0.000, 0.226] |
| medium | 0.376 | 0.152 | 0.727 | 0.209 [0.000, 0.312] |
| hard | 0.450 | 0.052 | 0.577 | 0.090 [0.000, 0.354] |
| all | 0.376 | 0.120 | 0.736 | 0.163 [0.050, 0.238] |

H2 (wording beyond seed noise): stat = 16.000, p = 0.024

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.555 (unadjusted 0.602)
- tier-adjusted φ, same_family: 0.438 (unadjusted 0.463)
- tier-adjusted φ, diff_family: 0.361 (unadjusted 0.403)
- family excess: 0.077 [-0.006, 0.165], H3 p = 0.041

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.833 | [0.763, 0.894] |
| 2 | diff_family | 0.894 | [0.823, 0.955] |
| 2 | same_family | 0.896 | [0.825, 0.953] |
| 3 | same_family | 0.923 | [0.860, 0.974] |
| 3 | mixed | 0.924 | [0.862, 0.977] |
| 3 | diff_family | 0.928 | [0.862, 0.982] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 60.184 | [59.458, 67.137] | 60 | 59.500 | 1.000 |
| chapman_pairs | 55.897 | [51.612, 59.287] | 60 | 59.500 | 0.000 |
| loglinear_family | 59.500 | [58.500, 60.000] | 60 | 59.500 | 0.500 |
| loglinear_indep | 59.500 | [58.500, 60.000] | 60 | 59.500 | 0.500 |

## Holm-adjusted primary tests

- H1b_tier_trend: 0.008
- H2: 0.048
- H3: 0.048

## Baselines

- best_single_model: anthropic/claude-opus-5.5
- best_single_model_one_run_coverage: 0.9416666666666667
- mean_single_run_coverage: 0.7749469214437367
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 0.9666666666666667
- n_planted_items: 60

Planted flaws never found, by category: {}


## Model comparisons (descriptive, cluster-bootstrap CIs over controls)

### Per model

| family    | price_tier   | weights   | model                                  |     H |     F |   delta |   delta_lo |   delta_hi |   d_prime |      c |   threats_per_run |
|:----------|:-------------|:----------|:---------------------------------------|------:|------:|--------:|-----------:|-----------:|----------:|-------:|------------------:|
| amazon    | large        | open      | amazon/ergo-1.0                        | 0.856 | 0.056 |   0.8   |      0.689 |      0.889 |     2.595 |  0.254 |            31.167 |
| anthropic | flagship     | closed    | anthropic/claude-opus-5.5              | 0.942 | 0.233 |   0.708 |      0.55  |      0.842 |     2.259 | -0.409 |            28.625 |
| anthropic | large        | closed    | anthropic/claude-sonnet-5.5            | 0.933 | 0.125 |   0.808 |      0.7   |      0.9   |     2.609 | -0.169 |            26.625 |
| anthropic | small        | closed    | anthropic/claude-haiku-5.5             | 0.875 | 0.2   |   0.675 |      0.542 |      0.8   |     1.968 | -0.151 |            41     |
| baidu     | small        | open      | baidu/ernie-5.5-flash-preview:free     | 0.883 | 0.183 |   0.7   |      0.55  |      0.833 |     2.069 | -0.141 |            39.375 |
| cohere    | large        | open      | cohere/command-a-plus                  | 0.375 | 0.133 |   0.242 |      0.1   |      0.367 |     0.781 |  0.706 |            21.5   |
| google    | large        | closed    | google/gemini-4-hydrogen               | 0.892 | 0.125 |   0.767 |      0.65  |      0.867 |     2.354 | -0.041 |            24.125 |
| google    | small        | closed    | google/gemini-3.8-flash                | 0.733 | 0.058 |   0.675 |      0.558 |      0.783 |     2.155 |  0.461 |            14.75  |
| minimax   | large        | open      | minimax/minimax-m4                     | 0.858 | 0.242 |   0.617 |      0.483 |      0.742 |     1.754 | -0.183 |            55.75  |
| mistral   | large        | open      | mistralai/mistral-large-4-0            | 0.876 | 0.181 |   0.695 |      0.541 |      0.83  |     2.039 | -0.119 |            31.143 |
| mistral   | small        | open      | mistralai/mistral-small-2603           | 0.433 | 0.142 |   0.292 |      0.15  |      0.425 |     0.893 |  0.613 |            20.625 |
| moonshot  | large        | open      | moonshotai/kimi-k3.1-pro               | 0.875 | 0.142 |   0.733 |      0.617 |      0.833 |     2.195 | -0.038 |            34     |
| nvidia    | large        | open      | nvidia/nemotron-3-ultra-550b-a55b:free | 0.758 | 0.175 |   0.583 |      0.458 |      0.7   |     1.618 |  0.115 |            33.125 |
| nvidia    | small        | open      | nvidia/nemotron-3.5-lightning:free     | 0.325 | 0.083 |   0.242 |      0.142 |      0.35  |     0.911 |  0.905 |            12.75  |
| openai    | flagship     | closed    | openai/gpt-6.2-astra                   | 0.842 | 0.008 |   0.833 |      0.725 |      0.933 |     3.234 |  0.627 |            32.625 |
| openai    | large        | closed    | openai/gpt-6.2-sol                     | 0.842 | 0.108 |   0.733 |      0.625 |      0.842 |     2.208 |  0.114 |            54     |
| openai    | small        | closed    | openai/gpt-6-luna                      | 0.725 | 0.083 |   0.642 |      0.483 |      0.783 |     1.953 |  0.384 |            27.5   |
| xai       | large        | closed    | x-ai/grok-4.7                          | 0.867 | 0.283 |   0.583 |      0.442 |      0.708 |     1.664 | -0.265 |            68.625 |
| zai       | large        | open      | z-ai/glm-5.4                           | 0.825 | 0.175 |   0.65  |      0.525 |      0.767 |     1.848 | -0     |            24.75  |
| zai       | small        | open      | z-ai/glm-5.3-flash                     | 0.817 | 0.167 |   0.65  |      0.5   |      0.775 |     1.849 |  0.032 |            28.5   |

### By developer

| family    |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| amazon    | 0.856 | 0.056 |   0.8   |     2.595 |  0.254 |          90 |         90 |      0.689 |      0.889 |
| anthropic | 0.917 | 0.186 |   0.731 |     2.265 | -0.243 |         360 |        360 |      0.614 |      0.833 |
| baidu     | 0.883 | 0.183 |   0.7   |     2.069 | -0.141 |         120 |        120 |      0.55  |      0.833 |
| cohere    | 0.375 | 0.133 |   0.242 |     0.781 |  0.706 |         120 |        120 |      0.1   |      0.367 |
| google    | 0.812 | 0.092 |   0.721 |     2.203 |  0.219 |         240 |        240 |      0.617 |      0.817 |
| minimax   | 0.858 | 0.242 |   0.617 |     1.754 | -0.183 |         120 |        120 |      0.483 |      0.742 |
| mistral   | 0.64  | 0.16  |   0.48  |     1.345 |  0.316 |         225 |        225 |      0.361 |      0.589 |
| moonshot  | 0.875 | 0.142 |   0.733 |     2.195 | -0.038 |         120 |        120 |      0.617 |      0.833 |
| nvidia    | 0.542 | 0.129 |   0.412 |     1.227 |  0.509 |         240 |        240 |      0.304 |      0.513 |
| openai    | 0.803 | 0.067 |   0.736 |     2.34  |  0.322 |         360 |        360 |      0.622 |      0.836 |
| xai       | 0.867 | 0.283 |   0.583 |     1.664 | -0.265 |         120 |        120 |      0.442 |      0.708 |
| zai       | 0.821 | 0.171 |   0.65  |     1.859 |  0.016 |         240 |        240 |      0.521 |      0.762 |

### By price_tier

| price_tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | 0.892 | 0.121 |   0.771 |     2.39  | -0.032 |         240 |        240 |      0.658 |      0.867 |
| large        | 0.813 | 0.161 |   0.652 |     1.877 |  0.052 |        1275 |       1275 |      0.553 |      0.739 |
| small        | 0.685 | 0.131 |   0.554 |     1.6   |  0.32  |         840 |        840 |      0.446 |      0.644 |

### By weights

| weights   |     H |     F |   delta |   d_prime |     c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|------:|------------:|-----------:|-----------:|-----------:|
| closed    | 0.85  | 0.136 |   0.714 |     2.131 | 0.031 |        1080 |       1080 |      0.614 |      0.804 |
| open      | 0.711 | 0.155 |   0.557 |     1.573 | 0.23  |        1275 |       1275 |      0.453 |      0.647 |

### By price_tier × tier

| price_tier   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | easy   | 0.988 | 0.088 |   0.9   |     3.41  | -0.38  |          80 |         80 |      0.825 |      0.975 |
| flagship     | hard   | 0.862 | 0.2   |   0.663 |     1.9   | -0.122 |          80 |         80 |      0.5   |      0.825 |
| flagship     | medium | 0.825 | 0.075 |   0.75  |     2.323 |  0.242 |          80 |         80 |      0.462 |      0.962 |
| large        | easy   | 0.946 | 0.089 |   0.856 |     2.935 | -0.129 |         425 |        425 |      0.802 |      0.906 |
| large        | hard   | 0.736 | 0.224 |   0.513 |     1.389 |  0.064 |         425 |        425 |      0.343 |      0.661 |
| large        | medium | 0.755 | 0.169 |   0.586 |     1.643 |  0.132 |         425 |        425 |      0.338 |      0.779 |
| small        | easy   | 0.871 | 0.046 |   0.825 |     2.791 |  0.269 |         280 |        280 |      0.786 |      0.864 |
| small        | hard   | 0.55  | 0.171 |   0.379 |     1.069 |  0.409 |         280 |        280 |      0.218 |      0.529 |
| small        | medium | 0.632 | 0.175 |   0.457 |     1.266 |  0.297 |         280 |        280 |      0.186 |      0.675 |

### By weights × tier

| weights   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | easy   | 0.994 | 0.081 |   0.914 |     3.855 | -0.534 |         360 |        360 |      0.853 |      0.967 |
| closed    | hard   | 0.786 | 0.214 |   0.572 |     1.581 | -0     |         360 |        360 |      0.4   |      0.736 |
| closed    | medium | 0.769 | 0.114 |   0.656 |     1.935 |  0.233 |         360 |        360 |      0.417 |      0.856 |
| open      | easy   | 0.864 | 0.068 |   0.795 |     2.574 |  0.194 |         425 |        425 |      0.749 |      0.842 |
| open      | hard   | 0.595 | 0.193 |   0.402 |     1.105 |  0.312 |         425 |        425 |      0.242 |      0.538 |
| open      | medium | 0.675 | 0.202 |   0.473 |     1.284 |  0.189 |         425 |        425 |      0.201 |      0.687 |

### Output volume

Spearman over models: threats per run vs H 0.45 (p 0.046), vs F 0.50 (p 0.026), vs d′ 0.16 (p 0.498).
Open-weight models with published active parameters (n = 10): Spearman(active params, d′) = 0.48 (p 0.160).

### Family excess: all models vs the original six (same balanced runs)

- all models: 0.077 [-0.006, 0.165], p 0.041
- original six: 0.023 [-0.076, 0.111], p 0.267