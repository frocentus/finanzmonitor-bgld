"""
Parst die "Gliederung nach Gruppen" aus den kameralen LVA- und RA-PDFs
(2016-2019) - ordentlicher und ausserordentlicher Haushalt.

LVA-Layout (Seiten B-6/B-7 bzw. B-16/B-17):
  "ZUSAMMENSTELLUNG NACH GRUPPEN"
  "GRUPPE E I N N A H M E N 2016 2015 2014"
  0 VERTRETUNGSKOERPER ... 12.150.700,00 15.803.700,00 16.890.524,24
  -> Spalte 1 = Voranschlag <Jahr>

RA-Layout (Seiten 48/49 bzw. 370/371):
  "GLIEDERUNG NACH GRUPPEN" - "ORDENTLICHER HAUSHALT - AUSGABEN"
  1/0  185.508.567,19 183.141.454,21 2.367.112,98 182.373.800,00 1.342.600,00 183.716.400,00 1.056.084,79
  -> Spalten: Gesamt Soll | IST | Zahlungsrueckstand | Voranschlag | Nachtrag | Gesamtvoranschlag | Unterschied

Ausgabe: data/processed/pdf_gruppen_kameral.csv
  typ,jahr,haushalt(ord/ao),richtung(EIN/AUS),gruppe,bezeichnung,voranschlag,ist
"""
import csv
import os
import re

import pdfplumber

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "processed")

LVA_PDFS = [
    (2016, "LVA/2016/Landesvoranschlag__Ordentlicher__Ausserordentlicher_und_Sondervoranschlag.pdf"),
    (2017, "LVA/2017/Landesvoranschlag__Ordentlicher__Ausserordentlicher_und_Sondervoranschlag.pdf"),
    (2018, "LVA/2018/Landesvoranschlag__LVA_18.xlsx"),  # Platzhalter, wird uebersprungen
    (2019, "LVA/2019/Landesvoranschlag__Ordentlicher__Ausserordentlicher_und_Sondervoranschlag.pdf"),
]
RA_PDFS = [
    (2016, "RA/2016/Rechnungsabschluss__RA_2016.pdf"),
    (2017, "RA/2017/Rechnungsabschluss__RA_2017.pdf"),
    (2018, "RA/2018/Rechnungsabschluss__RA_2018.pdf"),
    (2019, "RA/2019/Rechnungsabschluss__RA_2019.pdf"),
]

NUM = re.compile(r"(-?\d{1,3}(?:\.\d{3})*,\d{2})(-?)")
GRP_ROW = re.compile(r"^([1256])/(\d)\s*(.*?)\s*((?:\d{1,3}(?:\.\d{3})*,\d{2}-?\s*)+)$")


def norm(s):
    return re.sub(r"\s+", "", s).upper()


def amounts(line):
    for _ in range(4):
        line = re.sub(r"(?<=\d) (?=\d{3}(?: |,|\.|$))", ".", line)
    line = re.sub(r"-\s+(?=\d)", "-", line)
    out = []
    for m in NUM.finditer(line):
        v = float(m.group(1).replace(".", "").replace(",", "."))
        if m.group(2) == "-":
            v = -v
        out.append(v)
    return out


def pages_text(path):
    with pdfplumber.open(path) as pdf:
        return [p.extract_text() or "" for p in pdf.pages]


def parse_lva(jahr, rel):
    path = os.path.join(RAW, *rel.split("/"))
    recs = []
    for txt in pages_text(path):
        lines = txt.splitlines()
        mode = None       # ord / ao
        richtung = None   # EIN / AUS
        for ln in lines:
            nu = norm(ln)
            if "ZUSAMMENSTELLUNGNACHGRUPPEN" in nu:
                rest = nu
                mode = None
                if "ORDENTLICHERVORANSCHLAG" in nu or "ORDENTLICHERHAUSHALT" in nu:
                    mode = "ord"
                if "AUSSERORDENTLICHER" in nu:
                    mode = "ao"
                continue
            if "ORDENTLICHERVORANSCHLAG" in nu:
                mode = "ord"
            if "AUSSERORDENTLICHERVORANSCHLAG" in nu:
                mode = "ao"
            if "GRUPPEEINNAHMEN" in nu:
                richtung = "EIN"
            elif "GRUPPEAUSGABEN" in nu:
                richtung = "AUS"
            m = re.match(r"^(\d)\s+([A-ZÄÖÜ][A-ZÄÖÜ\.\,\(\)\-\s/]+?)\s+((?:\d{1,3}(?:\.\d{3})*,\d{2}-?\s*)+)$", ln.strip())
            if m and mode and richtung:
                vals = amounts(m.group(3))
                if not vals:
                    continue
                recs.append({
                    "typ": "LVA", "jahr": jahr, "haushalt": mode, "richtung": richtung,
                    "gruppe": m.group(1), "bezeichnung": re.sub(r"\s+", " ", m.group(2))[:60],
                    "voranschlag": vals[0], "ist": None,
                })
    return recs


def parse_ra(jahr, rel):
    path = os.path.join(RAW, *rel.split("/"))
    recs = []
    for txt in pages_text(path):
        lines = txt.splitlines()
        mode = richtung = None
        for ln in lines:
            nu = norm(ln)
            if "GLIEDERUNGNACHGRUPPEN" in nu:
                continue
            if "AUSSERORDENTLICHERHAUSHALT-AUSGABEN" in nu:
                mode, richtung = "ao", "AUS"
            elif "AUSSERORDENTLICHERHAUSHALT-EINNAHMEN" in nu:
                mode, richtung = "ao", "EIN"
            elif "ORDENTLICHERHAUSHALT-AUSGABEN" in nu:
                mode, richtung = "ord", "AUS"
            elif "ORDENTLICHERHAUSHALT-EINNAHMEN" in nu:
                mode, richtung = "ord", "EIN"
            m = GRP_ROW.match(ln.strip())
            if m and mode:
                vals = amounts(m.group(4))
                if len(vals) < 7:
                    continue
                recs.append({
                    "typ": "RA", "jahr": jahr, "haushalt": mode, "richtung": richtung,
                    "gruppe": m.group(2), "bezeichnung": re.sub(r"\s+", " ", m.group(3))[:60],
                    "voranschlag": vals[5], "ist": vals[1],
                })
    return recs


def dedupe(rows):
    seen = set()
    out = []
    for r in rows:
        key = (r["typ"], r["jahr"], r["haushalt"], r["richtung"], r["gruppe"])
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for jahr, rel in LVA_PDFS:
        if not rel.endswith(".pdf"):
            continue
        r = dedupe(parse_lva(jahr, rel))
        rows.extend(r)
        for mode in ("ord", "ao"):
            for ri in ("AUS", "EIN"):
                s = sum(x["voranschlag"] for x in r if x["haushalt"] == mode and x["richtung"] == ri)
                print(f"LVA {jahr} {mode} {ri}: {s/1e6:9.2f} Mio  ({len([x for x in r if x['haushalt'] == mode and x['richtung'] == ri])} Gruppen)")
    for jahr, rel in RA_PDFS:
        r = dedupe(parse_ra(jahr, rel))
        rows.extend(r)
        for mode in ("ord", "ao"):
            for ri in ("AUS", "EIN"):
                sub = [x for x in r if x["haushalt"] == mode and x["richtung"] == ri]
                s_ist = sum(x["ist"] for x in sub)
                s_va = sum(x["voranschlag"] for x in sub)
                print(f"RA  {jahr} {mode} {ri}: Ist {s_ist/1e6:9.2f} / VA {s_va/1e6:9.2f} Mio ({len(sub)} Gruppen)")

    cols = ["typ", "jahr", "haushalt", "richtung", "gruppe", "bezeichnung", "voranschlag", "ist"]
    with open(os.path.join(OUT, "pdf_gruppen_kameral.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("Zeilen:", len(rows))


if __name__ == "__main__":
    main()
