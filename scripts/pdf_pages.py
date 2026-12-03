"""Liest einzelne Seitenbereiche einer PDF als Text (fuer gezielte Auswertung)."""
import os
import sys

import pdfplumber

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw")

rel = sys.argv[1]
von = int(sys.argv[2])
bis = int(sys.argv[3])

with pdfplumber.open(os.path.join(RAW, *rel.split("/"))) as pdf:
    for i in range(von - 1, min(bis, len(pdf.pages))):
        print(f"\n===== PDF-SEITE {i + 1} =====")
        print(pdf.pages[i].extract_text() or "")
