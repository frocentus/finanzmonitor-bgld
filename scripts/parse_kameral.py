"""
Parser der kameralen Extrakt-XLSX (2016-2019).

"Haushaltshinweis" der Extrakte bedeutet:
   1 = Ausgaben ordentlicher Haushalt      2 = Einnahmen ordentlicher Haushalt
   5 = Ausgaben ausserordentlicher HH      6 = Einnahmen ausserordentlicher HH
   7 = Ausgaben Fonds                      8 = Einnahmen Fonds
   A = Ausgaben Teilrechnungsabschluesse   E = Einnahmen Teilrechnungsabschluesse

Quellen:
  LVA/2018/LVA_18.xlsx       -> LVA 2018, LVA 2017, RA 2016 (nur ordentlicher HH)
  LVA/2019/VA-Extrakt...     -> LVA 2019, LVA 2018, RA 2017 (nur ordentlicher HH)
  RA/2018/...                -> RA 2018 (Ist), NVA 2018 (Gesamtvoranschlag),
                                LVA 2018 (Voranschlag)
  RA/2019/...                -> RA 2019, NVA 2019, LVA 2019

Ausgabe: data/processed/facts_kameral.csv
  jahr,quelle(LVA/RA),stand(LVA/NVA/RA),teil(ord/ao/fonds/ta),richtung(AUS/EIN),
  gruppe,gruppenname,abschnitt,abschnittname,hhq,ansatz,post,bezeichnung,betrag
"""
import csv
import os

import openpyxl

ROOT = os.getcwd()
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "processed")

SOURCES = [
    ("LVA/2018/Landesvoranschlag__LVA_18.xlsx", "LVA2018", {
        14: ("LVA", "LVA", 2018), 15: ("LVA", "LVA", 2017), 16: ("RA", "RA", 2016)}),
    ("LVA/2019/VA_Extrakt__VA-Extrakt-2019_Refneu.xlsx", "LVA2019", {
        14: ("LVA", "LVA", 2019), 15: ("LVA", "LVA", 2018), 16: ("RA", "RA", 2017)}),
    ("RA/2018/Veroeffentlichung__RA_2018_Veroeffentlichung.xlsx", "RA2018", {
        20: ("LVA", "LVA", 2018), 22: ("LVA", "NVA", 2018), 18: ("RA", "RA", 2018)}),
    ("RA/2019/Aufstellung__Aufstellung_zum_RA_2019.xlsx", "RA2019", {
        20: ("LVA", "LVA", 2019), 22: ("LVA", "NVA", 2019), 18: ("RA", "RA", 2019)}),
]

HH_MAP = {
    "1": ("ord", "AUS"), "2": ("ord", "EIN"),
    "5": ("ao", "AUS"), "6": ("ao", "EIN"),
    "7": ("fonds", "AUS"), "8": ("fonds", "EIN"),
    "A": ("ta", "AUS"), "E": ("ta", "EIN"),
}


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


def parse(rel, datei, colmap):
    wb = openpyxl.load_workbook(os.path.join(RAW, *rel.split("/")), data_only=True, read_only=True)
    ws = wb[[s for s in wb.sheetnames if not s.startswith("_com")][0]]
    rows = ws.iter_rows(values_only=True)
    header = next(rows)
    idx = {}
    for i, h in enumerate(header):
        if h is None:
            continue
        idx.setdefault(str(h).strip(), i)

    def find(*names):
        for n in names:
            for key, i in idx.items():
                if key.lower().startswith(n.lower()):
                    return i
        return None

    c_hh = find("Haushaltshinweis")
    c_ansatz = find("Ansatz")
    c_post = find("Post")
    c_bez = find("Bezeichnung")
    c_grp = idx.get("Gruppe")
    c_grpname = find("Bezeichnung der Gruppe", "Bezeichnung Gruppe", "Bezeichung der Gruppe")
    c_abs = find("Abschnitt")
    c_absname = find("Bezeichnung HHQ", "Bez.HHQ", "Bezeichnung HHQ")
    c_hhq = find("Haushaltsquerschnitt")

    facts = []
    for r in rows:
        if not r or r[0] is None:
            continue
        code = str(r[c_hh] if c_hh is not None else "").strip().upper()
        if code not in HH_MAP:
            continue
        teil, richtung = HH_MAP[code]
        raw_grp = r[c_grp] if c_grp is not None else None
        if raw_grp is None or str(raw_grp).strip() == "":
            continue
        if isinstance(raw_grp, float) and raw_grp.is_integer():
            raw_grp = int(raw_grp)
        grp = str(raw_grp).strip()
        if not grp.isdigit():
            # manche Extrakte fuehren in der Spalte den Gruppennamen
            name_to_no = {
                "VERTRETUNGSKÖRPER UND ALLGEM.VERWALTUNG": "0",
                "ÖFFENTLICHE ORDNUNG UND SICHERHEIT": "1",
                "UNTERRICHT,ERZIEHUNG,SPORT U.WISSENSCH.": "2",
                "KUNST, KULTUR UND KULTUS": "3",
                "SOZIALE WOHLFAHRT UND WOHNBAUFÖRDERUNG": "4",
                "GESUNDHEIT": "5",
                "STRASSEN- UND WASSERBAU, VERKEHR": "6",
                "WIRTSCHAFTSFÖRDERUNG": "7",
                "DIENSTLEISTUNGEN": "8",
                "FINANZWIRTSCHAFT": "9",
            }
            grp = name_to_no.get(grp.upper(), "")
            if not grp:
                continue
        base = {
            "datei": datei, "teil": teil, "richtung": richtung, "gruppe": grp,
            "gruppenname": (str(r[c_grpname] or "").strip() if c_grpname is not None else ""),
            "abschnitt": str(r[c_abs] or "").strip() if c_abs is not None else "",
            "abschnittname": (str(r[c_absname] or "").strip() if c_absname is not None else ""),
            "hhq": str(r[c_hhq] or "").strip() if c_hhq is not None else "",
            "ansatz": str(r[c_ansatz] or "").strip() if c_ansatz is not None else "",
            "post": str(r[c_post] or "").strip() if c_post is not None else "",
            "bezeichnung": str(r[c_bez] or "").strip() if c_bez is not None else "",
        }
        for col, (quelle, stand, jahr) in colmap.items():
            val = to_num(r[col]) if col < len(r) else None
            if val is None:
                continue
            rec = dict(base)
            rec.update({"jahr": jahr, "quelle": quelle, "stand": stand, "betrag": val})
            facts.append(rec)
    wb.close()
    return facts


def main():
    os.makedirs(OUT, exist_ok=True)
    all_facts = []
    for rel, datei, colmap in SOURCES:
        facts = parse(rel, datei, colmap)
        all_facts.extend(facts)
        for (quelle, stand, jahr) in sorted(set(colmap.values()), key=lambda x: -x[2]):
            sub = [f for f in facts if f["jahr"] == jahr and f["stand"] == stand]
            aus = sum(f["betrag"] for f in sub if f["richtung"] == "AUS" and f["teil"] in ("ord", "ao"))
            ein = sum(f["betrag"] for f in sub if f["richtung"] == "EIN" and f["teil"] in ("ord", "ao"))
            print(f"{rel.split('/')[-1][:30]:<30} {stand} {jahr}: AUS(ord+ao)={aus/1e6:9.2f} "
                  f"EIN(ord+ao)={ein/1e6:9.2f}  Zeilen={len(sub)}")

    cols = ["jahr", "datei", "quelle", "stand", "teil", "richtung", "gruppe", "gruppenname",
            "abschnitt", "abschnittname", "hhq", "ansatz", "post", "bezeichnung", "betrag"]
    with open(os.path.join(OUT, "facts_kameral.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(all_facts)
    print("Facts:", len(all_facts))


if __name__ == "__main__":
    main()
