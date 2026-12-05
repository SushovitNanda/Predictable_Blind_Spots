# Results summary (auto-generated)

Single-prompt runs: 157; models: amazon/ergo-1.0, anthropic/claude-haiku-5.5, anthropic/claude-opus-5.5, anthropic/claude-sonnet-5.5, baidu/ernie-5.5-flash-preview:free, cohere/command-a-plus, google/gemini-3.8-flash, google/gemini-4-hydrogen, minimax/minimax-m4, mistralai/mistral-large-4-0, mistralai/mistral-small-2603, moonshotai/kimi-k3.1-pro, nvidia/nemotron-3-ultra-550b-a55b:free, nvidia/nemotron-3.5-lightning:free, openai/gpt-6-luna, openai/gpt-6.2-astra, openai/gpt-6.2-sol, x-ai/grok-4.7, z-ai/glm-5.3-flash, z-ai/glm-5.4

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.908 | 0.076 | 0.832 | [0.787, 0.869] | 2.753 |
| medium | 0.696 | 0.157 | 0.539 | [0.278, 0.751] | 1.517 |
| hard | 0.613 | 0.203 | 0.410 | [0.271, 0.534] | 1.117 |

H1a (Δ > 0): mean Δ = 0.594, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.421, p = 0.001

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.314 | 0.110 | 0.857 | 0.129 [0.000, 0.219] |
| medium | 0.396 | 0.090 | 0.706 | 0.128 [0.000, 0.252] |
| hard | 0.478 | 0.000 | 0.499 | 0.000 [0.000, 0.406] |
| all | 0.402 | 0.070 | 0.703 | 0.100 [0.000, 0.219] |

H2 (wording beyond seed noise): stat = 5.500, p = 0.261

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.545 (unadjusted 0.582)
- tier-adjusted φ, same_family: 0.394 (unadjusted 0.425)
- tier-adjusted φ, diff_family: 0.338 (unadjusted 0.389)
- family excess: 0.055 [-0.011, 0.121], H3 p = 0.071

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.810 | [0.734, 0.872] |
| 2 | diff_family | 0.871 | [0.798, 0.934] |
| 2 | same_family | 0.872 | [0.793, 0.937] |
| 3 | same_family | 0.905 | [0.832, 0.964] |
| 3 | mixed | 0.907 | [0.840, 0.963] |
| 3 | diff_family | 0.912 | [0.845, 0.970] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 59.880 | [59.188, 67.042] | 60 | 59.500 | 1.000 |
| chapman_pairs | 55.131 | [50.897, 58.697] | 60 | 59.500 | 0.000 |
| loglinear_family | 60.459 | [58.500, 62.943] | 60 | 59.500 | 0.500 |
| loglinear_indep | 59.500 | [58.500, 60.000] | 60 | 59.500 | 0.500 |

## Holm-adjusted primary tests

- H1b_tier_trend: 0.003
- H3: 0.142
- H2: 0.261

## Baselines

- best_single_model: anthropic/claude-opus-5.5
- best_single_model_one_run_coverage: 0.925
- mean_single_run_coverage: 0.7388535031847133
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 0.9666666666666667
- n_planted_items: 60

Planted flaws never found, by category: {}


## Model comparisons (descriptive, cluster-bootstrap CIs over controls)

### Per model

| family    | price_tier   | weights   | model                                  |     H |     F |   delta |   delta_lo |   delta_hi |   d_prime |      c |   threats_per_run |
|:----------|:-------------|:----------|:---------------------------------------|------:|------:|--------:|-----------:|-----------:|----------:|-------:|------------------:|
| amazon    | large        | open      | amazon/ergo-1.0                        | 0.789 | 0.056 |   0.733 |      0.622 |      0.822 |     2.343 |  0.38  |            31.167 |
| anthropic | flagship     | closed    | anthropic/claude-opus-5.5              | 0.925 | 0.25  |   0.675 |      0.541 |      0.8   |     2.083 | -0.374 |            28.625 |
| anthropic | large        | closed    | anthropic/claude-sonnet-5.5            | 0.892 | 0.125 |   0.767 |      0.658 |      0.867 |     2.354 | -0.041 |            26.625 |
| anthropic | small        | closed    | anthropic/claude-haiku-5.5             | 0.842 | 0.183 |   0.658 |      0.542 |      0.775 |     1.883 | -0.048 |            41     |
| baidu     | small        | open      | baidu/ernie-5.5-flash-preview:free     | 0.867 | 0.175 |   0.692 |      0.533 |      0.833 |     2.021 | -0.086 |            39.375 |
| cohere    | large        | open      | cohere/command-a-plus                  | 0.358 | 0.117 |   0.242 |      0.092 |      0.375 |     0.816 |  0.768 |            21.5   |
| google    | large        | closed    | google/gemini-4-hydrogen               | 0.875 | 0.083 |   0.792 |      0.683 |      0.892 |     2.496 |  0.113 |            24.125 |
| google    | small        | closed    | google/gemini-3.8-flash                | 0.733 | 0.058 |   0.675 |      0.558 |      0.783 |     2.155 |  0.461 |            14.75  |
| minimax   | large        | open      | minimax/minimax-m4                     | 0.817 | 0.233 |   0.583 |      0.45  |      0.708 |     1.614 | -0.086 |            55.75  |
| mistral   | large        | open      | mistralai/mistral-large-4-0            | 0.819 | 0.2   |   0.619 |      0.476 |      0.761 |     1.732 | -0.034 |            31.143 |
| mistral   | small        | open      | mistralai/mistral-small-2603           | 0.433 | 0.142 |   0.292 |      0.133 |      0.433 |     0.893 |  0.613 |            20.625 |
| moonshot  | large        | open      | moonshotai/kimi-k3.1-pro               | 0.833 | 0.142 |   0.692 |      0.592 |      0.792 |     2.016 |  0.052 |            34     |
| nvidia    | large        | open      | nvidia/nemotron-3-ultra-550b-a55b:free | 0.733 | 0.175 |   0.558 |      0.433 |      0.675 |     1.541 |  0.154 |            33.125 |
| nvidia    | small        | open      | nvidia/nemotron-3.5-lightning:free     | 0.3   | 0.083 |   0.217 |      0.108 |      0.333 |     0.841 |  0.94  |            12.75  |
| openai    | flagship     | closed    | openai/gpt-6.2-astra                   | 0.758 | 0.008 |   0.75  |      0.642 |      0.85  |     2.939 |  0.775 |            32.625 |
| openai    | large        | closed    | openai/gpt-6.2-sol                     | 0.775 | 0.108 |   0.667 |      0.55  |      0.775 |     1.966 |  0.235 |            54     |
| openai    | small        | closed    | openai/gpt-6-luna                      | 0.667 | 0.092 |   0.575 |      0.433 |      0.717 |     1.737 |  0.442 |            27.5   |
| xai       | large        | closed    | x-ai/grok-4.7                          | 0.833 | 0.275 |   0.558 |      0.425 |      0.675 |     1.549 | -0.182 |            68.625 |
| zai       | large        | open      | z-ai/glm-5.4                           | 0.775 | 0.2   |   0.575 |      0.467 |      0.667 |     1.581 |  0.042 |            24.75  |
| zai       | small        | open      | z-ai/glm-5.3-flash                     | 0.775 | 0.183 |   0.592 |      0.425 |      0.742 |     1.641 |  0.073 |            28.5   |

### By developer

| family    |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| amazon    | 0.789 | 0.056 |   0.733 |     2.343 |  0.38  |          90 |         90 |      0.622 |      0.822 |
| anthropic | 0.886 | 0.186 |   0.7   |     2.09  | -0.156 |         360 |        360 |      0.592 |      0.797 |
| baidu     | 0.867 | 0.175 |   0.692 |     2.021 | -0.086 |         120 |        120 |      0.533 |      0.833 |
| cohere    | 0.358 | 0.117 |   0.242 |     0.816 |  0.768 |         120 |        120 |      0.092 |      0.375 |
| google    | 0.804 | 0.071 |   0.733 |     2.309 |  0.302 |         240 |        240 |      0.629 |      0.825 |
| minimax   | 0.817 | 0.233 |   0.583 |     1.614 | -0.086 |         120 |        120 |      0.45  |      0.708 |
| mistral   | 0.613 | 0.169 |   0.444 |     1.239 |  0.333 |         225 |        225 |      0.317 |      0.559 |
| moonshot  | 0.833 | 0.142 |   0.692 |     2.016 |  0.052 |         120 |        120 |      0.592 |      0.792 |
| nvidia    | 0.517 | 0.129 |   0.388 |     1.165 |  0.541 |         240 |        240 |      0.271 |      0.496 |
| openai    | 0.733 | 0.069 |   0.664 |     2.092 |  0.425 |         360 |        360 |      0.561 |      0.753 |
| xai       | 0.833 | 0.275 |   0.558 |     1.549 | -0.182 |         120 |        120 |      0.425 |      0.675 |
| zai       | 0.775 | 0.192 |   0.583 |     1.619 |  0.058 |         240 |        240 |      0.458 |      0.692 |

### By price_tier

| price_tier   |     H |     F |   delta |   d_prime |     c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|------:|------:|--------:|----------:|------:|------------:|-----------:|-----------:|-----------:|
| flagship     | 0.842 | 0.129 |   0.712 |     2.119 | 0.064 |         240 |        240 |      0.608 |      0.804 |
| large        | 0.772 | 0.158 |   0.614 |     1.747 | 0.13  |        1275 |       1275 |      0.516 |      0.699 |
| small        | 0.66  | 0.131 |   0.529 |     1.53  | 0.355 |         840 |        840 |      0.418 |      0.629 |

### By weights

| weights   |     H |     F |   delta |   d_prime |     c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|------:|------:|--------:|----------:|------:|------------:|-----------:|-----------:|-----------:|
| closed    | 0.811 | 0.131 |   0.68  |     1.999 | 0.118 |        1080 |       1080 |      0.583 |      0.767 |
| open      | 0.678 | 0.157 |   0.521 |     1.467 | 0.273 |        1275 |       1275 |      0.416 |      0.611 |

### By price_tier × tier

| price_tier   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:-------------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| flagship     | easy   | 0.95  | 0.062 |   0.888 |     3.085 | -0.051 |          80 |         80 |      0.837 |      0.95  |
| flagship     | hard   | 0.825 | 0.25  |   0.575 |     1.584 | -0.127 |          80 |         80 |      0.4   |      0.75  |
| flagship     | medium | 0.75  | 0.075 |   0.675 |     2.068 |  0.369 |          80 |         80 |      0.438 |      0.862 |
| large        | easy   | 0.941 | 0.092 |   0.849 |     2.88  | -0.116 |         425 |        425 |      0.805 |      0.892 |
| large        | hard   | 0.642 | 0.221 |   0.421 |     1.13  |  0.201 |         425 |        425 |      0.283 |      0.543 |
| large        | medium | 0.732 | 0.16  |   0.572 |     1.608 |  0.187 |         425 |        425 |      0.324 |      0.769 |
| small        | easy   | 0.846 | 0.057 |   0.789 |     2.582 |  0.275 |         280 |        280 |      0.736 |      0.846 |
| small        | hard   | 0.507 | 0.161 |   0.346 |     1.004 |  0.484 |         280 |        280 |      0.189 |      0.496 |
| small        | medium | 0.625 | 0.175 |   0.45  |     1.248 |  0.306 |         280 |        280 |      0.154 |      0.689 |

### By weights × tier

| weights   | tier   |     H |     F |   delta |   d_prime |      c |   n_removed |   n_intact |   delta_lo |   delta_hi |
|:----------|:-------|------:|------:|--------:|----------:|-------:|------------:|-----------:|-----------:|-----------:|
| closed    | easy   | 0.975 | 0.072 |   0.903 |     3.389 | -0.244 |         360 |        360 |      0.856 |      0.944 |
| closed    | hard   | 0.719 | 0.214 |   0.506 |     1.37  |  0.105 |         360 |        360 |      0.353 |      0.647 |
| closed    | medium | 0.739 | 0.108 |   0.631 |     1.868 |  0.296 |         360 |        360 |      0.397 |      0.836 |
| open      | easy   | 0.852 | 0.08  |   0.772 |     2.439 |  0.179 |         425 |        425 |      0.713 |      0.831 |
| open      | hard   | 0.522 | 0.193 |   0.329 |     0.92  |  0.404 |         425 |        425 |      0.197 |      0.448 |
| open      | medium | 0.659 | 0.198 |   0.461 |     1.256 |  0.22  |         425 |        425 |      0.174 |      0.685 |

### Output volume

Spearman over models: threats per run vs H 0.45 (p 0.047), vs F 0.43 (p 0.056), vs d′ 0.11 (p 0.636).
Open-weight models with published active parameters (n = 5): Spearman(active params, d′) = 0.36 (p 0.553).

### Family excess: all models vs the original six (same balanced runs)

- all models: 0.055 [-0.011, 0.121], p 0.071
- original six: 0.014 [-0.042, 0.087], p 0.294