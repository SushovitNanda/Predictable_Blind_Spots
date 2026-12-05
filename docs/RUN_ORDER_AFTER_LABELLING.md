# Post-labelling run order (all 20 models)

## After "Task 2 done"

1. `python scripts/import_manual_tasks.py task2`
   Merges the Part A and Part B labels into `audit/sl5_facility/disagreements_to_label.csv` and
   checks them.
2. `python scripts/build_all_models.py capture --policy error`
   Builds the capture for `runs/all_models`.
3. `python scripts/analyze_all_models.py --policy error --max-run 2`, then the same with
   `--max-run 5`.
4. Six-model analysis (H2 and STRIDE live here):
   - `python scripts/build_capture.py --spec sl5_facility --policy error` (root `runs/`; the hand
     labels cover its keys);
   - then `python scripts/analyze.py --spec sl5_facility`.
5. H3 weak-model check: family excess without command-a-plus, nemotron-3.5-lightning and
   mistral-small. This is the same check as `results/extension/E2_robustness.txt`, on the
   hand-label capture.

## After "Task 3 done"

- `python scripts/import_manual_tasks.py task3`
  Copies the sheet, sets the disagreement-stratum matcher_label to the Task 2 hand labels, and
  scores the audit.
- Do NOT re-run `build_all_models.py sample`. It would overwrite the labelled sheet's key.

## After "Task 5 done"

- `python scripts/import_manual_tasks.py task5`, then re-run `analyze_all_models` (fig6 and the
  params comparison).

## Superseded files

- `audit/sl5_facility/sample_60*` (the old 6-model audit) is superseded by
  `sample_audit*` (90 items, 20 models).
- Backups of the earlier audit files are in `audit/_backup_pre_all_models/`.

## Label sheets

- Task 2 and Task 3 sheets are .xlsx: item_id is stored as text, the sheets are protected, and only
  hand_label and note are editable.
- `import_manual_tasks.py` reads the .xlsx files.
- To regenerate the sheets from audit/: `python scripts/make_label_sheets.py`.
- That command copies any hand_label already in audit/, so clear test labels first.
