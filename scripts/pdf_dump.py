"""Textdump ausgewaehlter PDFs, um Tabellenstrukturen zu verstehen."""
import os
import sys

import pdfplumber

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw")
OUTDIR = os.path.join(ROOT, "data", "pdftext")
os.makedirs(OUTDIR, exist_ok=True)

TARGETS = sys.argv[1:] or [
    r"LVA\2016\Voranschlagsquerschnitt__Voranschlagsquerschnitt.pdf",
    r"LVA\2017\Voranschlagsquerschnitt__Voranschlagsquerschnitt.pdf",
    r"LVA\2018\Voranschlagsquerschnitt__Voranschlagsquerschnitt.pdf",
    r"RA\2016\Rechnungsabschluss__RA_2016.pdf",
    r"RA\2017\Rechnungsabschluss__RA_2017.pdf",
]

for rel in TARGETS:
    path = os.path.join(RAW, rel)
    name = rel.replace("\\", "__").replace(".pdf", "")
    out = os.path.join(OUTDIR, name + ".txt")
    with pdfplumber.open(path) as pdf:
        n = len(pdf.pages)
        chunks = []
        for i, page in enumerate(pdf.pages):
            txt = page.extract_text() or ""
            chunks.append(f"\n\n========== SEITE {i + 1}/{n} ==========\n" + txt)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("".join(chunks))
    print(f"{rel} -> {n} Seiten -> {out}")
