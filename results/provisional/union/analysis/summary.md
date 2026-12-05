# Results summary (auto-generated)

Single-prompt runs: 120; models: anthropic/claude-haiku-5.5, anthropic/claude-sonnet-5.5, google/gemini-3.8-flash, google/gemini-4-hydrogen, openai/gpt-6-luna, openai/gpt-6.2-sol

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.993 | 0.220 | 0.773 | [0.665, 0.870] | 3.204 |
| medium | 0.808 | 0.218 | 0.590 | [0.382, 0.750] | 1.646 |
| hard | 0.797 | 0.438 | 0.358 | [0.188, 0.523] | 0.983 |

H1a (Δ > 0): mean Δ = 0.574, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.415, p = 0.001

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.332 | 0.118 | 0.815 | 0.145 [0.027, 0.238] |
| medium | 0.381 | 0.154 | 0.725 | 0.212 [0.157, 0.257] |
| hard | 0.424 | 0.138 | 0.504 | 0.273 [0.046, 0.436] |
| all | 0.381 | 0.137 | 0.694 | 0.198 [0.142, 0.252] |

H2 (wording beyond seed noise): stat = 6.800, p = 0.000

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.639 (unadjusted 0.666)
- tier-adjusted φ, same_family: 0.475 (unadjusted 0.492)
- tier-adjusted φ, diff_family: 0.468 (unadjusted 0.463)
- family excess: 0.007 [-0.049, 0.081], H3 p = 0.378

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.905 | [0.842, 0.957] |
| 2 | same_family | 0.932 | [0.872, 0.980] |
| 2 | diff_family | 0.936 | [0.879, 0.982] |
| 3 | same_model | 0.919 | [0.861, 0.967] |
| 3 | same_family | 0.944 | [0.891, 0.987] |
| 3 | mixed | 0.954 | [0.910, 0.992] |
| 3 | diff_family | 0.962 | [0.921, 0.997] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 60.000 | [60.000, 61.000] | 60 | 60.000 | 1.000 |
| chapman_pairs | 56.175 | [52.873, 59.413] | 60 | 60.000 | 0.000 |
| loglinear_family | 65.521 | [60.000, 116.298] | 60 | 60.000 | 0.400 |
| loglinear_indep | 60.000 | [60.000, 60.001] | 60 | 60.000 | 0.400 |

## Holm-adjusted primary tests

- H2: 0.001
- H1b_tier_trend: 0.001
- H3: 0.378

## Baselines

- best_single_model: anthropic/claude-sonnet-5.5
- best_single_model_one_run_coverage: 0.9666666666666666
- mean_single_run_coverage: 0.8661111111111113
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 0.9666666666666667
- n_planted_items: 60
- stride_vs_single: {'stride': {'H': 0.8111111111111111, 'F': 0.3888888888888889, 'delta': 0.4222222222222222}, 'single_same_variants': {'H': 0.8655555555555555, 'F': 0.27111111111111114, 'delta': 0.5944444444444443}}

Planted flaws never found, by category: {}
