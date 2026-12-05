"""Merge the reviewed labels (audit/sl5_facility/review/*_out.txt) into the Task 2 and Task 3 sheets.

  python scripts/apply_review.py check    # validate the review output and show what would change
  python scripts/apply_review.py apply    # keep the original sheets as *_original.xlsx, write the corrected labels

After "apply", run import_manual_tasks.py task2 and task3 as usual.
Review output lines: item_id|label|reason
"""
import argparse
import re
import shutil
from collections import Counter

from openpyxl import load_workbook

import _common  # noqa: F401
from _common import ROOT
from blindspots import AUDIT_DIR

REV = AUDIT_DIR / "sl5_facility" / "review"
MT = ROOT.parent / "Manual Tasks"
SHEETS = {"task2": [MT / "Task2_Hand_Labels" / "disagreements_partA_required.xlsx",
                    MT / "Task2_Hand_Labels" / "disagreements_partB_six_model_check.xlsx"],
          "task3": [MT / "Task3_Audit" / "audit_sample.xlsx"]}
OK = re.compile(r"^(none|C(0[1-9]|[12][0-9]|30)(;C(0[1-9]|[12][0-9]|30))*)$")


def norm(label):
    label = str(label or "").strip()
    if not label or label.lower() == "none":
        return "none"
    return ";".join(sorted({x.strip().upper() for x in label.split(";") if x.strip()}))


def expected_ids(chunk):
    return re.findall(r"^\[\d+\] id=(\S+)", chunk.read_text(encoding="utf-8"), flags=re.M)


def read_review(task):
    """{item_id: (label, reason)} for one task; raises on any structural problem."""
    out, problems = {}, []
    for chunk in sorted(REV.glob(f"{task}_chunk_??.txt")):
        f = chunk.with_name(chunk.stem + "_out.txt")
        want = expected_ids(chunk)
        if not f.exists():
            problems.append(f"{f.name}: missing")
            continue
        got = []
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip() or line.lower().startswith("item_id|"):
                continue
            parts = line.split("|", 2)
            if len(parts) < 3:
                problems.append(f"{f.name}: bad line: {line[:60]}")
                continue
            iid, lab, reason = parts[0].strip(), norm(parts[1]), parts[2].strip()
            if not OK.match(lab):
                problems.append(f"{f.name}: invalid label for {iid}: {parts[1]!r}")
                continue
            got.append(iid)
            out[iid] = (lab, reason)
        if got != want:
            miss, extra = [i for i in want if i not in got], [i for i in got if i not in want]
            dup = [i for i, n in Counter(got).items() if n > 1]
            if miss or extra or dup:
                problems.append(f"{f.name}: missing {miss[:5]} ({len(miss)}), unknown {extra[:5]} ({len(extra)}), repeated {dup[:5]}")
    return out, problems


def sheet_rows(path):
    wb = load_workbook(path)
    ws = wb.active
    head = [c.value for c in ws[1]]
    col = {h: head.index(h) + 1 for h in head}
    return wb, ws, col


def run(task, do_apply):
    rev, problems = read_review(task)
    print(f"\n{task}: {len(rev)} reviewed labels; {len(problems)} problems")
    for p in problems[:20]:
        print("   ", p)
    if problems:
        return False
    for path in SHEETS[task]:
        src = path.with_name(path.stem + "_original.xlsx")
        if do_apply and not src.exists():
            shutil.copy2(path, src)
        wb, ws, col = sheet_rows(src if src.exists() else path)
        n = kept = changed = 0
        moves = Counter()
        for i in range(2, ws.max_row + 1):
            iid = ws.cell(row=i, column=col["item_id"]).value
            if iid is None:
                continue
            if str(iid) not in rev:
                print(f"    {path.name}: no reviewed label for {iid}")
                return False
            old = norm(ws.cell(row=i, column=col["hand_label"]).value)
            new, reason = rev[str(iid)]
            n += 1
            if old == new:
                kept += 1
                note = f"kept: {reason}"
            else:
                changed += 1
                moves["to none" if new == "none" else ("from none" if old == "none" else "different control")] += 1
                note = f"changed from {old} to {new}: {reason}"
            if do_apply:
                ws.cell(row=i, column=col["hand_label"]).value = new
                ws.cell(row=i, column=col["note"]).value = note
        print(f"    {path.name}: {n} rows, {kept} kept, {changed} changed {dict(moves)}")
        if do_apply:
            wb.save(path)
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "apply"])
    a = ap.parse_args()
    ok = all([run("task3", a.cmd == "apply"), run("task2", a.cmd == "apply")])
    raise SystemExit(0 if ok else 1)
