# Runbook: sprint first, then the conference version

`PY=../.venv/Scripts/python.exe`, run from `blind-spots/`. Task IDs refer to §10 of the plan.
Every script that calls the API takes `--max-spend` (a hard USD cap per process). Results are
cached, so re-running a script never pays twice for a finished run.

> **Before the sprint:** the OpenRouter key in `../.env` **expires on 2026-12-10**, according to
> the key metadata. Top up the credit, and make sure the key, or a new one, lasts through Stage 2.

## Stage 1: the sprint (one specification)

| # | Task | Command / action | Who | Effort (hands-on) | Wall clock |
|---|---|---|---|---|---|
| 1 | A1 Read SL5 controls, architecture pages and RAND's attack-vector table | standard.sl5.org; RAND RR-A2849-1 | you | 2–3 h | |
| 2 | A2–A3 **Review and rewrite** the facility spec and the 30 controls; fill SL5, NIST and RAND tags; set `verified: true`. The smoke test showed the draft is too easy and its hard-tier facts cause false alarms; see `docs/SMOKE_TEST.md` | edit `specs/sl5_facility/*` | you | 5–7 h | |
| 3 | A4 Build the variants and diff-check them | `$PY scripts/build_specs.py` | script | 1 min | |
| 4 | A9 Check the analysis code on simulated data | `$PY scripts/simulation_checks.py` (already passing) | script | — | 1 min |
| 5 | A10 Pilot, then adjust subtlety (at most 2 passes). All six observers on X1 and Y1 (every control in both states); pilot runs use run numbers 101+ and their own cache | `$PY scripts/pilot.py --model all --variant X1 Y1 --runs 2 --tag pass2 --max-spend 2` | script + you | 1.5 h | 5 min/pass, ≈ $1.3 |
| 6 | A11 Freeze and pre-register | `$PY scripts/freeze_prereg.py`, then `git commit` | you | 30 min | |
| 7 | A12 Main grid (120 runs) and STRIDE (12 runs) | `$PY scripts/run_grid.py --runs 1-5 --max-spend 9`, then `--prompt stride --variants X1 Y1 --runs 1 --max-spend 1.5` | script | — | ≈ 30–45 min, ≈ $6.4 + $0.7 (measured in pilot pass 3: ≈ $0.053 per run) |
| 8 | A13 Match and hand-label disagreements | `$PY scripts/match_reports.py --max-spend 1`; fill `audit/sl5_facility/disagreements_to_label.csv`; `$PY scripts/build_capture.py` | script + you | 4–5 h (≈ 650–700 disagreements at the smoke-test rate of 17%; tighter rules cut this) | 15 min, ≈ $0.25 |
| 9 | A14 Audit 60 matcher decisions | `$PY scripts/audit.py sample`; label; `$PY scripts/audit.py score` | you | 1–1.5 h | |
| 10 | A15–A18 Analysis and figures | `$PY scripts/analyze.py` | script | interpretation 2 h | 2 min |
| 11 | A19 Report on the Apart template, README, appendix | `report/sprint_report_draft.md` | you | 6–8 h | |

**Sprint total:** about 23–30 hours of your time and about 1.5 hours of compute. API cost is about
$8 with the pilot and matching, inside the $8–15 budget.

**Fallback (§13):** use `--runs 1-3` (72 runs, about $3.5). The minimum result is audited matching
plus Figures 1 and 3.

## Stage 2: first conference version (IJCAI 2027: abstract 4 Jan, paper 11 Jan 2027)

| # | Task | Command / action | Effort |
|---|---|---|---|
| 1 | A20 Two more specifications (for example a hospital AI deployment and an agentic SaaS product), each with a pilot | `$PY scripts/new_spec.py hospital_ai --title ...`, then the same steps 2–6 as Stage 1 | 2–3 days each |
| 2 | A21 Second annotator: independent labels on the stratified sample and a review of the match rules | `scripts/audit.py iaa` | 4 h of their time; about 1 week elapsed |
| 3 | A22 Full grid on all three specs (≈ 360 runs); optional fourth family | `run_grid.py --spec <each>` | ≈ $17–20 (+ matching and pilots ≈ $25); 2 h wall clock |
| 4 | A23 Match and audit specs 2 and 3 | as in Stage 1, steps 8–9 | 1–1.5 days |
| 5 | A24–A25 Replication analysis per spec and pooled; RQ4 on 180 items | `$PY scripts/analyze.py --spec sl5_facility hospital_ai agentic_saas --per-spec` | 1–2 days |
| 6 | A26 Real-system check against an expert list you did not write | `scripts/real_system.py run/match/analyse` | 2–3 days (most of it finding the system and writing match rules) |
| 7 | A27 Appendix simulation study | `$PY scripts/simulation_study.py --reps 200 --B 200` | ≈ 1–2 h compute; 0.5 day writing |
| 8 | A28 Paper: anonymised artefacts, reproducibility checklist, AI-assistance labelling | `paper/ijcai27/` | 6–8 days |

**Stage 2 total:** about 20–25 working days.

## Stage 3: upgrades after reviews

Choose by what reviewers criticise (§15.3). Scripts:
- `scripts/adaptive.py` (A32; needs `--runs 6-10`)
- `scripts/estimate_generic.py` (A33)
- the human baseline recipe and the A29/A30 designs in `docs/stage3_designs.md`

## ETA (from 4 Dec 2026; assumes the sprint runs over the weekend starting Sat 5 Dec)

| Milestone | Full-time | Part-time (≈ 4 h/day) |
|---|---|---|
| Code, specs scaffold, smoke test | **done 4 Dec** | done |
| Sprint submission (A1–A19) | **Mon 7 Dec 2026** (3 sprint days) | sprint deadline, with the `--runs 1-3` fallback if short |
| Stage 2 data (A20–A27) | ≈ 24–28 Dec 2026 | ≈ late Jan 2027 |
| IJCAI 2027 abstract / paper | **4 Jan / 11 Jan 2027** (tight; holidays are the risk) | miss; go to USENIX Sec '27 cycle 2 (26 Jan) or ACM CCS '27 cycle 2 (≈ 29 Apr) |
| IJCAI decisions | summary rejects 25 Feb; final 21 Apr 2027 | |
| Stage 3 upgrades, then resubmit | 2–4 weeks after reviews → CCS (≈ 29 Apr) or NeurIPS E&D (≈ 21 May 2027) | |
