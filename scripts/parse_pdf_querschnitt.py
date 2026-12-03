"""
Parst die Querschnittstabellen aus PDFs:
  LVA: "Voranschlagsquerschnitt" (2016-2019)
  RA : "Rechnungsquerschnitt"    (2016-2019)

Beide Tabellen haben 5 Wertspalten: ordentl. Haushalt | ao. Haushalt |
Summe ord+ao | Fonds | GESAMT.

Ausgabe: data/processed/pdf_querschnitt.csv
  typ,jahr,position_nr,bezeichnung,ord,ao,summe_ord_ao,fonds,gesamt
"""
import csv
import os
import re

import pdfplumber

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "processed")

VOR = [
    (2016, "LVA/2016/Voranschlagsquerschnitt__Voranschlagsquerschnitt.pdf"),
    (2017, "LVA/2017/Voranschlagsquerschnitt__Voranschlagsquerschnitt.pdf"),
    (2018, "LVA/2018/Voranschlagsquerschnitt__Voranschlagsquerschnitt.pdf"),
    (2019, "LVA/2019/Voranschlagsquerschnitt__Voranschlagsquerschnitt.pdf"),
]
RECH = [
    (2016, "RA/2016/Rechnungsabschluss__RA_2016.pdf"),
    (2017, "RA/2017/Rechnungsabschluss__RA_2017.pdf"),
    (2018, "RA/2018/Rechnungsabschluss__RA_2018.pdf"),
    (2019, "RA/2019/Rechnungsabschluss__RA_2019.pdf"),
]

NUM = re.compile(r"(-?\d{1,3}(?:\.\d{3})*,\d{2})(-?)")


def parse_amounts(line):
    """Alle Betraege einer Zeile in Reihenfolge; '123,45-' = negativ."""
    # Manche PDFs (z.B. RA 2017) trennen Tausender mit Leerzeichen:
    # "1 072 371 736,47" -> "1.072.371.736,47"
    for _ in range(4):
        line = re.sub(r"(?<=\d) (?=\d{3}(?: |,|\.|$))", ".", line)
    line = re.sub(r"-\s+(?=\d)", "-", line)
    out = []
    for m in NUM.finditer(line):
        val = float(m.group(1).replace(".", "").replace(",", "."))
        if m.group(2) == "-":
            val = -val
        out.append(val)
    return out


def norm(s):
    return re.sub(r"\s+", "", s).upper()


def scan(pdf_path, marker_start, marker_end):
    """Sammelt Tabellenzeilen zwischen zwei Markern (leerraumunabhaengig)."""
    lines = []
    inside = False
    ms, me = norm(marker_start), norm(marker_end) if marker_end else None
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            txt = page.extract_text() or ""
            for ln in txt.splitlines():
                nl = norm(ln)
                if not inside and ms in nl:
                    inside = True
                    continue
                if me and me in nl and inside:
                    inside = False
                    continue
                if inside:
                    lines.append(ln.strip())
    return lines


def extract(typ, jahr, rel, start_marker, end_marker):
    path = os.path.join(RAW, *rel.split("/"))
    lines = scan(path, start_marker, end_marker)
    recs = []
    for ln in lines:
        amts = parse_amounts(ln)
        if len(amts) < 5:
            continue
        label = NUM.sub("", ln).strip()
        nums = re.findall(r"(?<!\d)(\d{2})(?![\d.,])", label)
        pos = nums[0] if nums and len(nums[0]) == 2 else ""
        recs.append({
            "typ": typ, "jahr": jahr, "position_nr": pos,
            "bezeichnung": re.sub(r"\s+", " ", label)[:90],
            "ord": amts[-5], "ao": amts[-4], "summe_ord_ao": amts[-3],
            "fonds": amts[-2], "gesamt": amts[-1],
        })
    return recs


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for jahr, rel in VOR:
        recs = extract("LVA", jahr, rel, "VORANSCHLAGSQUERSCHNITT", "SEITE 4/4")
        rows.extend(recs)
        g = next((r for r in recs if r["bezeichnung"].startswith("79")), None)
        print(f"LVA {jahr}: {len(recs)} Zeilen; Gesamteinnahmen gesamt="
              f"{(g['gesamt'] / 1e6 if g else float('nan')):.2f} Mio")
    for jahr, rel in RECH:
        recs = extract("RA", jahr, rel, "RECHNUNGSQUERSCHNITT " + str(jahr), "ABLEITUNG DES FINANZIERUNGSSALDOS")
        rows.extend(recs)
        g = next((r for r in recs if "GESAMTEINNAHMEN" in r["bezeichnung"].upper()), None)
        print(f"RA  {jahr}: {len(recs)} Zeilen; Gesamteinnahmen gesamt="
              f"{(g['gesamt'] / 1e6 if g else float('nan')):.2f} Mio")

    cols = ["typ", "jahr", "position_nr", "bezeichnung", "ord", "ao",
            "summe_ord_ao", "fonds", "gesamt"]
    with open(os.path.join(OUT, "pdf_querschnitt.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("Zeilen:", len(rows))


if __name__ == "__main__":
    main()
