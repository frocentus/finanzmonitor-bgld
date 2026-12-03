"""
Baut den konsolidierten Datensatz fuer Analyse und Dashboard.

Erzeugt in data/processed/:
  kennzahlen_jahre.csv       Gesamthaushalt je Jahr (LVA/NVA/RA)
  gruppen_zeitreihe.csv      Ausgaben/Einnahmen je Gruppe 0-9
  untergliederungen.csv      Detail (Untergliederung/Detailbudget/Ansatz) 2020-2026
  vermoegen_kennzahlen.csv   Bilanzkennzahlen 2020-2025
  abschnitte_kameral.csv     Abschnittsdetail 2016-2019
"""
import os

import pandas as pd

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")

GRUPPEN_NAMEN = {
    "0": "Vertretungskörper und Allgemeine Verwaltung",
    "1": "Öffentliche Ordnung und Sicherheit",
    "2": "Unterricht, Erziehung, Sport und Wissenschaft",
    "3": "Kunst, Kultur und Kultus",
    "4": "Soziale Wohlfahrt und Wohnbauförderung",
    "5": "Gesundheit",
    "6": "Straßen- und Wasserbau, Verkehr",
    "7": "Wirtschaftsförderung",
    "8": "Dienstleistungen",
    "9": "Finanzwirtschaft",
}
HHQ_KLASSE = {
    "op": {"10", "11", "12", "13", "14", "15", "16", "19",
           "20", "21", "22", "23", "24", "25", "26", "27", "29"},
    "inv": {"30", "31", "32", "33", "34", "35", "39", "40", "41", "42",
            "43", "44", "45", "49"},
    "fin": {"50", "51", "52", "53", "54", "55", "56", "57", "58", "59",
            "60", "61", "62", "63", "64", "65", "66", "67", "68", "69"},
}


def read(name):
    return pd.read_csv(os.path.join(PROC, name))


def pos_str(v):
    if pd.isna(v):
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


# ------------------------------------------------------------ Totals kameral
def kameral_querschnitt():
    df = read("pdf_querschnitt.csv")
    df["pos"] = df.position_nr.map(pos_str)
    out = {}
    for (typ, jahr), sub in df.groupby(["typ", "jahr"]):

        def get(nr, fallback=None):
            hit = sub[sub.pos == str(nr)]
            if len(hit) and not pd.isna(hit.iloc[0]["summe_ord_ao"]):
                return float(hit.iloc[0]["summe_ord_ao"])
            if fallback:
                return sum(get(c) or 0.0 for c in fallback)
            return None

        def lab(keyword):
            hit = sub[sub.bezeichnung.str.upper().str.contains(keyword, na=False)]
            return float(hit.iloc[0]["summe_ord_ao"]) if len(hit) else None

        if typ == "LVA":
            vals = dict(op_ein=get("19"), op_aus=get("29"),
                        inv_ein=get("39", ["30", "31", "32", "33", "34", "35"]),
                        inv_aus=get("49", ["40", "41", "42", "43", "44", "45"]),
                        fin_ein=get("59", ["50", "51", "52", "53", "54", "55", "56", "57", "58"]),
                        fin_aus=get("69", ["60", "61", "62", "63", "64", "65", "66", "67", "68"]))
        else:
            vals = dict(op_ein=lab("SUMME: LAUFENDE EINNAHMEN"),
                        op_aus=lab("SUMME: LAUFENDE AUSGABEN"),
                        inv_ein=lab("SUMME: VERMÖGENSGEBARUNG - EINNAHMEN"),
                        inv_aus=lab("SUMME: VERMÖGENSGEBARUNG - AUSGABEN"),
                        fin_ein=lab("SUMME: FINANZTRANSAKTIONEN - EINNAHMEN"),
                        fin_aus=lab("SUMME: FINANZTRANSAKTIONEN - AUSGABEN"))
        out[(typ, int(jahr))] = vals
    return out


# ------------------------------------------------------------ Totals Doppik
def doppik_aggregates(lva, ra):
    res = {}

    def split(df):
        d = df[df.haushalt == "F"]
        g = d.groupby(["art", "mvag_klasse"])["betrag"].sum()
        get = lambda a, k: float(g.get((a, k), 0.0))
        return dict(op_ein=get("EIN", "op"), op_aus=get("AUS", "op"),
                    inv_ein=get("EIN", "inv"), inv_aus=get("AUS", "inv"),
                    fin_ein=get("EIN", "fin"), fin_aus=get("AUS", "fin"))

    for jahr, sub in lva.groupby("jahr"):
        d = split(sub)
        e = sub[sub.haushalt == "E"]
        d["eh_ein"] = float(e[e.art == "EIN"]["betrag"].sum())
        d["eh_aus"] = float(e[e.art == "AUS"]["betrag"].sum())
        res[("LVA", int(jahr))] = d
    for jahr, sub in ra.groupby("jahr"):
        for stand, typ in (("VA", "NVA"), ("RA", "RA")):
            d = split(sub[sub.stand == stand])
            e = sub[(sub.stand == stand) & (sub.haushalt == "E")]
            d["eh_ein"] = float(e[e.art == "EIN"]["betrag"].sum())
            d["eh_aus"] = float(e[e.art == "AUS"]["betrag"].sum())
            res[(typ, int(jahr))] = d
    return res


# ------------------------------------------------------------ Gruppen
def gruppen_aus_pdf():
    df = read("pdf_gruppen_kameral.csv")
    df = df.drop_duplicates(["typ", "jahr", "haushalt", "richtung", "gruppe"])
    recs = []
    for (typ, jahr, richtung, gruppe), sub in df.groupby(["typ", "jahr", "richtung", "gruppe"]):
        if typ == "LVA":
            recs.append({"jahr": int(jahr), "typ": "LVA", "richtung": richtung,
                         "gruppe": str(gruppe), "betrag": float(sub["voranschlag"].sum()),
                         "quelle": "PDF Gruppenübersicht"})
        else:
            recs.append({"jahr": int(jahr), "typ": "RA", "richtung": richtung,
                         "gruppe": str(gruppe), "betrag": float(sub["ist"].sum()),
                         "quelle": "PDF Gliederung nach Gruppen"})
            recs.append({"jahr": int(jahr), "typ": "NVA", "richtung": richtung,
                         "gruppe": str(gruppe), "betrag": float(sub["voranschlag"].sum()),
                         "quelle": "PDF Gliederung nach Gruppen (Gesamtvoranschlag)"})
    return pd.DataFrame(recs)


def gruppen_aus_kameral_facts():
    """Nur 2018/2019: die RA-Extrakte enthalten LVA, NVA und RA vollstaendig
    (ordentlicher + ausserordentlicher Haushalt) je Gruppe."""
    k = read("facts_kameral.csv")
    k = k[(k.datei.isin(["RA2018", "RA2019"])) & (k.teil.isin(["ord", "ao"]))]
    recs = []
    for (jahr, stand, richtung, gruppe), sub in k.groupby(["jahr", "stand", "richtung", "gruppe"]):
        recs.append({"jahr": int(jahr), "typ": stand, "richtung": richtung,
                     "gruppe": str(gruppe), "betrag": float(sub["betrag"].sum()),
                     "quelle": "Positionsextrakt (ord+ao)"})
    return pd.DataFrame(recs)


def gruppen_doppik(lva, ra):
    recs = []
    for jahr, sub in lva.groupby("jahr"):
        d = sub[sub.haushalt == "F"]
        for richtung, art in (("AUS", "AUS"), ("EIN", "EIN")):
            for g, v in d[d.art == art].groupby("gruppe")["betrag"].sum().items():
                recs.append({"jahr": int(jahr), "typ": "LVA", "richtung": richtung,
                             "gruppe": str(g), "betrag": float(v),
                             "quelle": "Detailbudget (FHH)"})
    for jahr, sub in ra.groupby("jahr"):
        for stand, typ in (("VA", "NVA"), ("RA", "RA")):
            d = sub[(sub.stand == stand) & (sub.haushalt == "F")]
            for richtung, art in (("AUS", "AUS"), ("EIN", "EIN")):
                for g, v in d[d.art == art].groupby("gruppe")["betrag"].sum().items():
                    recs.append({"jahr": int(jahr), "typ": typ, "richtung": richtung,
                                 "gruppe": str(g), "betrag": float(v),
                                 "quelle": "Voranschlagsvergleichsrechnung"})
    return pd.DataFrame(recs)


def main():
    kam = kameral_querschnitt()
    lva = read("facts_lva_doppik.csv")
    ra = read("facts_ra_doppik.csv")
    dop = doppik_aggregates(lva, ra)

    # ---------------- Kennzahlen
    rows = []
    for (typ, jahr), d in kam.items():
        ein = sum(v for k, v in d.items() if k.endswith("_ein") and v)
        aus = sum(v for k, v in d.items() if k.endswith("_aus") and v)
        rows.append({"jahr": jahr, "typ": typ, "system": "kameral",
                     **{k: (round(v, 2) if v else 0.0) for k, v in d.items()},
                     "eh_ein": None, "eh_aus": None,
                     "ein_total": ein, "aus_total": aus,
                     "ein_op_inv": (d["op_ein"] or 0) + (d["inv_ein"] or 0),
                     "aus_op_inv": (d["op_aus"] or 0) + (d["inv_aus"] or 0)})
    for (typ, jahr), d in dop.items():
        ein = d["op_ein"] + d["inv_ein"] + d["fin_ein"]
        aus = d["op_aus"] + d["inv_aus"] + d["fin_aus"]
        rows.append({"jahr": jahr, "typ": typ, "system": "doppik", **d,
                     "ein_total": ein, "aus_total": aus,
                     "ein_op_inv": d["op_ein"] + d["inv_ein"],
                     "aus_op_inv": d["op_aus"] + d["inv_aus"]})
    kz = pd.DataFrame(rows).sort_values(["jahr", "typ"]).reset_index(drop=True)
    # Ergebnisrechnung 2020/2021: die amtlichen RA-PDFs weichen von den
    # Voranschlagsvergleichsrechnungen ab (Nachtraegliche Korrekturen) -> PDF-Werte
    erg = os.path.join(PROC, "ergebnisrechnung_pdf.csv")
    if os.path.exists(erg):
        e = pd.read_csv(erg)
        for _, r in e.iterrows():
            maske = (kz.jahr == int(r.jahr)) & (kz.typ == "RA")
            if not maske.any():
                continue
            kz.loc[maske, "eh_ein"] = float(r.ertraege)
            kz.loc[maske, "eh_aus"] = float(r.aufwendungen)
        print("Ergebnisrechnung aus RA-PDF übernommen für:",
              ", ".join(str(int(j)) for j in e.jahr))
    kz["saldo_total"] = kz.ein_total - kz.aus_total
    kz["saldo_op_inv"] = kz.ein_op_inv - kz.aus_op_inv
    kz["nettoergebnis"] = kz.eh_ein - kz.eh_aus
    kz.to_csv(os.path.join(PROC, "kennzahlen_jahre.csv"), index=False, encoding="utf-8")

    # ---------------- Gruppen
    parts = [
        gruppen_aus_pdf(),
        gruppen_aus_kameral_facts(),
        gruppen_doppik(lva, ra),
    ]
    g = pd.concat(parts, ignore_index=True)
    # Priorisierung: LVA/RA aus den detaillierten Quellen, NVA ebenso
    prio = {"Detailbudget (FHH)": 0, "Voranschlagsvergleichsrechnung": 0,
            "Positionsextrakt (ord+ao)": 1,
            "PDF Gruppenübersicht": 2, "PDF Gliederung nach Gruppen": 2,
            "PDF Gliederung nach Gruppen (Gesamtvoranschlag)": 3}
    g["prio"] = g.quelle.map(prio).fillna(9)
    g = (g.sort_values(["prio"]).drop_duplicates(["jahr", "typ", "richtung", "gruppe"], keep="first")
         .drop(columns=["prio"]).sort_values(["jahr", "typ", "richtung", "gruppe"]))
    g["gruppenname"] = g.gruppe.map(GRUPPEN_NAMEN)
    g.to_csv(os.path.join(PROC, "gruppen_zeitreihe.csv"), index=False, encoding="utf-8")

    # ---------------- Untergliederungen (Doppik): Positionen auf UG-Ebene verdichten
    un = lva[lva.ebene == 4].copy()
    un = (un.groupby(["jahr", "haushalt", "art", "mvag_klasse", "gruppe", "gruppenname",
                      "ug", "ug_name"], as_index=False)["betrag"].sum())
    un.to_csv(os.path.join(PROC, "untergliederungen.csv"), index=False, encoding="utf-8")

    # ---------------- Abschnitte kameral
    k = read("facts_kameral.csv")
    k = k[(k.datei.isin(["RA2018", "RA2019"])) & (k.stand == "RA") & (k.teil.isin(["ord", "ao"]))]
    ka = (k.groupby(["jahr", "richtung", "abschnitt", "abschnittname", "gruppe"],
                    as_index=False)["betrag"].sum())
    ka["klasse"] = k.groupby(["jahr", "richtung", "abschnitt", "abschnittname", "gruppe"])["hhq"] \
        .apply(lambda s: _klasse(set(s.astype(str).str.zfill(2)))).values
    ka.to_csv(os.path.join(PROC, "abschnitte_kameral.csv"), index=False, encoding="utf-8")

    # ---------------- Vermoegen
    v = read("vermoegensrechnung.csv")
    picks = {
        "Summe Aktiva": ("label", "Summe Aktiva"),
        "Summe Passiva": ("label", "Summe Passiva"),
        "Nettovermögen": ("position", "C"),
        "Langfristige Finanzschulden": ("code", "1411"),
        "Kurzfristige Finanzschulden": ("code", "1511"),
        "Sachanlagen": ("position", "A.II"),
        "Beteiligungen": ("position", "A.IV"),
        "Liquide Mittel": ("position", "B.III"),
        "Ausgegebene Darlehen (langfristig)": ("code", "1062"),
        "Langfristige Rückstellungen": ("position", "E.III"),
        "Kurzfristige Fremdmittel": ("position", "F"),
        "Investitionszuschüsse (Sonderposten)": ("position", "D.I"),
        "Kumuliertes Nettoergebnis": ("position", "C.II"),
        "Saldo der Eröffnungsbilanz": ("position", "C.I"),
    }
    vrows = []
    for jahr, sub in v.groupby("jahr"):
        for name, (kind, val) in picks.items():
            if kind == "code":
                hit = sub[sub.code.astype(str) == val]
            elif kind == "label":
                hit = sub[sub.bezeichnung.astype(str).str.startswith(val)]
            else:
                hit = sub[sub.position.astype(str) == val]
            if not len(hit):
                continue
            vrows.append({"jahr": int(jahr), "kennzahl": name,
                          "anfang": float(hit.iloc[0]["anfang"]),
                          "ende": float(hit.iloc[0]["ende"])})
    pd.DataFrame(vrows).to_csv(os.path.join(PROC, "vermoegen_kennzahlen.csv"),
                               index=False, encoding="utf-8")

    # ---------------- Report
    pd.set_option("display.width", 220)
    num = ["ein_total", "aus_total", "aus_op_inv", "saldo_total", "saldo_op_inv"]
    print((kz.set_index(["jahr", "typ"])[num] / 1e6).round(1))
    print("\nGruppen (AUS) Summe je Jahr/Typ:")
    p = g[g.richtung == "AUS"].pivot_table(index="jahr", columns="typ", values="betrag", aggfunc="sum")
    print((p / 1e6).round(1))


def _klasse(codes):
    for k, s in HHQ_KLASSE.items():
        if codes & s:
            return k
    return "?"


if __name__ == "__main__":
    main()
