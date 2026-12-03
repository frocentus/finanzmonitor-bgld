"""Berechnet die Kennzahlen des Landes Burgenland 2023-2025 fuer den Wirtschaftsbericht."""
import os

import pandas as pd

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")

E, A = 1e6, 1e6
D = {
    2023: dict(ertraege=1457.01, aufwand=1546.68, finanz=79.90, finanzertraege=26.70,
               personal=358.13, sach=195.70, transfer=912.58, afa=31.30, zinsen=22.60,
               instandhaltung=4.40, eigene_ertraege=119.50, ertragsanteile=724.90,
               bilanzsumme=2698.94, langfristig=2311.67, sachanlagen=902.76,
               beteiligungen=58.11, liquide=220.12, nettovermoegen=1221.06,
               investzuschuesse=36.07, finanzschulden=831.10, haftungen=1381.36,
               zuschuss_ges=403.70, bedienstete=7566, anlagen_zugaenge=23.91,
               anlagen_abgaenge=10.40, anlagen_afa=31.35),
    2024: dict(ertraege=1571.28, aufwand=1798.78, finanz=91.40, finanzertraege=27.20,
               personal=400.00, sach=162.70, transfer=1144.10, afa=31.70, zinsen=31.30,
               instandhaltung=5.30, eigene_ertraege=143.10, ertragsanteile=743.90,
               bilanzsumme=2466.12, langfristig=2272.33, sachanlagen=890.73,
               beteiligungen=134.18, liquide=17.72, nettovermoegen=1028.42,
               investzuschuesse=35.19, finanzschulden=796.60, haftungen=1557.34,
               zuschuss_ges=402.22, bedienstete=7980, anlagen_zugaenge=21.14,
               anlagen_abgaenge=2.64, anlagen_afa=29.08),
    2025: dict(ertraege=1666.77, aufwand=1900.87, finanz=87.60, finanzertraege=26.30,
               personal=412.30, sach=149.00, transfer=1249.40, afa=32.30, zinsen=22.60,
               instandhaltung=None, eigene_ertraege=None, ertragsanteile=None,
               bilanzsumme=2399.14, langfristig=2174.61, sachanlagen=870.99,
               beteiligungen=150.00, liquide=38.50, nettovermoegen=799.35,
               investzuschuesse=34.98, finanzschulden=960.70, haftungen=None,
               zuschuss_ges=424.20, bedienstete=None, anlagen_zugaenge=10.29,
               anlagen_abgaenge=2.54, anlagen_afa=30.51),
}


def kpi(d):
    ebit = (d["ertraege"] - d["finanzertraege"]) - (d["aufwand"] - d["finanz"])
    ebitda = ebit + d["afa"]
    fk = d["bilanzsumme"] - d["nettovermoegen"] - (d["investzuschuesse"] or 0)
    netto = d["finanzschulden"] - d["liquide"]
    return {
        "Bilanzsumme": d["bilanzsumme"],
        "Anlagenintensität (%)": d["langfristig"] / d["bilanzsumme"] * 100 if d["langfristig"] else None,
        "Nettovermögen": d["nettovermoegen"],
        "Eigenkapitalquote (%)": d["nettovermoegen"] / d["bilanzsumme"] * 100,
        "Wirtschaftliche EK-Quote (%)": ((d["nettovermoegen"] + (d["investzuschuesse"] or 0))
                                        / d["bilanzsumme"] * 100),
        "Finanzschulden": d["finanzschulden"],
        "Liquide Mittel": d["liquide"],
        "Nettoverschuldung": netto,
        "Nettoverschuldung/Erträge (%)": netto / d["ertraege"] * 100,
        "Verschuldungsgrad (FK/NV, x)": fk / d["nettovermoegen"],
        "Zinsaufwand": d["zinsen"],
        "Zinsaufwand/Erträge (%)": d["zinsen"] / d["ertraege"] * 100,
        "Erträge": d["ertraege"],
        "Aufwendungen": d["aufwand"],
        "EBITDA": ebitda,
        "EBIT": ebit,
        "Nettoergebnis": d["ertraege"] - d["aufwand"],
        "Personalaufwand": d["personal"],
        "Personalquote (% der Erträge)": d["personal"] / d["ertraege"] * 100,
        "Transferaufwand": d["transfer"],
        "Transferquote (% der Aufwendungen)": d["transfer"] / d["aufwand"] * 100,
        "Bedienstete": d["bedienstete"],
        "Erträge je Bediensteten (TEUR)": (d["ertraege"] * 1e6 / d["bedienstete"] / 1000
                                           if d["bedienstete"] else None),
        "Reinvestitionsquote (%)": (d["anlagen_zugaenge"] / d["anlagen_afa"] * 100
                                    if d["anlagen_afa"] else None),
        "Anlagenzugänge": d["anlagen_zugaenge"],
        "Abschreibungen Sachanlagen": d["anlagen_afa"],
        "Nettoinvestitionen": d["anlagen_zugaenge"] - d["anlagen_abgaenge"],
        "Zuschüsse an Gesellschaften": d["zuschuss_ges"],
        "Zuschussquote (% der Aufwendungen)": d["zuschuss_ges"] / d["aufwand"] * 100,
        "Kostendeckung eigene Erträge (%)": (d["eigene_ertraege"] / d["aufwand"] * 100
                                             if d["eigene_ertraege"] else None),
        "Kostendeckung inkl. Ertragsanteile (%)": ((d["eigene_ertraege"] + d["ertragsanteile"])
                                                   / d["aufwand"] * 100
                                                   if d["eigene_ertraege"] else None),
        "Haftungen": d["haftungen"],
        "Haftungsquote (% des Nettovermögens)": (d["haftungen"] / d["nettovermoegen"] * 100
                                                if d["haftungen"] else None),
        "Instandhaltung": d["instandhaltung"],
        "Instandhaltungsintensität (%)": (d["instandhaltung"] / d["sachanlagen"] * 100
                                          if d["instandhaltung"] else None),
    }


if __name__ == "__main__":
    k = {j: kpi(v) for j, v in D.items()}
    groessen = ("Bilanzsumme", "Nettovermögen", "Finanzschulden", "Liquide Mittel",
                "Nettoverschuldung", "Zinsaufwand", "Erträge", "Aufwendungen", "EBITDA",
                "EBIT", "Nettoergebnis", "Personalaufwand", "Transferaufwand",
                "Reinvestitionsquote (%)", "Anlagenzugänge", "Abschreibungen Sachanlagen",
                "Nettoinvestitionen", "Zuschüsse an Gesellschaften", "Haftungen",
                "Instandhaltung", "Bedienstete", "Erträge je Bediensteten (TEUR)")

    print(f"{'Kennzahl':<42}{'2024':>12}{'2023':>12}{'2025':>12}")
    for name in k[2024]:
        a, b, c = k[2024].get(name), k[2023].get(name), k[2025].get(name)
        fmt = "{:12.2f}" if name in ("Verschuldungsgrad (FK/NV, x)",) else "{:12.1f}"
        sa = fmt.format(a) if a is not None else f"{'–':>12}"
        sb = fmt.format(b) if b is not None else f"{'–':>12}"
        sc = fmt.format(c) if c is not None else f"{'–':>12}"
        print(f"{name:<42}{sa}{sb}{sc}")

    rows = [{"kennzahl": n, "w2024": k[2024].get(n), "w2023": k[2023].get(n),
             "w2025": k[2025].get(n)} for n in k[2024]]
    pd.DataFrame(rows).to_csv(os.path.join(PROC, "kennzahlen_land.csv"),
                              index=False, encoding="utf-8")
    print("\n-> data/processed/kennzahlen_land.csv")
