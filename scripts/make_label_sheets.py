"""Write the Task 2 / Task 3 labelling sheets as Excel workbooks (item_id stored as text, so Excel cannot
strip leading zeros or read ids such as 2e89610902 as numbers). Only hand_label and note are editable.

  python scripts/make_label_sheets.py
Reads audit/sl5_facility/{disagreements_to_label,disagreements_key,sample_audit}.csv and writes into
../Manual Tasks/Task2_Hand_Labels and ../Manual Tasks/Task3_Audit.
"""
import csv

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Protection

import _common  # noqa: F401
from _common import ROOT
from blindspots import AUDIT_DIR

AUD = AUDIT_DIR / "sl5_facility"
MT = ROOT.parent / "Manual Tasks"
WIDTH = {"item_id": 13, "threat": 95, "option_1": 14, "option_2": 14, "hand_label": 16, "note": 30}
EDITABLE = {"hand_label", "note"}


def read(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_sheet(rows, cols, path, title):
    wb = Workbook()
    ws = wb.active
    ws.title = title
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="E8EEF4")
        c.protection = Protection(locked=True)
    for r in rows:
        ws.append([r.get(c, "") for c in cols])
    edit_fill = PatternFill("solid", fgColor="FFF8DC")
    for j, col in enumerate(cols, start=1):
        letter = ws.cell(row=1, column=j).column_letter
        ws.column_dimensions[letter].width = WIDTH.get(col, 15)
        for i in range(2, len(rows) + 2):
            cell = ws.cell(row=i, column=j)
            cell.number_format = "@"  # text: ids keep leading zeros, labels stay as typed
            cell.alignment = Alignment(wrap_text=(col == "threat"), vertical="top")
            if col in EDITABLE:
                cell.protection = Protection(locked=False)
                cell.fill = edit_fill
            else:
                cell.protection = Protection(locked=True)
    ws.freeze_panes = "B2"
    # protection without a password: stops accidental edits, sorting and row moves; hand_label and note stay editable
    ws.protection.sheet = True
    ws.protection.sort = True
    ws.protection.autoFilter = True
    ws.protection.formatColumns = False
    ws.protection.formatRows = False
    wb.save(path)
    print(f"wrote {path.name}: {len(rows)} rows")


def main():
    q = read(AUD / "disagreements_to_label.csv")
    key = {r["item_id"]: r["key"] for r in read(AUD / "disagreements_key.csv")}

    def part_a(r):
        p = key[r["item_id"]].split("|")
        return p[0] == "single" and int(p[3]) <= 2

    cols2 = ["item_id", "threat", "option_1", "option_2", "hand_label", "note"]
    t2 = MT / "Task2_Hand_Labels"
    write_sheet([r for r in q if part_a(r)], cols2, t2 / "disagreements_partA_required.xlsx", "part A")
    write_sheet([r for r in q if not part_a(r)], cols2, t2 / "disagreements_partB_six_model_check.xlsx", "part B")
    write_sheet(read(AUD / "sample_audit.csv"), ["item_id", "threat", "hand_label", "note"],
                MT / "Task3_Audit" / "audit_sample.xlsx", "audit")


if __name__ == "__main__":
    main()
