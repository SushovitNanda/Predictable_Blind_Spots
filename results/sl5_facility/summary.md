# Results summary (auto-generated)

Single-prompt runs: 120; models: anthropic/claude-haiku-5.5, anthropic/claude-sonnet-5.5, google/gemini-3.8-flash, google/gemini-4-hydrogen, openai/gpt-6-luna, openai/gpt-6.2-sol

## RQ1 — evidence tracking

| tier | H | F | Δ | 95% CI | d′ |
|---|---|---|---|---|---|
| easy | 0.990 | 0.057 | 0.933 | [0.892, 0.968] | 3.874 |
| medium | 0.763 | 0.110 | 0.653 | [0.407, 0.848] | 1.939 |
| hard | 0.742 | 0.215 | 0.527 | [0.340, 0.700] | 1.435 |

H1a (Δ > 0): mean Δ = 0.704, p = 0.000
H1b (tier trend): Δ_easy − Δ_hard = 0.407, p = 0.001

## RQ2 — noise budget (RMS, probability units)

| tier | seed | wording | control | wording/control [95% CI] |
|---|---|---|---|---|
| easy | 0.235 | 0.018 | 0.937 | 0.019 [0.000, 0.096] |
| medium | 0.314 | 0.147 | 0.783 | 0.188 [0.108, 0.256] |
| hard | 0.396 | 0.181 | 0.652 | 0.277 [0.142, 0.416] |
| all | 0.321 | 0.135 | 0.799 | 0.169 [0.113, 0.214] |

H2 (wording beyond seed noise): stat = 6.560, p = 0.000

## RQ3 — shared blind spots

- tier-adjusted φ, same_model: 0.672 (unadjusted 0.721)
- tier-adjusted φ, same_family: 0.543 (unadjusted 0.585)
- tier-adjusted φ, diff_family: 0.514 (unadjusted 0.539)
- family excess: 0.029 [-0.045, 0.125], H3 p = 0.200

Union coverage of planted flaws (all tiers):

| runs | combination | coverage | 95% CI |
|---|---|---|---|
| 2 | same_model | 0.871 | [0.796, 0.935] |
| 2 | same_family | 0.898 | [0.819, 0.962] |
| 2 | diff_family | 0.905 | [0.829, 0.969] |
| 3 | same_model | 0.887 | [0.816, 0.947] |
| 3 | same_family | 0.912 | [0.841, 0.970] |
| 3 | mixed | 0.924 | [0.856, 0.981] |
| 3 | diff_family | 0.932 | [0.867, 0.992] |

## RQ4 — completeness estimates (median over run indices)

| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |
|---|---|---|---|---|---|
| chao_bc | 59.625 | [54.237, 66.381] | 60 | 58.000 | 1.000 |
| chapman_pairs | 54.141 | [49.623, 58.393] | 60 | 58.000 | 0.000 |
| loglinear_family | 65.182 | [55.572, 142.834] | 60 | 58.000 | 1.000 |
| loglinear_indep | 58.000 | [54.000, 60.001] | 60 | 58.000 | 1.000 |

## Holm-adjusted primary tests

- H2: 0.001
- H1b_tier_trend: 0.002
- H3: 0.200

## Baselines

- best_single_model: anthropic/claude-sonnet-5.5
- best_single_model_one_run_coverage: 0.9366666666666668
- mean_single_run_coverage: 0.8316666666666668
- union_all_runs_coverage: 1.0
- found_by_ge3_models_share: 0.9166666666666666
- n_planted_items: 60
- stride_vs_single: {'stride': {'H': 0.7777777777777778, 'F': 0.2, 'delta': 0.5777777777777777}, 'single_same_variants': {'H': 0.8388888888888889, 'F': 0.12777777777777777, 'delta': 0.7111111111111111}}

Planted flaws never found, by category: {}
