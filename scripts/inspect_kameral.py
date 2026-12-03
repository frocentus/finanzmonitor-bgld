"""Detaillierte Spaltenanalyse der kameralen Extrakte (LVA 2018/2019, RA 2018/2019)."""
import os

import openpyxl

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "inspect_kameral.txt")

TARGETS = [
    r"LVA\2018\Landesvoranschlag__LVA_18.xlsx",
    r"LVA\2019\VA_Extrakt__VA-Extrakt-2019_Refneu.xlsx",
    r"RA\2018\Veroeffentlichung__RA_2018_Veroeffentlichung.xlsx",
    r"RA\2019\Aufstellung__Aufstellung_zum_RA_2019.xlsx",
]

lines = []
for rel in TARGETS:
    path = os.path.join(RAW, rel)
    lines.append("=" * 110)
    lines.append(f"FILE: {rel}")
    wb = openpyxl.load_workbook(path, data_only=True, read_only=False)
    for ws in wb.worksheets:
        if ws.title.startswith("_com"):
            continue
        lines.append(f"  SHEET {ws.title!r} dims={ws.calculate_dimension()}")
        rows = list(ws.iter_rows(min_row=1, max_row=min(ws.max_row, 30), values_only=True))
        # Header
        for i, row in enumerate(rows[:2]):
            lines.append(f"    HEADER{i}: " + " || ".join(f"[{j}]{v}" for j, v in enumerate(row) if v is not None))
        for i, row in enumerate(rows[2:12], start=3):
            lines.append(f"    R{i}: " + " || ".join(f"[{j}]{v}" for j, v in enumerate(row) if v is not None))
        # Summensuche: letzte Zeilen
        lines.append("    --- LETZTE ZEILEN ---")
        last = list(ws.iter_rows(min_row=max(1, ws.max_row - 8), max_row=ws.max_row, values_only=True))
        for row in last:
            lines.append("    T: " + " || ".join(f"[{j}]{v}" for j, v in enumerate(row) if v is not None))
    wb.close()

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
print("ok", OUT, len(lines))
