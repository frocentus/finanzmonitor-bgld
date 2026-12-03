"""Erkundet alle XLSX-Dateien: Sheets, Dimensionen, erste Zeilen."""
import glob
import os

import openpyxl

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "inspect_xlsx.txt")

files = sorted(glob.glob(os.path.join(RAW, "*", "*", "*.xlsx")))
lines = []
for f in files:
    rel = os.path.relpath(f, RAW)
    lines.append("=" * 110)
    lines.append(f"FILE: {rel}")
    try:
        wb = openpyxl.load_workbook(f, data_only=True, read_only=True)
    except Exception as exc:  # noqa: BLE001
        lines.append(f"  ERROR: {exc}")
        continue
    for ws in wb.worksheets:
        lines.append(f"  SHEET: {ws.title!r} dims={ws.calculate_dimension()} max_row={ws.max_row} max_col={ws.max_column}")
        for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row or 0, 14), values_only=True):
            vals = ["" if v is None else str(v)[:34] for v in row[:14]]
            if any(vals):
                lines.append("    | " + " | ".join(vals))
    wb.close()

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
print(f"geschrieben: {OUT}  ({len(lines)} Zeilen, {len(files)} Dateien)")
