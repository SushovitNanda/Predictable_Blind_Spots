# Feasibility smoke test, 4 Dec 2026

Re-run with `python scripts/smoke_e2e.py --max-spend 2.5`. Outputs are in `runs/smoke/` and
`results/smoke/`, both git-ignored and never mixed with study data.

## What was run

- **Models.** All 8 models (6 observers, 2 matchers) answered a tiny call
  (`scripts/smoke_models.py`) with valid JSON.
- **Observer runs.** 32 single-prompt runs on the draft `sl5_facility` specification: 6 models ×
  4 variants × run 1, plus run 2 for gpt-6-luna and claude-haiku-5.5. Also 2 STRIDE runs.
- **Matching.** 34 reports with 1,040 threats were matched blind by both matchers.
- **Capture and analysis.** The capture table was built (disagreements resolved by union) and the
  full RQ1–RQ4 analysis and figures ran without errors (`results/smoke/analysis/`).
- **Spend.** $1.69 logged in total, including the problems below. Credit left: $4.24 of $10.

## Pipeline status: works end to end

| Check | Result |
|---|---|
| Model IDs and prices | All 8 found on OpenRouter; prices are in `scripts/check_models.py` output |
| JSON output from observers | 33/34 parsed on the first attempt; 1 truncated (see below) and recovered on retry |
| Evidence quotes copied verbatim from the spec | 99.5–100% |
| Threats per run | sol ≈ 47, haiku ≈ 35, luna ≈ 31, sonnet ≈ 30, hydrogen ≈ 26, **flash-lite ≈ 7** |
| Matcher agreement (two blind matchers, per threat) | 83% (176 of 1,040 threats disagree) |
| Analysis code on simulated data (A9) | All checks pass: Chapman ratio 0.712 vs 0.714 predicted; H2 type-I 0.025–0.05; tier-adjusted φ ≈ 0.005 vs unadjusted 0.26; family-aware estimator unbiased with 80–100% coverage |
| Unit tests | 9/9 pass |

## Cost per run (measured) and projections

| Model | $/run | Output tokens | Reasoning tokens | Seconds |
|---|---|---|---|---|
| claude-sonnet-5.5 | 0.158* | 11.1k | 4.1k (up to 7.5k) | 75 |
| gemini-4-hydrogen | 0.102 | 13.2k | 9.4k (up to 11.3k) | 87 |
| gpt-6.2-sol | 0.057 | 5.2k | 0.1k | 88 |
| claude-haiku-5.5 | 0.008 | 12.5k | 5.7k | 50 |
| gemini-3.5-flash-lite | 0.008 | 2.9k | 2.0k | 9 |
| gpt-6-luna | 0.002 | 4.5k | 1.4k | 30 |

\* Includes one truncated attempt that was retried. About $0.10 per run without the retry.

- **Main grid (120 runs):** ≈ $6.7.
- **STRIDE (12 runs):** ≈ $0.7.
- **Matching:** ≈ $0.002 per report, so ≈ $0.25 for the grid.
- **Pilot:** ≈ $0.02 per pass.
- **Sprint total:** ≈ $8, inside the plan's $8–15.
- **Stage 2 (3 specs):** ≈ $20, plus pilots and matching ≈ $25.
- **Wall clock:** about 30–45 min for 120 runs with 6 parallel workers.

## Problems found and fixed

1. **Matchers produced no answer.** With `reasoning: effort low/minimal`, both deepseek-v4.1-flash
   and qwen3.8-flash spent the whole token budget on reasoning and returned empty output. Fixed with
   `reasoning: {enabled: false}` in `config/models.yaml`: about 3 s and under $0.001 per batch,
   valid JSON from both.
2. **Output truncation.** claude-sonnet-5.5 hit the 16k output cap once and its JSON was cut off.
   Raised `max_tokens` to 32k; only tokens actually used are billed.
3. **The reasoning cap is not enforced** by every provider. Sonnet used up to 7.5k and Hydrogen up
   to 11.3k reasoning tokens, against a requested 4k. Actual reasoning tokens are logged per run;
   report them instead of claiming a hard cap. The pre-registration text is updated.
4. **Temperature unavailable.** The OpenAI and Anthropic models do not accept temperature on
   OpenRouter, and Anthropic also does not accept seed. Their runs use the provider default; this
   is stated in the pre-registration.

## Scientific feasibility: the draft specification is NOT usable as is

Pooled over models, from the pilot-style table:

| Tier | H (removed) | F (intact) | Target H |
|---|---|---|---|
| easy | 0.97 | 0.61 | 0.8 |
| medium | 0.90 | 0.48 | 0.5 |
| hard | 0.90 | **0.84** | 0.2 |

1. **Flaws are too easy.** Five of six models detect nearly every removed control at every tier.
   Only gemini-3.5-flash-lite (H = 0.75 / 0.20 / 0.35) is near the target.
2. **False alarms are far too high**, especially on hard controls. Inspection shows two causes.
   - **The dependency facts are themselves weaknesses.** Hard-tier controls depend on fixed facts
     (the loading-bay corridor straight into the enclave hall, firewall administration from the
     black zone, the cloud-hosted SSO, refurbished replacements). Each reads as a weakness on its
     own, so models flag it in both states.
   - **Match rules are matched on topic.** A threat about "the service corridor as an entry path"
     matched C17 even though C17 requires missing badge readers or alarms.
3. **Implications for the rewrite** (A2/A3, then the pilot A10):
   - Make the dependency facts innocuous on their own.
   - Remove tell-tale justifications from removed-state sentences ("to ease equipment movement",
     "to keep the team small").
   - Make medium and hard weaknesses need real inference.
   - Add "Does NOT count if the threat only ..." clauses to every match rule.
   - Use the pilot on a cheap and a strong model, not one cheap model alone, because the cheap
     models behave very differently here.
4. **gemini-3.5-flash-lite** returns about 7 threats per run. That is a real property of the
   model, but it will dominate the "small model" comparisons. Decide before freezing whether to keep
   it (as planned) or swap it for google/gemini-3.5-flash (≈ $1.5/$9 per M tokens). Either way,
   record the decision in the pre-registration.
5. **Hand-labelling load.** At 17% disagreement, the main grid (about 4,000 threats) gives about
   650–700 disagreements, or 4–5 h at about 25 s each. Tighter match rules should cut this.

With one or two runs, the RQ2 and RQ3 estimates here are degenerate, so they are not reported as
findings. The code paths ran on real data and are validated on simulated data.
