"""
Parser LVA Detailbudgets (Doppik 2020-2026).

Liest die Finanzpositionen (Ebene "Ansatz-Post") je Detailbudget-Hierarchie
(Gruppe > Untergliederung > Abschnitt > Detailbudget) und behaelt den MVAG,
damit spaeter nach operativ / investiv / Finanzierungstätigkeit unterschieden
werden kann.

Ausgabe: data/processed/facts_lva_doppik.csv
  jahr,haushalt(F/E),art(AUS/EIN),pfad,ebene,schluessel,bezeichnung,
  gruppe,gruppenname,finanzposition,ansatz,post,mvag,betrag
"""
import csv
import os
import re

import openpyxl

from xlsx_common import (classify, find_header_row, gruppe_aus_name,
                         mv_columns, mv_group, to_num)

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw", "LVA")
OUT = os.path.join(ROOT, "data", "processed")

POS_RE = re.compile(r"^([12])-(\d{6})-(\d{4})(\.\d{3})?$")
LVL_RE = re.compile(r"^'?(\d{1,4})$")
PLAIN_YEAR = re.compile(r"(20\d{2})")

FILES = [
    ("2020", "Detailbudget_EHH__Detailbudget_EHH_neu.xlsx", "Detailbudget EHH", 2020, "E"),
    ("2020", "Detailbudget_FHH__Detailbudget_FHH_neu.xlsx", "Detailbudget FHH", 2020, "F"),
    ("2021", "Detailbudget_EHH__Detailbudget_EHH.xlsx", "Detailbudget EHH", 2021, "E"),
    ("2021", "Detailbudget_FHH__Detailbudget_FHH.xlsx", "Detailbudget FHH", 2021, "F"),
    ("2022", "Detailbudget_EHH__Detailbudget_EHH.xlsx", "Detailbudget EH", 2022, "E"),
    ("2022", "Detailbudget_FHH__Detailbudget_FHH.xlsx", "Detailbudget FH", 2022, "F"),
    ("2023", "Detailbudget_EHH__Detailbudget_EH_2023.xlsx", "Detailbudget EH", 2023, "E"),
    ("2023", "Detailbudget_FHH__Detailbudget_FH_2023.xlsx", "Detailbudget Gesamt", 2023, "F"),
    ("2024", "Detailbudget__Detailbudget_2024.xlsx", "Final", 2024, None),
    ("2025", "Detailbudget__Detailbudget_2025.xlsx", "Final", 2025, None),
    ("2026", "Detailbudget__Detailbudget_2026.xlsx", "Final", 2026, None),
]


def detect_columns(rows, jahr, hh_default):
    unit_idx = label_idx = None
    for i, r in enumerate(rows[:8]):
        cells = [("" if c is None else str(c).strip()) for c in r]
        if unit_idx is None and any(c.upper() == "EUR" for c in cells):
            unit_idx = i
        if label_idx is None and any(PLAIN_YEAR.search(c) for c in cells):
            label_idx = i
    if unit_idx is None:
        raise RuntimeError("Einheitenzeile fehlt")
    if label_idx is None:
        label_idx = max(0, unit_idx - 1)
    unit_cols = [i for i, c in enumerate(rows[unit_idx])
                 if c is not None and str(c).strip().upper() == "EUR"]
    mapping = {}
    for i in unit_cols:
        lab = rows[label_idx][i] if i < len(rows[label_idx]) else None
        if lab is None:
            continue
        info = classify(str(lab))
        if info:
            mapping[i] = info
    fh = eh = None
    for col, (h, art, yr) in mapping.items():
        if art != "VA" or yr != jahr:
            continue
        if h == "F" and fh is None:
            fh = col
        elif h == "E" and eh is None:
            eh = col
    if hh_default == "F":
        fh = fh if fh is not None else (eh if eh is not None else unit_cols[0])
        eh = None
    elif hh_default == "E":
        eh = eh if eh is not None else (fh if fh is not None else unit_cols[0])
        fh = None

    # MVAG-Spalten aus der Kopfzeile
    hdr = find_header_row(rows)
    mv_cols = mv_columns(rows[hdr]) if hdr is not None else []
    mv_f = mv_cols[0] if mv_cols else None
    mv_e = mv_cols[1] if len(mv_cols) > 1 else mv_f
    return fh, eh, mv_f, mv_e


def parse(jahr, fname, sheet, jahres_spalte, hh_default):
    wb = openpyxl.load_workbook(os.path.join(RAW, jahr, fname), data_only=True, read_only=True)
    name = sheet if sheet in wb.sheetnames else [
        s for s in wb.sheetnames if not s.startswith("_com")][0]
    rows = [list(r) for r in wb[name].iter_rows(values_only=True)]
    wb.close()
    fh_col, eh_col, mv_f_col, mv_e_col = detect_columns(rows, jahres_spalte, hh_default)

    path = []
    facts = []
    sums = {}
    for r in rows:
        a = "" if not r or r[0] is None else str(r[0]).strip()
        b = "" if len(r) < 2 or r[1] is None else str(r[1]).strip()
        if not a:
            continue
        au = a.upper()

        if au == "GESAMT":
            path = []
            continue
        mg = re.match(r"GRUPPE\s+(\d)", au)
        if mg:
            path = [(gruppe_aus_name(b) or mg.group(1), b)]
            continue

        mp = POS_RE.match(a)
        if mp:
            art = "AUS" if mp.group(1) == "1" else "EIN"
            if not path:
                continue
            grp = path[0]
            pfad = "/".join(k for k, _ in path)
            mv_f = r[mv_f_col] if mv_f_col is not None and len(r) > mv_f_col else None
            mv_e = r[mv_e_col] if mv_e_col is not None and len(r) > mv_e_col else None
            targets = []
            if fh_col is not None and col_ok(r, fh_col):
                targets.append(("F", fh_col, mv_f if mv_group(mv_f) else mv_e))
            if eh_col is not None and col_ok(r, eh_col):
                targets.append(("E", eh_col, mv_e if mv_group(mv_e) else mv_f))
            for hh, col, mv in targets:
                val = to_num(r[col])
                if val is None or val == 0:
                    continue
                # Namen der uebergeordneten Ebenen mitschreiben
                ug = path[1] if len(path) > 1 else ("", "")
                ab = path[2] if len(path) > 2 else ("", "")
                db = path[3] if len(path) > 3 else ("", "")
                facts.append({
                    "jahr": jahr, "haushalt": hh, "art": art, "pfad": pfad,
                    "ebene": len(path), "schluessel": path[-1][0],
                    "bezeichnung": path[-1][1], "gruppe": grp[0], "gruppenname": grp[1],
                    "ug": ug[0], "ug_name": ug[1], "abschnitt": ab[0],
                    "abschnitt_name": ab[1], "detailbudget": db[0], "db_name": db[1],
                    "finanzposition": a, "pos_text": b, "ansatz": mp.group(2), "post": mp.group(3),
                    "mvag": "" if mv is None else str(mv).strip(),
                    "mvag_klasse": mv_group(mv) or "",
                    "betrag": val,
                })
            continue

        m = LVL_RE.match(a)
        if m:
            lvl = len(m.group(1))
            if lvl <= 4:
                path = path[: lvl - 1]
                path.append((m.group(1), b))
            continue

        if au.startswith("SUMME") or au.startswith("NETTOFINANZIERUNGSSALDO"):
            if "EINZAHLUNGEN" in au or "ERTR" in au:
                art = "EIN"
            elif "AUSZAHLUNGEN" in au or "AUFWENDUNGEN" in au:
                art = "AUS"
            elif "NETTOFINANZIERUNGSSALDO" in au:
                art = "SALDO"
            else:
                continue
            if not path:
                continue
            for hh, col in (("F", fh_col), ("E", eh_col)):
                if col is None or col >= len(r):
                    continue
                val = to_num(r[col])
                if val is None:
                    continue
                sums[(hh, art)] = sums.get((hh, art), 0.0) + val
    return facts, sums


def col_ok(r, col):
    return col < len(r)


def main():
    os.makedirs(OUT, exist_ok=True)
    all_facts = []
    for jahr, fname, sheet, js, hd in FILES:
        facts, sums = parse(jahr, fname, sheet, js, hd)
        all_facts.extend(facts)
        for hh in ("F", "E"):
            calc_aus = sum(f["betrag"] for f in facts if f["haushalt"] == hh and f["art"] == "AUS")
            calc_ein = sum(f["betrag"] for f in facts if f["haushalt"] == hh and f["art"] == "EIN")
            s_aus = sums.get((hh, "AUS"))
            s_ein = sums.get((hh, "EIN"))
            flag = ""
            if s_aus is not None:
                diff = calc_aus - s_aus
                flag = f" | Kontrolle AUS {diff/1e6:+.3f} Mio"
                if s_ein is not None:
                    flag += f" EIN {(calc_ein - s_ein)/1e6:+.3f} Mio"
            print(f"LVA {jahr} {hh}: AUS {calc_aus/1e6:9.2f}  EIN {calc_ein/1e6:9.2f}{flag}")

    cols = ["jahr", "haushalt", "art", "pfad", "ebene", "schluessel", "bezeichnung",
            "gruppe", "gruppenname", "ug", "ug_name", "abschnitt", "abschnitt_name",
            "detailbudget", "db_name", "finanzposition", "pos_text", "ansatz", "post", "mvag",
            "mvag_klasse", "betrag"]
    with open(os.path.join(OUT, "facts_lva_doppik.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(all_facts)
    print("Facts:", len(all_facts))


if __name__ == "__main__":
    main()
