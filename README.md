# Predictable Blind Spots

**AI threat modellers miss the same flaws, and cheap models can forecast which.**
A control-ablation audit of 20 LLMs from 12 developers on an SL5-style AI facility.

This repository holds the code, data and results of a study made for the Apart Research × SL5 sprint
(Track 2, Threat Modelling, December 2026). All code was written for this project.

> **Private until review.** Do not make the repository public, and do not publish a preprint or an anonymised
> copy, until the sprint's infohazard review has cleared.

## The study in one paragraph

A fictional specification of a facility that holds frontier model weights contains **30 security controls**. In
each of four variants, 15 controls are in place and 15 are removed (counterbalanced), and two of the variants use a
neutral paraphrase. Each LLM is asked for a threat model; two blind matcher models map every reported threat to
the controls. Because every control is seen in both states, the design gives each model's detection rate ($H$),
false-alarm rate ($F$), run-to-run and wording noise, and the dependence between models on flaws whose true
number is known.

## Main results

All 20 models, two runs per variant (157 runs, 8,032 threats), final labels unless stated.

| Finding | Result |
|---|---|
| Models track the controls, less so for subtle flaws | Removing a control raises reporting by 0.85 (easy) vs 0.48 (hard flaws); Holm $p$ = 0.008 |
| Intact controls are also reported as weak | 0.15 per run (literal reading of the rules) to 0.33 (lenient rule) |
| Wording matters beyond run-to-run noise | Six models × five runs: $p$ < 0.001; one neutral paraphrase cut a flaw's detection from 0.80 to 0.38 |
| Different models miss the same flaws | Tier-adjusted $\phi$ = 0.36 between developers; requiring half of 20 models to agree loses 10% of flaws |
| Size and closed weights improve reading, not where the blind spots are | Hard-flaw margin 0.38 (small) → 0.66 (flagship); yet each developer's misses are forecast by the others at AUC 0.79–0.98 |
| The blind spots can be forecast (exploratory) | 11 open-weight models forecast 9 closed-weight models' misses at AUC 0.94 (difficulty alone: 0.66); 0.95 on 84 held-out runs; 0.88 for three new models in a test frozen before they were run |

![Forecasting blind spots](results/report_assets/figures/fig_forecast.png)

![Families and sizes](results/report_assets/figures/fig_families.png)

**Status of the analyses.** H1b, H2 and H3 were planned before the main runs (`prereg/`). The extension from six
to 20 models was declared exploratory before its first run. The forecast, held-out, prospective and family/size
analyses were added after the main results and are exploratory; the prospective forecast was frozen in
`prereg/PROSPECTIVE_forecast.json` before its target models were run.

## Labels: how matcher disagreements were resolved

The two matchers agreed on 83.6% of threats. The other 1,318 were labelled by the sole author, then labelled again
by an AI reviewer (Claude Fable 5.2, not an observer or matcher in the study) that read each match rule literally,
without seeing the author's label. Where the two differed, the reviewer's label was kept (698 of 1,318, 53%). The
final labels of those items are therefore AI labels, not human annotation, and there is no second human annotator.
Every analysis is therefore reported under **four label rules**:

| Rule | Name in code and files | Disagreements resolved by |
|---|---|---|
| Final | `error` | the reviewed labels |
| Author | `author` | the author's labels before the review |
| Strict | `intersection` | a match only if both matchers agree |
| Lenient | `union` | a match if either matcher says so |

The reviewer's inputs and outputs are in `audit/sl5_facility/review/`.

## Repository layout

```
config/            observer and matcher models, sampling parameters, spending guard, model metadata
specs/sl5_facility/  facility text (original and paraphrase), the 30 controls with match rules, built variants
prereg/            analysis plan, frozen file hashes, model-extension declaration, prospective forecast
src/blindspots/    library: OpenRouter client, variants, observers, matcher, capture tables, measures, estimators
scripts/           command-line entry points (below)
tests/             unit tests, no API calls
runs/              model outputs
  sl5_facility/      six original models: runs 1-5 and the STRIDE prompt (raw/ and matched/)
  extension/         the 14 added models, with inclusion.json (screening result per model)
  all_models/        the 20-model data set assembled from the two above, and the capture tables
  prospective/       the four models of the prospective test
  pilot/, screen/    difficulty-calibration pilots and the replacement-model screen
audit/sl5_facility/  disagreement queue and key, audit samples, third-matcher labels, AI review
results/
  all_models/        20-model analyses per label rule (runs 1-2 and runs 1-5), forecast/, family_size/
  sl5_facility/      six original models, five runs per variant
  provisional/       six-model analyses under the author, strict and lenient rules
  extension/, pilot/, simulation_study/, adaptive/, power_h3.csv
  report_assets/figures/  summary figures
```

## Setup

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e "blind-spots[test]"     # Windows; use .venv/bin/python elsewhere
cd blind-spots
../.venv/Scripts/python.exe -m pytest -q                            # 9 tests, no API calls
```

The OpenRouter key is read from `../.env` (`OpenRouter_API_KEY=...`) or from the environment variable
`OPENROUTER_API_KEY`. It is only needed to run models again.

## Reproduce every result (no API calls)

```bash
bash scripts/rebuild_results.sh          # about 15 minutes; set PY=... if your Python is elsewhere
```

This rebuilds the capture tables from the stored matcher outputs and labels, and re-runs all analyses and
figures. Single steps:

| Script | Output |
|---|---|
| `build_all_models.py capture --policy {error,intersection,union}` | `runs/all_models/sl5_facility/capture_*.csv` |
| `analyze_all_models.py --policy error --max-run {2,5}` | `results/all_models/<rule>[_runs1-5]/` |
| `build_capture.py` and `analyze.py --spec sl5_facility` | `results/sl5_facility/` |
| `audit.py score --name sample_audit` | matcher error rates and κ |
| `build_report_assets.py` | `results/report_assets/figures/` |
| `blindspot_forecast.py`, `forecast_holdout.py` | `results/all_models/forecast/` |
| `run_prospective.py evaluate` | `results/all_models/forecast/prospective.json` |
| `family_size_analysis.py` | `results/all_models/family_size/`, `fig_families.png` |
| `simulation_study.py`, `power_h3.py` | estimator simulation, power of the H3 test |

## Run models again (costs API credit)

```bash
python scripts/check_models.py                                   # model ids, prices, parameters, credit
python scripts/build_specs.py                                    # validate the spec and build the variants
python scripts/run_grid.py --runs 1-5 --max-spend 12             # six original models
python scripts/run_grid.py --prompt stride --variants X1 Y1 --runs 1 --max-spend 2
python scripts/run_extension.py screen --max-spend 1.5           # 14 added models: screen, then full runs
python scripts/run_extension.py full --max-spend 4
python scripts/match_reports.py --max-spend 2                    # both blind matchers
python scripts/build_all_models.py assemble                      # build runs/all_models/
```

Every call is cached on disk and checked against a spending guard (`--max-spend`). `make_label_sheets.py`,
`import_manual_tasks.py` and `apply_review.py` produce and import the labelling sheets. Tools for later stages:
`new_spec.py` (scaffold a new specification), `real_system.py` (check against a real system's threat list),
`estimate_generic.py` and `adaptive.py`.

## The specification

`specs/sl5_facility/` was frozen on 4 December 2026; its hashes are in `prereg/FROZEN_sl5_facility.json`, and
none of the frozen files may be edited. Claude (Anthropic) wrote a first scaffold so that the pipeline could be
tested; the author then revised the facility text, the paraphrase and all 30 controls in two passes from the SL5
standard, RAND RR-A2849-1, NIST SP 800-53 Rev. 5 and documented incident patterns. Difficulty was calibrated in
three pilot passes on six models pooled, never per developer (`results/pilot/`). The variants and `truth.csv` are
built by `scripts/build_specs.py`.

## AI tools used

Claude (Anthropic), through Claude Code, wrote the pipeline and analysis code under the author's direction, ran the
experiments and analyses, and proposed the exploratory forecast analyses after the main results were known. The
labelling provenance is described above.

## License

MIT (see `LICENSE`).
