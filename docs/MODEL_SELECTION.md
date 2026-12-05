# Model selection and bias controls

Decided 4 Dec 2026, before the specification freeze. Prices are OpenRouter list prices per million
tokens (input / output) on that date.

## What the design needs

| Need | Comes from | Consequence for model choice |
|---|---|---|
| Families are the unit of the shared-blind-spot test (H3) | Kim et al. (2025) find that errors are more correlated between models from the same developer and architecture | Use models from independent developers, with at least 2 models per developer |
| A within-family size contrast | RQ1/RQ3 ask whether bigger models see more and whether a family shares misses across sizes | Two tiers per developer, matched across developers |
| Differences must come from the model, not from when or how it was built | Model generations differ in capability | Contemporaneous releases; the same prompt and parameters for every model |
| Each observer must actually produce a threat model | A model that lists 6 threats is "blind" to most controls for a trivial reason, which inflates its misses and pollutes φ and the capture-recapture lists | A pre-stated competence screen that never looks at detection |
| No judge rates its own family | LLM judges tend to prefer their own family's output (self-preference bias) | Matchers come from developers not under test |

## Rules

1. **Developers:** OpenAI, Anthropic and Google, the three frontier developers whose models an SL5
   implementer is most likely to use. Each has a separate pre-training and post-training pipeline.
2. **Tiers matched by list price, since parameter counts are not published:**
   - *small* is the developer's cheapest general-purpose tier that passes rule 4;
   - *large* is the $1.5–2 in / $7.5–10 out "workhorse" tier.

   Premium flagships ($8–10 / $40–50) are excluded from the main grid. They would make the size
   contrast uneven across developers and cost about 5× more. See the Stage 2 option below.
3. **Contemporaneous:** all six observers were released between Sep and Nov 2026.
4. **Inclusion is on task competence only**, measured on pilot or screen runs:
   - valid JSON;
   - median ≥ 15 threats per run;
   - ≥ 90% of evidence quotes verbatim from the specification.

   Detection rates (H, F) are never used to choose models.

## Lineup

| Developer | Tier | Model | Released | $ in / out | Threats per run (pilot) | Status |
|---|---|---|---|---|---|---|
| OpenAI | small | openai/gpt-6-luna | 2026-09-22 | 0.10 / 0.50 | 29–31 | kept |
| OpenAI | large | openai/gpt-6.2-sol | 2026-11-17 | 2.00 / 10.00 | 46–57 | kept |
| Anthropic | small | anthropic/claude-haiku-5.5 | 2026-10-08 | 0.10 / 0.50 | 39–51 | kept |
| Anthropic | large | anthropic/claude-sonnet-5.5 | 2026-09-28 | 2.00 / 10.00 | 27–39 | kept |
| Google | small | google/gemini-3.8-flash | 2026-09-02 | 0.83 / 4.12 | 16–17 (screen) | **new** |
| Google | large | google/gemini-4-hydrogen | 2026-11-12 | 1.50 / 7.50 | 23–33 | kept |

**gemini-3.5-flash-lite is dropped.** It returned 5–6 threats in each of 4 pilot runs, so it fails
rule 4. Within Google's low-cost tier, gemini-3.8-flash is the newest Flash model and costs less
than gemini-3.5-flash ($1.50 / $9.00), so it was screened first and passed: 16 and 17 threats,
100% verbatim quotes, about $0.02 per run, served by Google.

Google has no small Gemini 4 model, so its small model is one generation behind its large model.
The paper reports this.

**Matchers:** deepseek/deepseek-v4.1-flash and qwen/qwen3.8-flash.
- Both come from developers not under test.
- Both are cheap and run with reasoning off.
- They share one instruction and the same rules for every observer, and they never see the
  specification, the variant, the observer or the evidence quote.

## Bias controls

| Risk | Control |
|---|---|
| **Circularity:** the planted flaws were written with an LLM's help | The author wrote the specification and controls from RAND / SL5 / incident sources. Claude reviewed drafts for calibration problems; this is disclosed in the LLM usage statement. Difficulty was calibrated on all six observers pooled, so no family was tuned for. |
| **Judge self-preference** | Matchers come from other developers. Disagreements are hand-labelled blind. A 60-item audit reports κ. |
| **Matcher leniency on topic** | The rules have "Does NOT count" clauses. A shared instruction excludes threats that treat the safeguard as present (added before the freeze, 4 Dec). |
| **Output volume confound:** more threats give more hits and more false alarms | Report threats per run for every model, and report H and F together (Δ, d′, c), not H alone. Sensitivity check: refit RQ3 without the lowest-volume model. |
| **Pilot data reused as test data** | Pilot runs use run numbers and seeds from 101 and a separate cache namespace. Main-grid runs are 1–10. Pilot outputs are never analysed with the grid. |
| **Model drift and provider routing** | Every run file records the model and provider that actually served it. `scripts/check_models.py` is re-run just before the grid, and the grid runs in one sitting. |
| **Sampling differences** | OpenAI and Anthropic models do not accept temperature on OpenRouter, so they run at the provider default; the others run at 1.0. Reasoning tokens are logged per run, because not all providers enforce the 4k cap. Both points are reported. |
| **Wording-dependent matching:** would fake a wording effect (H2) | Match rules name both vocabularies (original and paraphrase). The matcher never sees which wording a threat came from. |

## Stage 2 options (conference version)

- **A fourth family, recommended.** Candidate: Mistral, with mistralai/mistral-small-2603
  ($0.15 / $0.60) and mistralai/mistral-large-4-0 ($0.70 / $2.10).
  - Benefit: different-family pairs rise from 3 to 6, which tightens the H3 family-excess
    estimate.
  - Cost: about $2 extra on three specifications.
  - Screen both models with rule 4 first.
  - xAI is the alternative, but it has no current small tier.
- **A flagship check (optional).** Run 1 run per variant of one premium model per developer, to
  test whether the findings hold at the top tier. Treat it as an add-on, not part of H3.

## References for this choice

- Kim, Garg, Peng, Garg (2025). Correlated Errors in Large Language Models. ICML 2025. Already in
  the plan.
- Self-preference of LLM judges: Panickssery, Bowman, Feng (2024), "LLM Evaluators Recognize and
  Favor Their Own Generations" (NeurIPS 2024); Zheng et al. (2023), "Judging LLM-as-a-Judge"
  (NeurIPS 2023 Datasets and Benchmarks).
- Model similarity rising with capability: Goel et al. (2025), "Great Models Think Alike and this
  Undermines AI Oversight".

**Check every reference in this list against the original before citing it**, except Kim et al.,
which the plan already lists.
