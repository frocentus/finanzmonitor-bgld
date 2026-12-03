"""
Referenzwerte aus dem Prüfungsbericht des Burgenländischen Landes-Rechnungshofes
zum Rechnungsabschluss 2023 (Bericht LRH-320-42/10-2026, veröffentlicht Juli 2026).

Die Werte wurden aus den Tabellen des Berichts übernommen und dienen als
externe Kontrollgröße für die eigene Auswertung.

Erzeugt: data/processed/lrh_referenz.csv  (lang: jahr, kennzahl, wert, quelle)
"""
import csv
import os

PROC = os.path.join(os.getcwd(), "data", "processed")
OUT = os.path.join(PROC, "lrh_referenz.csv")

# (Kennzahl, Einheit, {jahr: wert}, Quelle im Bericht)
REIHEN = [
    ("Nettoergebnis (Ergebnisrechnung)", "EUR",
     {2020: -8.08e6, 2021: -91.05e6, 2022: -5.34e6, 2023: -89.67e6, 2024: -227.49e6},
     "Tabelle 36 (S. 111), Kurzfassung S. 14"),
    ("Erträge (Ergebnisrechnung)", "EUR",
     {2020: 1123.92e6, 2021: 1195.79e6, 2022: 1466.57e6, 2023: 1457.01e6},
     "Tabelle 36 (S. 111)"),
    ("Aufwendungen (Ergebnisrechnung)", "EUR",
     {2020: 1132.00e6, 2021: 1286.84e6, 2022: 1471.91e6, 2023: 1546.68e6},
     "Tabelle 36 (S. 111)"),
    ("Nettovermögen (Eröffnungsbilanz 2020)", "EUR",
     {2020: 1496.04e6}, "Tabelle 22 (S. 92)"),
    ("Nettovermögen (Jahresende)", "EUR",
     {2020: 1350.69e6, 2021: 1319.68e6, 2022: 1351.77e6, 2023: 1221.06e6},
     "Tabelle 22 (S. 92)"),
    ("Beteiligungen (A.IV)", "EUR",
     {2020: 57.73e6, 2021: 30.87e6, 2022: 37.00e6, 2023: 58.11e6},
     "Tabelle 8 (S. 69)"),
    ("Bilanzsumme", "EUR",
     {2020: 3051.92e6, 2021: 2985.11e6, 2022: 2816.85e6, 2023: 2698.94e6},
     "Tabelle 21 (S. 92)"),
    ("Zahlungsflüsse an Landesunternehmen gesamt", "EUR",
     {2020: 248.01e6, 2021: 353.94e6, 2022: 471.30e6, 2023: 496.19e6, 2024: 603.27e6},
     "Tabelle 51 (S. 146), Kurzfassung S. 12"),
    ("Zahlungsflüsse an BURGEF", "EUR",
     {2020: 121.32e6, 2021: 137.02e6, 2022: 164.41e6, 2023: 161.50e6, 2024: 179.92e6},
     "Tabelle 53 (S. 148)"),
    ("Zahlungsflüsse an Gesundheit Burgenland", "EUR",
     {2020: 4.51e6, 2021: 59.79e6, 2022: 61.48e6, 2023: 84.98e6, 2024: 8.94e6},
     "Tabelle 51/52 (S. 146 f)"),
    ("Gesamthaftungen", "EUR",
     {2020: 1184.52e6, 2021: 1299.02e6, 2022: 1348.47e6, 2023: 1381.36e6, 2024: 1557.34e6},
     "Tabelle 76 (S. 190), Kurzfassung S. 13"),
    ("OeBFA-Darlehen", "EUR",
     {2020: 236.30e6, 2023: 401.75e6, 2025: 610.15e6}, "Kurzfassung S. 13 f, TZ 87"),
    ("Genussrechtskapital", "EUR",
     {2020: 225.00e6}, "Kurzfassung S. 14"),
    ("Personalstand (Personen, Anhang)", "Personen",
     {2020: 6721, 2023: 7566, 2024: 7980}, "TZ 53.1, Tabelle 58 (S. 199)"),
    ("Haushaltsrücklagen (EB 2020)", "EUR", {2020: 112.69e6}, "Tabelle 22 (S. 92)"),
    ("Kumuliertes Nettoergebnis (Jahresende)", "EUR",
     {2020: -8.08e6, 2021: -108.36e6, 2022: -136.07e6, 2023: -261.36e6},
     "Tabelle 22 (S. 92)"),
]

rows = []
for kennzahl, einheit, werte, quelle in REIHEN:
    for jahr, wert in sorted(werte.items()):
        rows.append({"jahr": jahr, "kennzahl": kennzahl, "einheit": einheit,
                     "wert": wert, "quelle": quelle})

with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["jahr", "kennzahl", "einheit", "wert", "quelle"])
    w.writeheader()
    w.writerows(rows)

print(f"{len(rows)} Referenzwerte -> {OUT}")
