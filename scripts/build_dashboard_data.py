"""
Erzeugt dashboard/data.json - die Datengrundlage fuer den HTML-Finanzmonitor.
"""
import json
import os

import pandas as pd

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")
DASH = os.path.join(ROOT, "dashboard")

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
GRUPPEN_KURZ = {
    "0": "Verwaltung", "1": "Sicherheit", "2": "Bildung", "3": "Kultur",
    "4": "Soziales & Wohnen", "5": "Gesundheit", "6": "Straße & Verkehr",
    "7": "Wirtschaft", "8": "Dienstleistungen", "9": "Finanzwirtschaft",
}


def num(v):
    if pd.isna(v):
        return None
    return round(float(v), 2)


def main():
    os.makedirs(DASH, exist_ok=True)
    kz = pd.read_csv(os.path.join(PROC, "kennzahlen_jahre.csv"))
    g = pd.read_csv(os.path.join(PROC, "gruppen_zeitreihe.csv"))
    un = pd.read_csv(os.path.join(PROC, "untergliederungen.csv"))
    bil = pd.read_csv(os.path.join(PROC, "vermoegen_kennzahlen.csv"))
    abs_ = pd.read_csv(os.path.join(PROC, "abschnitte_kameral.csv"))

    kennzahlen = []
    for _, r in kz.iterrows():
        kennzahlen.append({c: (num(r[c]) if c not in ("jahr", "typ", "system") else
                               (int(r[c]) if c == "jahr" else r[c]))
                           for c in kz.columns})

    gruppen = [{"jahr": int(r.jahr), "typ": r.typ, "richtung": r.richtung,
                "gruppe": str(r.gruppe), "betrag": num(r.betrag)} for r in g.itertuples()]

    # Untergliederungen: FHH je Jahr
    un2 = un.copy()
    untergliederungen = [{
        "jahr": int(r.jahr), "haushalt": r.haushalt, "art": r.art,
        "klasse": (r.mvag_klasse if isinstance(r.mvag_klasse, str) else ""),
        "gruppe": str(r.gruppe), "schluessel": str(r.ug),
        "bezeichnung": r.ug_name, "betrag": num(r.betrag),
    } for r in un2.itertuples()]

    bilanz = [{"jahr": int(r.jahr), "kennzahl": r.kennzahl,
               "anfang": num(r.anfang), "ende": num(r.ende)} for r in bil.itertuples()]

    abschnitte = [{"jahr": int(r.jahr), "richtung": r.richtung,
                   "abschnitt": str(r.abschnitt), "name": r.abschnittname,
                   "gruppe": str(r.gruppe), "betrag": num(r.betrag)}
                  for r in abs_.itertuples()]

    # ---- Beteiligungen und Gesellschaftszuschuesse
    bet = pd.read_csv(os.path.join(PROC, "beteiligungen_zeitreihe.csv"))
    por = pd.read_csv(os.path.join(PROC, "beteiligungen_portfolio.csv"))
    bbil = pd.read_csv(os.path.join(PROC, "beteiligungen_bilanz.csv"))
    beteiligungen = [{"jahr": int(r.jahr), "typ": r.typ, "art": r.art_einheit,
                      "gesellschaft": r.gesellschaft, "kategorie": r.kategorie,
                      "betrag": num(r.betrag)} for r in bet.itertuples()]
    portfolio = [{"name": r.name, "art": r.art, "anteil": r.anteil,
                  "buchwert": num(r.buchwert), "eigenkapital": num(r.eigenkapital),
                  "bilanzsumme": num(r.bilanzsumme),
                  "finanzverbindlichkeiten": num(r.finanzverbindlichkeiten),
                  "jahresergebnis": num(r.jahresergebnis)} for r in por.itertuples()]
    bet_bilanz = [{"jahr": int(r.jahr), "kennzahl": r.kennzahl, "betrag": num(r.betrag)}
                  for r in bbil.itertuples()]

    # ---- Referenzwerte des Landes-Rechnungshofs (Prüfungsbericht RA 2023)
    lrh = []
    lrh_pfad = os.path.join(PROC, "lrh_referenz.csv")
    if os.path.exists(lrh_pfad):
        lrf = pd.read_csv(lrh_pfad)
        lrh = [{"jahr": int(r.jahr), "kennzahl": r.kennzahl, "wert": num(r.wert),
                "einheit": r.einheit} for r in lrf.itertuples()]

    # ---- Zuordnung der Empfänger zum Landesholding-Konzern
    konzern = []
    kpfad = os.path.join(PROC, "beteiligungen_konzern.csv")
    if os.path.exists(kpfad):
        kf = pd.read_csv(kpfad)
        konzern = [{"jahr": int(r.jahr), "typ": r.typ, "zugehoerigkeit": r.zugehoerigkeit,
                    "betrag": num(r.betrag)} for r in kf.itertuples()]

    manifest = os.path.join(ROOT, "data", "raw", "manifest.json")
    anzahl = 0
    if os.path.exists(manifest):
        with open(manifest, encoding="utf-8") as fh:
            anzahl = len(json.load(fh))

    data = {
        "meta": {
            "titel": "Finanzmonitor Land Burgenland",
            "untertitel": "Landesvoranschläge und Rechnungsabschlüsse 2016–2026",
            "stand": "2026-12-02",
            "dokumente": anzahl,
            "quellen": [
                "Land Burgenland, Abteilung 3 – Finanzen: Landesvoranschläge 2016–2026",
                "Land Burgenland, Abteilung 3 – Finanzen: Rechnungsabschlüsse 2016–2025",
                "Detailbudgets (XLSX), Voranschlagsvergleichsrechnungen (XLSX), "
                "Vermögensrechnungen (XLSX), Voranschlags- und Rechnungsquerschnitte (PDF)",
            ],
            "hinweise": [
                "Bis 2019 kamerales Rechnungswesen, ab 2020 VRV 2015 (Doppik). "
                "Die Werte sind über die Zahlungsströme (Ausgaben/Auszahlungen) vergleichbar.",
                "LVA = Landesvoranschlag (Beschluss), NVA = Nachtragsvoranschlag "
                "(Gesamtvoranschlag nach Nachtrag), RA = Rechnungsabschluss (Ist).",
                "2016–2019 ohne Fonds und Teilrechnungsanschläge (Landeshaushalt ordentlich + "
                "außerordentlich); ab 2020 entspricht der Landeshaushalt der VRV-Struktur.",
                "„Ohne Finanzierungstätigkeit“ = laufende Gebarung + Vermögensgebarung "
                "bzw. MVAG-Klassen op + inv (ohne Schulden, Darlehen, Rücklagen).",
            ],
        },
        "jahre": sorted({int(j) for j in kz.jahr}),
        "gruppen_namen": GRUPPEN_NAMEN,
        "gruppen_kurz": GRUPPEN_KURZ,
        "kennzahlen": kennzahlen,
        "gruppen": gruppen,
        "untergliederungen": untergliederungen,
        "bilanz": bilanz,
        "abschnitte": abschnitte,
        "beteiligungen": beteiligungen,
        "beteiligungen_konzern": konzern,
        "portfolio": portfolio,
        "beteiligungen_bilanz": bet_bilanz,
        "lrh": lrh,
    }
    out = os.path.join(DASH, "data.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    print("geschrieben:", out, f"{os.path.getsize(out) / 1024:.0f} KB")
    print("Kennzahlen:", len(kennzahlen), "Gruppen:", len(gruppen),
          "Untergliederungen:", len(untergliederungen), "Bilanz:", len(bilanz),
          "Abschnitte:", len(abschnitte))


if __name__ == "__main__":
    main()
