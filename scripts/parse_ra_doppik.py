"""
Parser Voranschlagsvergleichsrechnung (RA, Doppik 2020-2025).

Layouts:
  2020/2021: getrennte EH/FH-Dateien, Kopf:
             "Voranschlag <J> | RA <J> | Differenz"
  2022-2025: eine Datei, Kopf:
             "Voranschlag [FHH] <J> | Rechnung [FHH] <J> | Differenz ..."
Hierarchie: GESAMT > GRUPPE n > 00 > 000 > 0000 > Finanzposition

Ausgabe: data/processed/facts_ra_doppik.csv
"""
import csv
import os
import re

import openpyxl

from xlsx_common import (classify, find_header_row, gruppe_aus_name,
                         mv_columns, mv_group, to_num)

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw", "RA")
OUT = os.path.join(ROOT, "data", "processed")

POS_RE = re.compile(r"^([12])-(\d{6})-(\d{4})(\.\d{3})?$")
LVL_RE = re.compile(r"^'?(\d{1,4})$")
PLAIN_YEAR = re.compile(r"(20\d{2})")

FILES = [
    ("2020", "Voranschlagsvergleichsrechnung_EH__Voranschlagsvergleichsrechnung_EH_Veroeffentlichung.xlsx", "Tabelle1", 2020, "E"),
    ("2020", "Voranschlagsvergleichsrechnung_FH__Voranschlagsvergleichsrechnung_FH_Veroeffentlichung.xlsx", "Tabelle1", 2020, "F"),
    ("2021", "Voranschlagsvergleichsrechnung_EH__Voranschlagsvergleichsrechnung_EH_2021_Veroeffentlichung.xlsx", "Tabelle1", 2021, "E"),
    ("2021", "Voranschlagsvergleichsrechnung_FH__Voranschlagsvergleichsrechnung_FH_Veroeffentlichung.xlsx", "Tabelle1", 2021, "F"),
    ("2022", "Voranschlagsvergleichsrechnung__Voranschlagsvergleichsrechnung.xlsx", "Final", 2022, None),
    ("2023", "Voranschlagsvergleichsrechnung__Voranschlagsvergleichsrechnung.xlsx", "Voranschlagsvergleichsrechnung", 2023, None),
    ("2024", "Voranschlagsvergleichsrechnung__Voranschlagsvergleichsrechnung_2024.xlsx", "Final", 2024, None),
    ("2025", "Voranschlagsvergleichsrechnung__Voranschlagsvergleichsrechnung_2025.xlsx", "Tabelle1", 2025, None),
]


def to_num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace("\u00a0", "")
    if s in ("", "-"):
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def classify(label):
    lu = label.upper().replace(".", " ")
    if "DIFFERENZ" in lu or "UNTERSCHIED" in lu:
        return None
    m = PLAIN_YEAR.search(lu)
    if not m:
        return None
    hh = None
    if re.search(r"\bFH\b|FHH|FINANZIERUNG", lu):
        hh = "F"
    elif re.search(r"\bEH\b|EHH|ERGEBNIS", lu):
        hh = "E"
    art = "RA" if re.search(r"\bRA\b|RECHNUNG", lu) else "VA"
    return hh, art, int(m.group(1))


def locate(rows, fname):
    """
    Die Kopfzeilen sind je Jahr unterschiedlich aufgebaut (teils zwei Zeilen:
    "Voranschlag" + "FHH 2023"). Deshalb werden die ersten Zeilen spaltenweise
    zu einer Beschriftung zusammengefuehrt.
    """
    ncols = max(len(r) for r in rows[:4])
    combined = []
    for i in range(ncols):
        parts = []
        for k in range(min(4, len(rows))):
            if i < len(rows[k]) and rows[k][i] not in (None, ""):
                s = str(rows[k][i]).strip()
                if s not in parts:
                    parts.append(s)
        combined.append(" ".join(parts))

    mapping = {}
    for i, lab in enumerate(combined):
        if i < 3:            # Ebenen-/Positionsspalten
            continue
        info = classify(lab)
        if info:
            mapping[i] = info
    if not mapping:
        raise RuntimeError(f"Kopfzeilen nicht interpretierbar: {fname}")
    return mapping


def mv_group(mv):
    s = str(mv or "").strip()
    if len(s) < 2:
        return None
    return {"1": "op", "2": "op", "3": "inv", "4": "inv",
            "5": "fin", "6": "fin"}.get(s[1])


def parse(jahr, fname, sheet, jahres_spalte, hh_default):
    wb = openpyxl.load_workbook(os.path.join(RAW, jahr, fname), data_only=True, read_only=True)
    name = sheet if sheet in wb.sheetnames else [
        s for s in wb.sheetnames if not s.startswith("_com")][0]
    rows = [list(r) for r in wb[name].iter_rows(values_only=True)]
    wb.close()

    mapping = locate(rows, fname)
    cols = {"VA": {}, "RA": {}}
    for col, (hh, art, yr) in mapping.items():
        if yr != jahres_spalte:
            continue
        hh2 = hh or hh_default
        if hh_default and hh and hh != hh_default:
            continue
        cols[art].setdefault(hh2, col)

    hdr = find_header_row(rows)
    mv_cols = mv_columns(rows[hdr]) if hdr is not None else []
    mv_f_col = mv_cols[0] if mv_cols else None
    mv_e_col = mv_cols[1] if len(mv_cols) > 1 else mv_f_col

    path = []
    facts = []
    for r in rows:
        a = "" if not r or r[0] is None else str(r[0]).strip()
        if not a:
            continue
        au = a.upper()
        mg = re.match(r"GRUPPE\s+(\d)", au)
        if mg:
            b = "" if len(r) < 2 or r[1] is None else str(r[1]).strip()
            path = [(gruppe_aus_name(b) or mg.group(1), b)]
            continue
        mp = POS_RE.match(a)
        if mp:
            if not path:
                continue
            art = "AUS" if mp.group(1) == "1" else "EIN"
            mv_f = r[mv_f_col] if mv_f_col is not None and len(r) > mv_f_col else None
            mv_e = r[mv_e_col] if mv_e_col is not None and len(r) > mv_e_col else None
            for art_va, per_hh in cols.items():
                for hh, col in per_hh.items():
                    if col >= len(r):
                        continue
                    val = to_num(r[col])
                    if val is None or val == 0:
                        continue
                    mv = mv_f if mv_group(mv_f) else mv_e
                    facts.append({
                        "jahr": jahr, "haushalt": hh, "stand": art_va,
                        "art": art, "pfad": "/".join(k for k, _ in path),
                        "ebene": len(path), "schluessel": path[-1][0],
                        "bezeichnung": path[-1][1], "gruppe": path[0][0],
                        "gruppenname": path[0][1], "finanzposition": a,
                        "pos_text": ("" if len(r) < 2 or r[1] is None else str(r[1]).strip()),
                        "ansatz": mp.group(2), "post": mp.group(3),
                        "mvag": "" if mv is None else str(mv).strip(),
                        "mvag_klasse": mv_group(mv) or "",
                        "betrag": val,
                    })
            continue
        m = LVL_RE.match(a)
        if m:
            lvl = len(m.group(1))
            if lvl <= 4:
                b = "" if len(r) < 2 or r[1] is None else str(r[1]).strip()
                path = path[: lvl - 1]
                path.append((m.group(1), b))
            continue

    return facts


def main():
    os.makedirs(OUT, exist_ok=True)
    all_facts = []
    for jahr, fname, sheet, js, hd in FILES:
        facts = parse(jahr, fname, sheet, js, hd)
        all_facts.extend(facts)
        for hh in ("F", "E"):
            ra_aus = sum(f["betrag"] for f in facts if f["haushalt"] == hh and f["stand"] == "RA" and f["art"] == "AUS")
            va_aus = sum(f["betrag"] for f in facts if f["haushalt"] == hh and f["stand"] == "VA" and f["art"] == "AUS")
            ra_ein = sum(f["betrag"] for f in facts if f["haushalt"] == hh and f["stand"] == "RA" and f["art"] == "EIN")
            va_ein = sum(f["betrag"] for f in facts if f["haushalt"] == hh and f["stand"] == "VA" and f["art"] == "EIN")
            if ra_aus or va_aus:
                print(f"RA {jahr} {hh}: AUS Ist {ra_aus/1e6:9.2f} (VA {va_aus/1e6:9.2f})   "
                      f"EIN Ist {ra_ein/1e6:9.2f} (VA {va_ein/1e6:9.2f})")

    cols = ["jahr", "haushalt", "stand", "art", "pfad", "ebene", "schluessel",
            "bezeichnung", "gruppe", "gruppenname", "finanzposition", "pos_text", "ansatz",
            "post", "mvag", "mvag_klasse", "betrag"]
    with open(os.path.join(OUT, "facts_ra_doppik.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(all_facts)
    print("Facts:", len(all_facts))


if __name__ == "__main__":
    main()
