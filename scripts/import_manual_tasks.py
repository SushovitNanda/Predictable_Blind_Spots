"""Bring finished manual tasks back into the repo and check them.

  python scripts/import_manual_tasks.py task2   # hand labels (parts A + B) -> audit/sl5_facility/disagreements_to_label.csv
  python scripts/import_manual_tasks.py task3   # audit sheet -> audit/sl5_facility/sample_audit.csv, key refreshed, scored
  python scripts/import_manual_tasks.py task5   # model metadata -> config/model_metadata.csv

Labels must be control ids C01-C30 separated by ';', or 'none'. Rows are matched by item_id.
"""
import argparse
import csv
import json
import re
import shutil
from pathlib import Path

from openpyxl import load_workbook

import _common  # noqa: F401
from _common import ROOT
from blindspots import AUDIT_DIR
from blindspots.audit import score_sample
from blindspots.matcher import load_hand_labels

SPEC = "sl5_facility"
MT = ROOT.parent / "Manual Tasks"
AUD = AUDIT_DIR / SPEC
OK = re.compile(r"^(none|C(0[1-9]|[12][0-9]|30)(\s*;\s*C(0[1-9]|[12][0-9]|30))*)$", re.I)


def read(p):
    """Reads <name>.xlsx when it exists (the labelling sheets), else <name>.csv. Values come back as stripped strings."""
    p = Path(p)
    x = p.with_suffix(".xlsx")
    if x.exists():
        ws = load_workbook(x, read_only=True, data_only=True).active
        it = ws.iter_rows(values_only=True)
        head = [str(h).strip() for h in next(it)]
        return [{h: ("" if v is None else str(v).strip()) for h, v in zip(head, row)} for row in it
                if any(v is not None for v in row)]
    with open(p.with_suffix(".csv"), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def check(rows, name):
    bad = [(r["item_id"], r["hand_label"]) for r in rows if r["hand_label"].strip() and not OK.match(r["hand_label"].strip())]
    empty = sum(1 for r in rows if not r["hand_label"].strip())
    print(f"{name}: {len(rows)} rows, {len(rows) - empty} labelled, {empty} empty, {len(bad)} invalid")
    for b in bad[:20]:
        print("   invalid:", b)
    return not bad


def task2():
    labels = {}
    ok = True
    for name in ("disagreements_partA_required", "disagreements_partB_six_model_check"):
        rows = read(MT / "Task2_Hand_Labels" / f"{name}.csv")
        ok &= check(rows, name)
        labels.update({r["item_id"]: (r["hand_label"].strip(), r.get("note", "")) for r in rows})
    if not ok:
        raise SystemExit("fix the invalid labels first")
    q = read(AUD / "disagreements_to_label.csv")
    missing = [r["item_id"] for r in q if r["item_id"] not in labels]
    if missing:
        raise SystemExit(f"{len(missing)} queue items are not in the Task 2 files, e.g. {missing[:5]}")
    for r in q:
        r["hand_label"], r["note"] = labels[r["item_id"]]
    unknown = set(labels) - {r["item_id"] for r in q}
    if unknown:
        raise SystemExit(f"{len(unknown)} item ids in the Task 2 files are not in the queue, e.g. {sorted(unknown)[:5]}")
    shutil.copy2(AUD / "disagreements_to_label.csv", AUD / "disagreements_to_label.before_import.csv")
    write_csv(q, AUD / "disagreements_to_label.csv")
    print(f"imported; {sum(1 for r in q if r['hand_label'])} of {len(q)} items labelled")


def task3():
    rows = read(MT / "Task3_Audit" / "audit_sample.csv")
    if not check(rows, "audit_sample"):
        raise SystemExit("fix the invalid labels first")
    ids = {r["item_id"] for r in read(AUD / "sample_audit_key.csv")}
    if {r["item_id"] for r in rows} != ids:
        raise SystemExit("audit sheet item ids do not match the key; were rows added, removed or edited?")
    write_csv([{k: r.get(k, "") for k in ("item_id", "threat", "hand_label", "note")} for r in rows],
              AUD / "sample_audit.csv")
    # the disagreement stratum is resolved by hand labels in the final pipeline, so score against those
    hand = load_hand_labels(SPEC)
    key = read(AUD / "sample_audit_key.csv")
    n = 0
    for r in key:
        if r["stratum"] == "disagreement" and r["key"] in hand:
            r["matcher_label"] = ";".join(hand[r["key"]]) or "none"
            n += 1
    write_csv(key, AUD / "sample_audit_key.csv")
    print(f"audit key: {n} disagreement items now carry the Task 2 hand label")
    print(json.dumps(score_sample(SPEC, "sample_audit"), indent=1))


def task5():
    rows = read(MT / "Task5_Model_Metadata" / "model_metadata.csv")
    print(f"{len(rows)} models, {sum(1 for r in rows if r.get('verified', '').strip().lower() == 'true')} verified")
    shutil.copy2(MT / "Task5_Model_Metadata" / "model_metadata.csv", ROOT / "config" / "model_metadata.csv")
    print("copied to config/model_metadata.csv")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("task", choices=["task2", "task3", "task5"])
    {"task2": task2, "task3": task3, "task5": task5}[ap.parse_args().task]()
