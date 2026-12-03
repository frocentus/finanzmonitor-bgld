"""
Parst die Vermoegensrechnungen (RA 2020-2025).

Ausgabe: data/processed/vermoegensrechnung.csv
  jahr,ebene,position,bezeichnung,seite(aktiva/passiva),code,anfang,ende
"""
import csv
import os
import re

import openpyxl

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw", "RA")
OUT = os.path.join(ROOT, "data", "processed")

FILES = [
    (2020, "2020", "Vermoegensrechnung__Vermoegensrechnung_Veroeffentlichung.xlsx"),
    (2021, "2021", "Vermoegensrechnung__Vermoegensrechnung_Veroeffentlichung.xlsx"),
    (2022, "2022", "Vermoegensrechnung__Vermoegensrechnung.xlsx"),
    (2023, "2023", "Vermoegensrechnung__Vermoegensrechnung.xlsx"),
    (2024, "2024", "Vermoegensrechnung__Vermoegensrechnung_2024.xlsx"),
    (2025, "2025", "Vermoegensrechnung__Vermoegensrechnung_2025.xlsx"),
]

NUM = re.compile(r"^-?\d+(?:\.\d+)?$")


def to_num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace("\u00a0", "").replace(" ", "")
    if s in ("", "-"):
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def main():
    os.makedirs(OUT, exist_ok=True)
    rows_out = []
    for jahr, sub, fname in FILES:
        path = os.path.join(RAW, sub, fname)
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        name = "VHH" if "VHH" in wb.sheetnames else None
        if name is None:
            cands = [s for s in wb.sheetnames if not s.startswith("_com")]
            name = "Gesamt" if "Gesamt" in cands else cands[0]
        rows = [list(r) for r in wb[name].iter_rows(values_only=True)]
        wb.close()

        # Spalten fuer Anfangs-/Endbestand anhand der Kopfzeile finden
        head_idx = None
        for i, r in enumerate(rows[:5]):
            joined = " ".join(str(c) for c in r if c)
            if "Anfangsbestand" in joined or "Endbestand" in joined:
                head_idx = i
                break
        heads = [str(c) if c else "" for c in rows[head_idx]] if head_idx is not None else []
        col_a = next((i for i, h in enumerate(heads) if "Anfangsbestand" in h), 4)
        col_e = next((i for i, h in enumerate(heads) if "Endbestand" in h), 5)

        seite = "aktiva"
        for r in rows:
            cells = ["" if c is None else str(c).strip() for c in r]
            joined = " ".join(cells).upper()
            if "PASSIVA" in joined and "AKTIVA" not in joined:
                seite = "passiva"
            pos = cells[1] if len(cells) > 1 else ""
            bez = cells[2] if len(cells) > 2 else ""
            code = cells[3] if len(cells) > 3 else ""
            if not bez:
                continue
            anfang = to_num(r[col_a]) if col_a < len(r) else None
            ende = to_num(r[col_e]) if col_e < len(r) else None
            if anfang is None and ende is None:
                continue
            rows_out.append({
                "jahr": jahr, "ebene": cells[0], "position": pos, "bezeichnung": bez,
                "seite": seite, "code": code, "anfang": anfang, "ende": ende,
            })
        print(f"{jahr}: {len(rows_out)} kumulierte Zeilen (Sheet {name})")

    # 2021 stellt die Passiva mit negativem Vorzeichen dar -> vereinheitlichen
    import collections
    summen = collections.defaultdict(dict)
    for r in rows_out:
        if str(r["bezeichnung"]).startswith("Summe Passiva"):
            summen[r["jahr"]]["passiva"] = r["ende"]
    for r in rows_out:
        p = summen.get(r["jahr"], {}).get("passiva")
        if p is not None and p < 0 and r["seite"] == "passiva":
            r["anfang"] = -r["anfang"] if r["anfang"] is not None else None
            r["ende"] = -r["ende"] if r["ende"] is not None else None

    # Vorzeichenfehler einzelner Jahre korrigieren: wenn der Schlussbestand dem
    # Eroeffnungsbestand des Folgejahres mit umgekehrtem Vorzeichen entspricht,
    # wird der Wert übernommen (2022: kumuliertes Nettoergebnis positiv dargestellt).
    schluessel = ("position", "code", "bezeichnung", "seite")
    anfang_je_jahr = {}
    for r in rows_out:
        anfang_je_jahr[(r["jahr"],) + tuple(str(r[k]) for k in schluessel)] = r["anfang"]
    korrigiert = 0
    for r in rows_out:
        key = (r["jahr"] + 1,) + tuple(str(r[k]) for k in schluessel)
        neu = anfang_je_jahr.get(key)
        if neu is None or r["ende"] is None:
            continue
        if abs(neu - r["ende"]) > 1.0 and abs(neu + r["ende"]) < 1.0:
            r["ende"] = neu
            korrigiert += 1
    print(f"  Vorzeichenkorrekturen aus Folgejahr: {korrigiert}")

    cols = ["jahr", "ebene", "position", "bezeichnung", "seite", "code", "anfang", "ende"]
    with open(os.path.join(OUT, "vermoegensrechnung.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows_out)
    print("Zeilen:", len(rows_out))


if __name__ == "__main__":
    main()
