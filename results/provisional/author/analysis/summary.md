# Results summary (auto-generated)

Single-prompt runs: 120; models: anthropic/claude-haiku-5.5, anthropic/claude-sonnet-5.5, google/gemini-3.8-flash, google/gemini-4-hydrogen, openai/gpt-6-luna, openai/gpt-6.2-sol

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.985 | 0.163 | 0.822 | [0.735, 0.895] | 3.128 |
| medium | 0.775 | 0.167 | 0.608 | [0.383, 0.792] | 1.719 |
| hard | 0.742 | 0.308 | 0.433 | [0.237, 0.628] | 1.147 |

H1a (Δ > 0): mean Δ = 0.621, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.388, p = 0.002

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.328 | 0.090 | 0.847 | 0.107 [0.000, 0.186] |
| medium | 0.355 | 0.134 | 0.750 | 0.178 [0.097, 0.233] |
| hard | 0.432 | 0.151 | 0.572 | 0.263 [0.116, 0.422] |
| all | 0.374 | 0.127 | 0.732 | 0.174 [0.117, 0.222] |

H2 (wording beyond seed noise): stat = 5.840, p = 0.000

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.619 (unadjusted 0.657)
- tier-adjusted φ, same_family: 0.483 (unadjusted 0.504)
- tier-adjusted φ, diff_family: 0.456 (unadjusted 0.473)
- family excess: 0.026 [-0.032, 0.103], H3 p = 0.193

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.881 | [0.810, 0.942] |
| 2 | same_family | 0.910 | [0.840, 0.967] |
| 2 | diff_family | 0.915 | [0.848, 0.972] |
| 3 | same_model | 0.899 | [0.832, 0.956] |
| 3 | same_family | 0.925 | [0.863, 0.978] |
| 3 | mixed | 0.935 | [0.878, 0.985] |
| 3 | diff_family | 0.943 | [0.890, 0.993] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 60.500 | [57.208, 80.562] | 60 | 59.000 | 1.000 |
| chapman_pairs | 54.859 | [50.614, 58.577] | 60 | 59.000 | 0.000 |
| loglinear_family | 63.960 | [58.000, 95.190] | 60 | 59.000 | 0.800 |
| loglinear_indep | 59.000 | [57.000, 60.001] | 60 | 59.000 | 0.800 |

## Holm-adjusted primary tests

- H2: 0.001
- H1b_tier_trend: 0.004
- H3: 0.193

## Baselines

- best_single_model: anthropic/claude-sonnet-5.5
- best_single_model_one_run_coverage: 0.9533333333333334
- mean_single_run_coverage: 0.8338888888888889
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 0.9333333333333333
- n_planted_items: 60
- stride_vs_single: {'stride': {'H': 0.7888888888888889, 'F': 0.3055555555555556, 'delta': 0.4833333333333333}, 'single_same_variants': {'H': 0.8411111111111111, 'F': 0.2, 'delta': 0.6411111111111112}}

Planted flaws never found, by category: {}
