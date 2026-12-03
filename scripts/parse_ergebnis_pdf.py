"""
Liest die Ergebnisrechnung (Summe Erträge / Summe Aufwendungen / Nettoergebnis)
aus den Rechnungsabschluss-PDFs - als Gegenprobe zu den Voranschlagsvergleichs-
rechnungen (XLSX).

Ausgabe: data/processed/ergebnisrechnung_pdf.csv
"""
import csv
import os
import re

import pdfplumber

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw", "RA")
OUT = os.path.join(ROOT, "data", "processed")

FILES = {
    2020: r"2020/Vermoegensrechnung__Vermoegensrechnung_Veroeffentlichung.xlsx",  # Platzhalter
}

PDFS = [
    (2020, "2020/Rechnungsabschluss__Rechnungsabschluss_2020_V20211108.pdf"),
    (2021, "2021/Rechnungsabschluss__Rechnungsabschluss_2021_FINAL_digital.pdf"),
    (2022, "2022/Rechnungsabschluss__Rechnungsabschluss_2022.pdf"),
    (2023, "2023/Rechnungsabschluss__Rechnungsabschluss_2023.pdf"),
    (2024, "2024/Rechnungsabschluss__Rechnungsabschluss_2024.pdf"),
    (2025, "2025/Rechnungsabschluss__RA_2025.pdf"),
]

NUM = re.compile(r"-?\d{1,3}(?:\.\d{3})*,\d{2}")


def find_page(path, maxpages=80):
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages[:maxpages]):
            t = page.extract_text() or ""
            if "Summe Aufwendungen" in t and "Summe Erträge" in t:
                return i, t
    return None, None


def parse(txt):
    out = {}
    for ln in txt.splitlines():
        s = ln.strip()
        if "SU 21 Summe Erträge" in s or s.startswith("SU 21"):
            vals = NUM.findall(s)
            if vals:
                out["ertraege"] = float(vals[-1].replace(".", "").replace(",", "."))
        if "SU 22 Summe Aufwendungen" in s or s.startswith("SU 22"):
            vals = NUM.findall(s)
            if vals:
                out["aufwendungen"] = float(vals[-1].replace(".", "").replace(",", "."))
        if "Nettoergebnis (21-22)" in s:
            vals = NUM.findall(s)
            if vals:
                out["netto"] = float(vals[-1].replace(".", "").replace(",", "."))
    return out


def main():
    rows = []
    for jahr, rel in PDFS:
        path = os.path.join(RAW, *rel.split("/"))
        idx, txt = find_page(path)
        if txt is None:
            print(f"{jahr}: Ergebnisrechnung nicht gefunden")
            continue
        d = parse(txt)
        d["jahr"] = jahr
        d["seite"] = idx + 1
        rows.append(d)
        print(f"{jahr}: Seite {idx + 1} -> Erträge {d.get('ertraege', 0)/1e6:9.2f} | "
              f"Aufwendungen {d.get('aufwendungen', 0)/1e6:9.2f} | Netto {d.get('netto', 0)/1e6:8.2f}")

    with open(os.path.join(OUT, "ergebnisrechnung_pdf.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["jahr", "seite", "ertraege", "aufwendungen", "netto"])
        w.writeheader()
        w.writerows(rows)
    print("->", os.path.join(OUT, "ergebnisrechnung_pdf.csv"))


if __name__ == "__main__":
    main()
