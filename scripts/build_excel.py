"""
Erzeugt die Excel-Arbeitsmappe mit allen ausgewerteten Daten und Diagrammen.
"""
import json
import os

import pandas as pd
import xlsxwriter

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")
EXPORT = os.path.join(ROOT, "export")
OUT = os.path.join(EXPORT, "Burgenland_Finanzen_2016-2026.xlsx")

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

ROT = "#b3272d"
GRAU = "#5a6675"


def write_df(wb, name, df, fmts, title, note=None, freeze=(1, 0), col_widths=None):
    ws = wb.add_worksheet(name)
    ws.hide_gridlines(2)
    ws.write(0, 0, title, fmts["h1"])
    if note:
        ws.write(1, 0, note, fmts["note"])
    r0 = 3
    # Kopf
    for j, col in enumerate(df.columns):
        ws.write(r0, j, str(col), fmts["head"])
    for i, (_, row) in enumerate(df.iterrows(), start=r0 + 1):
        for j, col in enumerate(df.columns):
            v = row[col]
            if isinstance(v, (int, float)) and not pd.isna(v):
                ws.write_number(i, j, float(v), fmts["num"])
            else:
                ws.write_string(i, j, "" if pd.isna(v) else str(v), fmts["txt"])
    if freeze:
        ws.freeze_panes(r0 + 1, freeze[1])
    ws.set_column(0, 0, col_widths[0] if col_widths else 18)
    if col_widths:
        for j, w in enumerate(col_widths):
            ws.set_column(j, j, w)
    else:
        ws.set_column(1, len(df.columns) - 1, 16)
    ws.autofilter(r0, 0, r0 + len(df), len(df.columns) - 1)
    return ws


def main():
    os.makedirs(EXPORT, exist_ok=True)
    kz = pd.read_csv(os.path.join(PROC, "kennzahlen_jahre.csv"))
    g = pd.read_csv(os.path.join(PROC, "gruppen_zeitreihe.csv"))
    un = pd.read_csv(os.path.join(PROC, "untergliederungen.csv"))
    bil = pd.read_csv(os.path.join(PROC, "vermoegen_kennzahlen.csv"))
    abs_ = pd.read_csv(os.path.join(PROC, "abschnitte_kameral.csv"))

    wb = xlsxwriter.Workbook(OUT, {"nan_inf_to_errors": True})
    fmt = {
        "h1": wb.add_format({"bold": True, "font_size": 15, "font_color": "#8c1c21"}),
        "note": wb.add_format({"italic": True, "font_color": GRAU, "font_size": 10}),
        "head": wb.add_format({"bold": True, "bg_color": "#f2f3f5", "border": 1,
                               "border_color": "#d9dde3", "text_wrap": True, "valign": "vcenter"}),
        "num": wb.add_format({"num_format": "#,##0.00", "font_size": 10}),
        "txt": wb.add_format({"font_size": 10}),
    }

    # ---------------------------------------------------------------- Kennzahlen
    k = kz.copy()
    k["system"] = k["system"].map({"kameral": "Kameralistik", "doppik": "VRV 2015"})
    cols = ["jahr", "typ", "system", "ein_total", "aus_total", "saldo_total",
            "ein_op_inv", "aus_op_inv", "saldo_op_inv", "op_ein", "op_aus",
            "inv_ein", "inv_aus", "fin_ein", "fin_aus", "eh_ein", "eh_aus", "nettoergebnis"]
    k = k[[c for c in cols if c in k.columns]]
    k.columns = ["Jahr", "Typ", "Rechnungssystem", "Einnahmen gesamt", "Ausgaben gesamt",
                 "Saldo gesamt", "Einnahmen ohne Finanzierungstätigkeit",
                 "Ausgaben ohne Finanzierungstätigkeit", "Saldo ohne Finanzierungstätigkeit",
                 "Laufende Einnahmen (op)", "Laufende Ausgaben (op)",
                 "Investive Einnahmen", "Investive Ausgaben",
                 "Finanztransaktionen Einnahmen", "Finanztransaktionen Ausgaben",
                 "Erträge (EHH)", "Aufwendungen (EHH)", "Nettoergebnis (EHH)"]
    ws = write_df(wb, "Kennzahlen", k, fmt,
                  "Land Burgenland – Kennzahlen des Gesamthaushalts 2016–2026 (EUR)",
                  "Typ: LVA = Landesvoranschlag, NVA = Nachtragsvoranschlag, RA = Rechnungsabschluss. "
                  "2016–2019 kameral, ab 2020 VRV 2015.",
                  col_widths=[7, 8, 15] + [18] * (len(k.columns) - 3))

    # Diagramme auf eigener Seite
    wsd = wb.add_worksheet("Diagramme")
    wsd.hide_gridlines(2)
    wsd.write(0, 0, "Diagramme", fmt["h1"])
    n = len(k)
    r0 = 4  # erste Datenzeile im Blatt Kennzahlen (0-basiert)
    ch = wb.add_chart({"type": "line"})
    for series, colname, color in [("Einnahmen", "Einnahmen gesamt", "#2e7d5b"),
                                   ("Ausgaben", "Ausgaben gesamt", ROT)]:
        col = k.columns.get_loc(colname)
        ch.add_series({
            "name": series,
            "categories": ["Kennzahlen", r0, 0, r0 + n - 1, 0],
            "values": ["Kennzahlen", r0, col, r0 + n - 1, col],
            "line": {"color": color, "width": 2.25},
            "marker": {"type": "circle", "size": 4},
        })
    ch.set_title({"name": "Einnahmen und Ausgaben gesamt (EUR)"})
    ch.set_y_axis({"num_format": "#,##0",
                   "major_gridlines": {"visible": True, "line": {"color": "#eeeeee"}}})
    ch.set_size({"width": 720, "height": 300})
    wsd.insert_chart("A3", ch)

    ch2 = wb.add_chart({"type": "column"})
    col = k.columns.get_loc("Saldo ohne Finanzierungstätigkeit")
    ch2.add_series({
        "name": "Saldo ohne Finanzierungstätigkeit",
        "categories": ["Kennzahlen", r0, 0, r0 + n - 1, 0],
        "values": ["Kennzahlen", r0, col, r0 + n - 1, col],
        "fill": {"color": "#6b5b95"},
    })
    ch2.set_title({"name": "Finanzierungssaldo ohne Finanzierungstätigkeit (EUR)"})
    ch2.set_y_axis({"num_format": "#,##0",
                    "major_gridlines": {"visible": True, "line": {"color": "#eeeeee"}}})
    ch2.set_size({"width": 720, "height": 300})
    wsd.insert_chart("A20", ch2)

    # gestapelte Ausgaben nach Gruppe (Rechnung)
    if "Ausgaben_RA" in wb.worksheets.__class__.__mro__[0].__name__ or True:
        try:
            ch3 = wb.add_chart({"type": "column", "subtype": "stacked"})
            ngr = 10
            for i in range(ngr):
                ch3.add_series({
                    "name": ["Ausgaben_RA", 4 + i, 1],
                    "categories": ["Ausgaben_RA", 3, 2, 3, 11],
                    "values": ["Ausgaben_RA", 4 + i, 2, 4 + i, 11],
                })
            ch3.set_title({"name": "Ausgaben nach Aufgabenbereichen – Rechnung (EUR)"})
            ch3.set_y_axis({"num_format": "#,##0",
                            "major_gridlines": {"visible": True, "line": {"color": "#eeeeee"}}})
            ch3.set_size({"width": 720, "height": 340})
            wsd.insert_chart("A37", ch3)
        except Exception as exc:  # noqa: BLE001
            print("Diagramm 3 übersprungen:", exc)

    # ---------------------------------------------------------------- Gruppen
    for typ, titel in [("RA", "Rechnung (Ist)"), ("LVA", "Landesvoranschlag"),
                       ("NVA", "Nachtragsvoranschlag")]:
        for richtung, rname in [("AUS", "Ausgaben"), ("EIN", "Einnahmen")]:
            sub = g[(g.typ == typ) & (g.richtung == richtung)]
            if sub.empty:
                continue
            piv = sub.pivot_table(index="gruppe", columns="jahr", values="betrag", aggfunc="sum")
            piv = piv.reindex([str(i) for i in range(10)])
            out = piv.reset_index()
            out.columns = ["Gruppe"] + [str(int(c)) for c in piv.columns]
            out.insert(1, "Bezeichnung", out["Gruppe"].map(GRUPPEN_NAMEN))
            out["Gruppe"] = out["Gruppe"].astype(int)
            write_df(wb, f"{rname}_{typ}", out, fmt,
                     f"{rname} nach Aufgabenbereichen – {titel} (EUR)",
                     "Gruppen 0–9 gemäß VRV- bzw. kameraler Gliederung.",
                     col_widths=[8, 46] + [15] * (len(out.columns) - 2))

    # ---------------------------------------------------------------- Untergliederungen
    for art, rname in [("AUS", "Auszahlungen"), ("EIN", "Einzahlungen")]:
        u = un[(un.art == art) & (un.haushalt == "F")]
        piv = u.pivot_table(index=["gruppe", "ug", "ug_name"], columns="jahr",
                            values="betrag", aggfunc="sum").reset_index()
        piv.columns = ["Gruppe", "UG", "Bezeichnung"] + [str(int(c)) for c in piv.columns[3:]]
        piv = piv.sort_values(["Gruppe", "UG"])
        write_df(wb, f"UG_{rname}", piv, fmt,
                 f"Untergliederungen – {rname} 2020–2026 (EUR)",
                 "VRV-Untergliederungen (2-stellig). Nur ab 2020 verfügbar.",
                 col_widths=[8, 7, 52] + [14] * (len(piv.columns) - 3))

    # ---------------------------------------------------------------- Abschnitte kameral
    a = abs_.copy()
    piv = a.pivot_table(index=["gruppe", "abschnitt", "abschnittname"], columns=["jahr", "richtung"],
                        values="betrag", aggfunc="sum")
    piv.columns = [f"{int(j)} {r}" for j, r in piv.columns]
    piv = piv.reset_index()
    piv.columns = ["Gruppe", "Abschnitt", "Bezeichnung"] + list(piv.columns[3:])
    write_df(wb, "Abschnitte_2018_2019", piv, fmt,
             "Abschnitte (kameral) – Rechnungsabschlüsse 2018 und 2019 (EUR)",
             "Feingliederung der kameralen Jahre aus den Positionsextrakten.",
             col_widths=[8, 9, 52] + [15] * (len(piv.columns) - 3))

    # ---------------------------------------------------------------- Bilanz
    b = bil.copy()
    piv = b.pivot_table(index="kennzahl", columns="jahr", values="ende")
    piv = piv.reset_index()
    piv.columns = ["Kennzahl"] + [str(int(c)) for c in piv.columns[1:]]
    write_df(wb, "Vermoegensrechnung", piv, fmt,
             "Vermögensrechnung – ausgewählte Positionen (EUR, Jahresende)",
             "Daten ab Einführung der VRV 2015 (2020).",
             col_widths=[46] + [16] * (len(piv.columns) - 1))

    # ---------------------------------------------------------------- Beteiligungen
    bet = pd.read_csv(os.path.join(PROC, "beteiligungen_zeitreihe.csv"))
    for typ, titel in [("RA", "Rechnung"), ("LVA", "Voranschlag")]:
        sub = bet[bet.typ == typ]
        if sub.empty:
            continue
        piv = sub.pivot_table(index=["gesellschaft", "art_einheit", "kategorie"],
                              columns="jahr", values="betrag", aggfunc="sum").reset_index()
        piv.columns = ["Gesellschaft/Einheit", "Art", "Kategorie"] + \
                      [str(int(c)) for c in piv.columns[3:]]
        piv = piv.sort_values(piv.columns[-1], ascending=False)
        write_df(wb, f"Gesellschaften_{typ}", piv, fmt,
                 f"Zuschüsse an Gesellschaften und Fonds – {titel} (EUR)",
                 "Betriebs-, Investitions- und Eigenkapitalzuschüsse sowie Beteiligungserwerb. "
                 "BURGEF = Burgenländischer Gesundheitsfonds.",
                 col_widths=[46, 10, 30] + [14] * (len(piv.columns) - 3))

    por = pd.read_csv(os.path.join(PROC, "beteiligungen_portfolio.csv"))
    por = por[["name", "art", "anteil", "buchwert", "eigenkapital", "bilanzsumme",
               "finanzverbindlichkeiten", "jahresergebnis"]]
    por.columns = ["Einheit", "Beteiligungsart", "Anteil", "Buchwert", "Eigenkapital",
                   "Bilanzsumme", "Finanzverbindlichkeiten", "Jahresergebnis"]
    write_df(wb, "Beteiligungsportfolio", por, fmt,
             "Unmittelbare Beteiligungen des Landes zum 31.12.2025 (EUR)",
             "Quelle: Rechnungsabschluss 2025, Anlage 6j. Werte je Einheit; die Landesholding "
             "ist konsolidiert (Töchter nicht addieren).",
             col_widths=[58, 14, 14, 16, 16, 17, 22, 16])

    bbil = pd.read_csv(os.path.join(PROC, "beteiligungen_bilanz.csv"))
    piv = bbil.pivot_table(index="kennzahl", columns="jahr", values="betrag").reset_index()
    piv.columns = ["Kennzahl"] + [str(int(c)) for c in piv.columns[1:]]
    write_df(wb, "Beteiligungen_Bilanz", piv, fmt,
             "Beteiligungen in der Vermögensrechnung (EUR, Jahresende)",
             "Position A.IV der Vermögensrechnung (VRV 2015).",
             col_widths=[48] + [16] * (len(piv.columns) - 1))

    # ---------------------------------------------------------------- LRH-Abgleich
    lrh = pd.read_csv(os.path.join(PROC, "lrh_referenz.csv"))
    lrh = lrh[["jahr", "kennzahl", "wert", "einheit", "quelle"]]
    lrh.columns = ["Jahr", "Kennzahl", "Wert", "Einheit", "Fundstelle im LRH-Bericht"]
    write_df(wb, "LRH_Referenz", lrh, fmt,
             "Referenzwerte aus dem Prüfungsbericht des Landes-Rechnungshofs (RA 2023)",
             "Bericht LRH-320-42/10-2026. Automatischer Abgleich: data/processed/abgleich_lrh.csv.",
             col_widths=[8, 48, 18, 10, 40])

    abgl = pd.read_csv(os.path.join(PROC, "abgleich_lrh.csv"))
    abgl = abgl[["kennzahl", "jahr", "eigene_auswertung", "lrh", "differenz",
                 "differenz_pct", "bewertung"]]
    abgl.columns = ["Kennzahl", "Jahr", "Eigene Auswertung", "LRH-Bericht", "Differenz",
                    "Differenz %", "Bewertung"]
    write_df(wb, "LRH_Abgleich", abgl, fmt,
             "Abgleich eigene Auswertung ↔ LRH-Bericht (EUR)",
             "28 von 44 Werten stimmen auf den Cent überein; Abweichungen bei den "
             "Zahlungsflüssen sind definitionsbedingt (Finanzposition vs. Kreditor).",
             col_widths=[48, 8, 18, 18, 16, 12, 46])

    # ---------------------------------------------------------------- Hinweise
    ws = wb.add_worksheet("Hinweise")
    ws.hide_gridlines(2)
    ws.set_column(0, 0, 120)
    texte = [
        ("Land Burgenland – Finanzdaten 2016–2026", "h1"),
        ("", None),
        ("Quellen", "b"),
        ("Land Burgenland, Abteilung 3 – Finanzen:", None),
        ("  • Landesvoranschläge 2016–2026 (PDF, Detailbudgets als XLSX, Nachtragsvoranschläge)", None),
        ("  • Rechnungsabschlüsse 2016–2025 (PDF, Voranschlagsvergleichsrechnungen, Vermögensrechnungen)", None),
        ("  • Voranschlags- und Rechnungsquerschnitte, Schuldennachweise", None),
        ("", None),
        ("Methodische Hinweise", "b"),
        ("• 2016–2019: kamerales Rechnungswesen (ordentlicher und außerordentlicher Haushalt,", None),
        ("  ohne Fonds und Teilrechnungsanschläge).", None),
        ("• Ab 2020: VRV 2015 mit Ergebnis- (EHH) und Finanzierungshaushalt (FHH).", None),
        ("• Vergleichbarkeit über 2020 hinweg über die Zahlungsströme (Ausgaben/Auszahlungen).", None),
        ("• „Ohne Finanzierungstätigkeit“ = laufende Gebarung + Vermögensgebarung bzw.", None),
        ("  MVAG-Klassen op + inv (ohne Schuldenaufnahme/-tilgung, Darlehen, Rücklagen).", None),
        ("• NVA = Gesamtvoranschlag nach Nachtrag (aus den Rechnungsabschlüssen bzw. Vergleichsrechnungen).", None),
        ("• Alle Beträge in Euro; in den Übersichten gerundet.", None),
        ("", None),
        ("Achtung Vergleichbarkeit", "b"),
        ("• Gesundheit bricht 2017 ein, weil die Krankenanstalten (KRAGES) nicht mehr im", None),
        ("  Landeshaushalt geführt werden.", None),
        ("• Der Voranschlag 2026 enthält mit der Verwertung von Wohnbauförderdarlehen (650 Mio. €)", None),
        ("  einen einmaligen Finanzierungseffekt.", None),
        ("• Die Salden der kameralen Jahre sind systematisch null (Haushaltsausgleich).", None),
    ]
    f_h = wb.add_format({"bold": True, "font_size": 15, "font_color": "#8c1c21"})
    f_b = wb.add_format({"bold": True, "font_size": 11, "font_color": "#1c2430"})
    f_t = wb.add_format({"font_size": 10, "text_wrap": False})
    for i, (t, st) in enumerate(texte):
        if st == "h1":
            ws.write(i, 0, t, f_h)
        elif st == "b":
            ws.write(i, 0, t, f_b)
        else:
            ws.write(i, 0, t, f_t)

    wb.close()
    print("geschrieben:", OUT, f"{os.path.getsize(OUT)/1024:.0f} KB")


if __name__ == "__main__":
    main()
