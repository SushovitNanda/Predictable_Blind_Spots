# Results summary (auto-generated)

Single-prompt runs: 229; models: amazon/ergo-1.0, anthropic/claude-haiku-5.5, anthropic/claude-opus-5.5, anthropic/claude-sonnet-5.5, baidu/ernie-5.5-flash-preview:free, cohere/command-a-plus, google/gemini-3.8-flash, google/gemini-4-hydrogen, minimax/minimax-m4, mistralai/mistral-large-4-0, mistralai/mistral-small-2603, moonshotai/kimi-k3.1-pro, nvidia/nemotron-3-ultra-550b-a55b:free, nvidia/nemotron-3.5-lightning:free, openai/gpt-6-luna, openai/gpt-6.2-astra, openai/gpt-6.2-sol, x-ai/grok-4.7, z-ai/glm-5.3-flash, z-ai/glm-5.4

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.943 | 0.068 | 0.875 | [0.836, 0.909] | 3.066 |
| medium | 0.735 | 0.151 | 0.584 | [0.334, 0.785] | 1.659 |
| hard | 0.699 | 0.208 | 0.491 | [0.321, 0.642] | 1.333 |

H1a (Δ > 0): mean Δ = 0.650, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.384, p = 0.002

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.289 | 0.117 | 0.872 | 0.134 [0.000, 0.219] |
| medium | 0.389 | 0.143 | 0.721 | 0.199 [0.033, 0.310] |
| hard | 0.442 | 0.121 | 0.585 | 0.207 [0.000, 0.394] |
| all | 0.379 | 0.128 | 0.735 | 0.173 [0.082, 0.247] |

H2 (wording beyond seed noise): stat = 18.060, p = 0.007

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.636 (unadjusted 0.686)
- tier-adjusted φ, same_family: 0.502 (unadjusted 0.535)
- tier-adjusted φ, diff_family: 0.392 (unadjusted 0.434)
- family excess: 0.110 [0.038, 0.200], H3 p = 0.001

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.861 | [0.786, 0.924] |
| 2 | diff_family | 0.897 | [0.824, 0.957] |
| 2 | same_family | 0.901 | [0.826, 0.959] |
| 3 | same_model | 0.887 | [0.816, 0.947] |
| 3 | same_family | 0.920 | [0.853, 0.973] |
| 3 | mixed | 0.925 | [0.861, 0.978] |
| 3 | diff_family | 0.928 | [0.864, 0.983] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 59.500 | [58.447, 64.000] | 60 | 59.000 | 1.000 |
| chapman_pairs | 56.429 | [52.599, 59.365] | 60 | 59.000 | 0.000 |
| loglinear_family | 65.902 | [60.000, 185.308] | 60 | 59.000 | 0.400 |
| loglinear_indep | 59.013 | [57.000, 60.000] | 60 | 59.000 | 0.800 |

## Holm-adjusted primary tests

- H3: 0.003
- H1b_tier_trend: 0.004
- H2: 0.007

## Baselines

- best_single_model: anthropic/claude-opus-5.5
- best_single_model_one_run_coverage: 0.9416666666666667
- mean_single_run_coverage: 0.7924308588064047
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 0.9833333333333333
- n_planted_items: 60

Planted flaws never found, by category: {}


## Model comparisons (descriptive, cluster-bootstrap CIs over controls)

### Per model

| family    | price_tier   | weights   | model                                  |     H |     F |   delta |   delta_lo |   delta_hi |   d_prime |      c |   threats_per_run |
|:----------|:-------------|:----------|:---------------------------------------|------:|------:|--------:|-----------:|-----------:|----------:|-------:|------------------:|
| amazon    | large        | open      | amazon/ergo-1.0                        | 0.856 | 0.056 |   0.8   |      0.689 |      0.889 |     2.595 |  0.254 |            31.167 |
| anthropic | flagship     | closed    | anthropic/claude-opus-5.5              | 0.942 | 0.233 |   0.708 |      0.55  |      0.842 |     2.259 | -0.409 |            28.625 |
| anthropic | large        | closed    | anthropic/claude-sonnet-5.5            | 0.937 | 0.147 |   0.79  |      0.687 |      0.883 |     2.562 | -0.235 |            27.1   |
| anthropic | small        | closed    | anthropic/claude-haiku-5.5             | 0.863 | 0.207 |   0.657 |      0.53  |      0.783 |     1.905 | -0.138 |            39.3   |
| baidu     | small        | open      | baidu/ernie-5.5-flash-preview:free     | 0.883 | 0.183 |   0.7   |      0.55  |      0.833 |     2.069 | -0.141 |            39.375 |
| cohere    | large        | open      | cohere/command-a-plus                  | 0.375 | 0.133 |   0.242 |      0.1   |      0.367 |     0.781 |  0.706 |            21.5   |
| google    | large        | closed    | google/gemini-4-hydrogen               | 0.903 | 0.147 |   0.757 |      0.657 |      0.853 |     2.339 | -0.124 |            24.8   |
| google    | small        | closed    | google/gemini-3.8-flash                | 0.76  | 0.063 |   0.697 |      0.573 |      0.803 |     2.219 |  0.406 |            14.8   |
| minimax   | large        | open      | minimax/minimax-m4                     | 0.858 | 0.242 |   0.617 |      0.483 |      0.742 |     1.754 | -0.183 |            55.75  |
| mistral   | large        | open      | mistralai/mistral-large-4-0            | 0.876 | 0.181 |   0.695 |      0.541 |      0.83  |     2.039 | -0.119 |            31.143 |
| mistral   | small        | open      | mistralai/mistral-small-2603           | 0.433 | 0.142 |   0.292 |      0.15  |      0.425 |     0.893 |  0.613 |            20.625 |
| moonshot  | large        | open      | moonshotai/kimi-k3.1-pro               | 0.875 | 0.142 |   0.733 |      0.617 |      0.833 |     2.195 | -0.038 |            34     |
| nvidia    | large        | open      | nvidia/nemotron-3-ultra-550b-a55b:free | 0.758 | 0.175 |   0.583 |      0.458 |      0.7   |     1.618 |  0.115 |            33.125 |
| nvidia    | small        | open      | nvidia/nemotron-3.5-lightning:free     | 0.325 | 0.083 |   0.242 |      0.142 |      0.35  |     0.911 |  0.905 |            12.75  |
| openai    | flagship     | closed    | openai/gpt-6.2-astra                   | 0.842 | 0.008 |   0.833 |      0.725 |      0.933 |     3.234 |  0.627 |            32.625 |
| openai    | large        | closed    | openai/gpt-6.2-sol                     | 0.827 | 0.11  |   0.717 |      0.613 |      0.81  |     2.157 |  0.141 |            54.95  |
| openai    | small        | closed    | openai/gpt-6-luna                      | 0.7   | 0.09  |   0.61  |      0.463 |      0.743 |     1.855 |  0.405 |            26.9   |
| xai       | large        | closed    | x-ai/grok-4.7                          | 0.867 | 0.283 |   0.583 |      0.442 |      0.708 |     1.664 | -0.265 |            68.625 |
| zai       | large        | open      | z-ai/glm-5.4                           | 0.825 | 0.175 |   0.65  |      0.525 |      0.767 |     1.848 | -0     |            24.75  |
| zai       | small        | open      | z-ai/glm-5.3-flash                     | 0.817 | 0.167 |   0.65  |      0.5   |      0.775 |     1.849 |  0.032 |            28.5   |

### By developer

| family    |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| amazon    | 0.856 | 0.056 |   0.8   |     2.595 |  0.254 |          90 |         90 |      0.689 |      0.889 |
| anthropic | 0.907 | 0.186 |   0.721 |     2.209 | -0.214 |         720 |        720 |      0.608 |      0.822 |
| baidu     | 0.883 | 0.183 |   0.7   |     2.069 | -0.141 |         120 |        120 |      0.55  |      0.833 |
| cohere    | 0.375 | 0.133 |   0.242 |     0.781 |  0.706 |         120 |        120 |      0.1   |      0.367 |
| google    | 0.832 | 0.105 |   0.727 |     2.209 |  0.146 |         600 |        600 |      0.622 |      0.817 |
| minimax   | 0.858 | 0.242 |   0.617 |     1.754 | -0.183 |         120 |        120 |      0.483 |      0.742 |
| mistral   | 0.64  | 0.16  |   0.48  |     1.345 |  0.316 |         225 |        225 |      0.361 |      0.589 |
| moonshot  | 0.875 | 0.142 |   0.733 |     2.195 | -0.038 |         120 |        120 |      0.617 |      0.833 |
| nvidia    | 0.542 | 0.129 |   0.412 |     1.227 |  0.509 |         240 |        240 |      0.304 |      0.513 |
| openai    | 0.776 | 0.085 |   0.692 |     2.129 |  0.306 |         720 |        720 |      0.578 |      0.79  |
| xai       | 0.867 | 0.283 |   0.583 |     1.664 | -0.265 |         120 |        120 |      0.442 |      0.708 |
| zai       | 0.821 | 0.171 |   0.65  |     1.859 |  0.016 |         240 |        240 |      0.521 |      0.762 |

### By price_tier

| price_tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | 0.892 | 0.121 |   0.771 |     2.39  | -0.032 |         240 |        240 |      0.658 |      0.867 |
| large        | 0.835 | 0.156 |   0.679 |     1.985 |  0.018 |        1815 |       1815 |      0.585 |      0.761 |
| small        | 0.719 | 0.128 |   0.591 |     1.712 |  0.277 |        1380 |       1380 |      0.48  |      0.694 |

### By weights

| weights   |     H |     F |   delta |   d_prime |     c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|------:|------------:|-----------:|-----------:|-----------:|
| closed    | 0.84  | 0.135 |   0.705 |     2.096 | 0.053 |        2160 |       2160 |      0.606 |      0.795 |
| open      | 0.711 | 0.155 |   0.557 |     1.573 | 0.23  |        1275 |       1275 |      0.453 |      0.647 |

### By price_tier × tier

| price_tier   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | easy   | 0.988 | 0.088 |   0.9   |     3.41  | -0.38  |          80 |         80 |      0.825 |      0.975 |
| flagship     | hard   | 0.862 | 0.2   |   0.663 |     1.9   | -0.122 |          80 |         80 |      0.5   |      0.825 |
| flagship     | medium | 0.825 | 0.075 |   0.75  |     2.323 |  0.242 |          80 |         80 |      0.462 |      0.962 |
| large        | easy   | 0.96  | 0.083 |   0.878 |     3.129 | -0.181 |         605 |        605 |      0.83  |      0.924 |
| large        | hard   | 0.769 | 0.23  |   0.539 |     1.471 |  0.003 |         605 |        605 |      0.369 |      0.689 |
| large        | medium | 0.777 | 0.155 |   0.621 |     1.771 |  0.126 |         605 |        605 |      0.392 |      0.8   |
| small        | easy   | 0.913 | 0.046 |   0.867 |     3.032 |  0.162 |         460 |        460 |      0.837 |      0.9   |
| small        | hard   | 0.578 | 0.18  |   0.398 |     1.108 |  0.357 |         460 |        460 |      0.215 |      0.578 |
| small        | medium | 0.665 | 0.159 |   0.507 |     1.423 |  0.286 |         460 |        460 |      0.217 |      0.735 |

### By weights × tier

| weights   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | easy   | 0.99  | 0.068 |   0.922 |     3.797 | -0.413 |         720 |        720 |      0.875 |      0.964 |
| closed    | hard   | 0.76  | 0.217 |   0.543 |     1.486 |  0.039 |         720 |        720 |      0.353 |      0.714 |
| closed    | medium | 0.771 | 0.121 |   0.65  |     1.909 |  0.214 |         720 |        720 |      0.415 |      0.849 |
| open      | easy   | 0.864 | 0.068 |   0.795 |     2.574 |  0.194 |         425 |        425 |      0.749 |      0.842 |
| open      | hard   | 0.595 | 0.193 |   0.402 |     1.105 |  0.312 |         425 |        425 |      0.242 |      0.538 |
| open      | medium | 0.675 | 0.202 |   0.473 |     1.284 |  0.189 |         425 |        425 |      0.201 |      0.687 |

### Output volume

Spearman over models: threats per run vs H 0.48 (p 0.034), vs F 0.49 (p 0.027), vs d′ 0.15 (p 0.523).
Open-weight models with published active parameters (n = 10): Spearman(active params, d′) = 0.48 (p 0.160).

### Family excess: all models vs the original six (same balanced runs)

- all models: 0.110 [0.038, 0.200], p 0.001
- original six: 0.029 [-0.045, 0.125], p 0.200