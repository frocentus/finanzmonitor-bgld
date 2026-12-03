"""
Berechnet die Kennzahlen fuer den Wirtschaftsbericht des Landesholding-Konzerns
2024 (Datenquelle: Konzernabschluss 2024, geprueft; Vorjahreswerte 2023).
"""
import csv
import os

ROOT = os.getcwd()
OUT = os.path.join(ROOT, "data", "processed", "kennzahlen_konzern_2024.csv")

D24 = dict(
    bilanzsumme=3_611_524_344.65, anlagevermoegen=2_543_469_073.98,
    sachanlagen=2_027_868_487.87, immaterielle=88_110_857.88, finanzanlagen=427_489_728.23,
    umlaufvermoegen=1_037_901_657.35, liquide=172_473_497.96,
    eigenkapital=245_869_950.22, fremdanteile=221_121_616.43,
    baukostenzuschuesse=166_902_188.24, investitionszuschuesse=319_742_046.56,
    rueckstellungen=421_782_058.26, verbindlichkeiten=2_437_590_484.39,
    anleihen=582_300_000.00, bankverbindlichkeiten=1_110_722_938.14,
    rap=19_637_616.98,
    forderungen_land=202_505_921.30, verbindlichkeiten_land=17_090_721.22,
    umsatz=1_578_027_369.34, bestandsveraenderung=52_108_393.14,
    aktivierte_eigenleistungen=20_336_480.21, sonstige_ertraege=146_300_371.64,
    material=-800_624_637.45, personal=-521_977_510.54, abschreibungen=-143_487_244.76,
    sonstige_aufwendungen=-219_883_478.20, betriebserfolg=110_799_743.37,
    zinsen=-62_536_100.55, steuern=-13_889_185.15,
    jahresueberschuss=64_244_925.61, ergebnis_nach_fremdanteilen=9_411_218.74,
    sach_zugaenge=420_366_618.67, sach_abgaenge=51_237_648.15,
    sach_afa_zugang=130_497_271.80, sach_afa_ende=1_756_832_924.57,
    sach_ahk_ende=3_784_701_412.45,
    immat_zugaenge=5_338_851.90, immat_abgaenge=621_956.45,
    koepfe=7335, vzae=6152,
    haftungsverhaeltnisse=27_200_000.0,
)
D23 = dict(
    bilanzsumme=3_197_988_000.0, anlagevermoegen=2_259_328_000.0,
    sachanlagen=1_773_510_647.01, liquide=271_992_000.0,
    eigenkapital=208_108_000.0, fremdanteile=192_771_000.0,
    baukostenzuschuesse=170_998_000.0, investitionszuschuesse=323_169_000.0,
    rueckstellungen=378_140_000.0, verbindlichkeiten=2_101_196_000.0,
    anleihen=609_700_000.0, bankverbindlichkeiten=826_054_000.0, rap=16_377_000.0,
    umsatz=1_411_666_000.0, bestandsveraenderung=54_769_000.0,
    aktivierte_eigenleistungen=20_556_000.0,
    material=-735_941_000.0, personal=-430_150_000.0, abschreibungen=-114_541_000.0,
    sonstige_aufwendungen=-215_137_000.0, betriebserfolg=79_155_000.0,
    zinsen=-58_177_000.0, steuern=-17_587_000.0,
    jahresueberschuss=27_726_000.0, ergebnis_nach_fremdanteilen=16_006_000.0,
    sach_afa_ende=1_591_437_625.27, sach_ahk_ende=3_364_948_272.29,
    koepfe=6633, vzae=5532,
    haftungsverhaeltnisse=10_365_000.0,
)


def div(a, b):
    try:
        return a / b if b else None
    except TypeError:
        return None


def kpi(d):
    ebitda = d["betriebserfolg"] - d["abschreibungen"]
    leistung = d["umsatz"] + d["bestandsveraenderung"] + d["aktivierte_eigenleistungen"]
    wirt_ek = d["eigenkapital"] + d["baukostenzuschuesse"] + d["investitionszuschuesse"]
    fk = d["rueckstellungen"] + d["verbindlichkeiten"] + d["rap"]
    finanzschulden = d["anleihen"] + d["bankverbindlichkeiten"]
    netto = finanzschulden - d["liquide"]
    laufende_aufw = (-d["material"] - d["personal"] - d["sonstige_aufwendungen"]
                     - d["abschreibungen"])
    op_cf = ebitda + d["steuern"]
    nettoinvest = (d.get("sach_zugaenge", 0.0) + d.get("immat_zugaenge", 0.0)
                   - d.get("sach_abgaenge", 0.0) - d.get("immat_abgaenge", 0.0))
    return {
        "Bilanzsumme": d["bilanzsumme"],
        "Anlageintensität (%)": div(d["anlagevermoegen"], d["bilanzsumme"]) * 100 if div(d["anlagevermoegen"], d["bilanzsumme"]) else None,
        "EK-Quote bilanziell (%)": div(d["eigenkapital"], d["bilanzsumme"]) * 100,
        "EK-Quote ohne Fremdanteile (%)": div(d["eigenkapital"] - d["fremdanteile"], d["bilanzsumme"]) * 100,
        "Wirtschaftliche EK-Quote (%)": div(wirt_ek, d["bilanzsumme"]) * 100,
        "Finanzschulden brutto": finanzschulden,
        "Nettoverschuldung": netto,
        "Verschuldungsgrad FK/EK (x)": div(fk, d["eigenkapital"]),
        "Verschuldungsgrad FK/wirtsch. EK (x)": div(fk, wirt_ek),
        "EBITDA": ebitda,
        "EBITDA-Marge (%)": div(ebitda, d["umsatz"]) * 100,
        "EBIT (Betriebserfolg)": d["betriebserfolg"],
        "EBIT-Marge (%)": div(d["betriebserfolg"], d["umsatz"]) * 100,
        "Jahresüberschuss": d["jahresueberschuss"],
        "Ergebnis nach Fremdanteilen": d["ergebnis_nach_fremdanteilen"],
        "Zinsdeckungsgrad (x)": div(d["betriebserfolg"], -d["zinsen"]),
        "Fiktive Schuldentilgungsdauer (Jahre)": div(netto, ebitda),
        "Personalquote (%)": div(-d["personal"], leistung) * 100,
        "Umsatz je VZÄ (TEUR)": div(d["umsatz"], d["vzae"]) / 1000 if div(d["umsatz"], d["vzae"]) else None,
        "Mitarbeiter (Köpfe)": d["koepfe"],
        "Mitarbeiter (VZÄ)": d["vzae"],
        "Gesamtleistung": leistung,
        "Reinvestitionsquote (%)": div(d.get("sach_zugaenge"), d.get("sach_afa_zugang")) * 100 if div(d.get("sach_zugaenge"), d.get("sach_afa_zugang")) else None,
        "Anlagenabnutzungsgrad (%)": div(d["sach_afa_ende"], d["sach_ahk_ende"]) * 100,
        "Operativer Cashflow (Näherung)": op_cf,
        "Nettoinvestitionen": nettoinvest or None,
        "Investitionsdeckungsgrad (%)": div(op_cf, nettoinvest) * 100 if nettoinvest else None,
        "Kostendeckungsgrad Markt (%)": div(d["umsatz"], laufende_aufw) * 100,
        "Haftungsquote zu EK (%)": div(d["haftungsverhaeltnisse"], d["eigenkapital"]) * 100,
        "Abschreibungsquote (%)": div(-d["abschreibungen"], d["umsatz"]) * 100,
        "Materialaufwandsquote (%)": div(-d["material"], leistung) * 100,
        "Forderungen gg. Land": d.get("forderungen_land"),
        "Verbindlichkeiten gg. Land": d.get("verbindlichkeiten_land"),
    }


def main():
    a, b = kpi(D24), kpi(D23)
    zeilen = []
    print(f"{'Kennzahl':<44}{'2024':>14}{'2023':>14}{'Delta':>12}")
    for k in a:
        va, vb = a[k], b.get(k)
        if va is None:
            continue
        if vb is None:
            ds = "n/v"
            sa = f"{va/1e6:,.1f}" if abs(va) > 1e5 else f"{va:,.1f}"
            print(f"{k:<44}{sa:>14}{'–':>14}{ds:>12}")
            zeilen.append({"kennzahl": k, "wert_2024": va, "wert_2023": None})
            continue
        if abs(va) > 1e5:
            ds = f"{(va / vb - 1) * 100:+.1f} %"
            print(f"{k:<44}{va/1e6:>14.1f}{vb/1e6:>14.1f}{ds:>12}")
        else:
            ds = f"{va - vb:+.2f}"
            print(f"{k:<44}{va:>14.2f}{vb:>14.2f}{ds:>12}")
        zeilen.append({"kennzahl": k, "wert_2024": va, "wert_2023": vb})

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["kennzahl", "wert_2024", "wert_2023"])
        w.writeheader()
        w.writerows(zeilen)
    print("\n->", OUT)


if __name__ == "__main__":
    main()
