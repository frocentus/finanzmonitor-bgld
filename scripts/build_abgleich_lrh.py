"""
Systematischer Abgleich der eigenen Auswertung mit den Zahlen des
Landes-Rechnungshofs (Prüfungsbericht RA 2023).

Erzeugt: data/processed/abgleich_lrh.csv
  kennzahl, jahr, eigene_auswertung, lrh, differenz, bewertung
"""
import os

import pandas as pd

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(PROC, "abgleich_lrh.csv")

kz = pd.read_csv(os.path.join(PROC, "kennzahlen_jahre.csv"))
bil = pd.read_csv(os.path.join(PROC, "vermoegen_kennzahlen.csv"))
ref = pd.read_csv(os.path.join(PROC, "lrh_referenz.csv"))
bet = pd.read_csv(os.path.join(PROC, "beteiligungen_zeitreihe.csv"))

bil_p = bil.pivot_table(index="jahr", columns="kennzahl", values="ende")
MEINE = {
    "Nettoergebnis (Ergebnisrechnung)": kz[kz.typ == "RA"].set_index("jahr").nettoergebnis,
    "Erträge (Ergebnisrechnung)": kz[kz.typ == "RA"].set_index("jahr").eh_ein,
    "Aufwendungen (Ergebnisrechnung)": kz[kz.typ == "RA"].set_index("jahr").eh_aus,
    "Bilanzsumme": bil_p["Summe Aktiva"],
    "Nettovermögen (Jahresende)": bil_p["Nettovermögen"],
    "Beteiligungen (A.IV)": bil_p["Beteiligungen"],
    "Kumuliertes Nettoergebnis (Jahresende)": bil_p["Kumuliertes Nettoergebnis"],
}

# Zahlungsflüsse: eigene Systematik (Transfers/Zuschuesse nach Finanzpositionen)
zb = (bet[(bet.typ == "RA")]
      .groupby("jahr").betrag.sum())
MEINE["Zahlungsflüsse an Landesunternehmen gesamt"] = zb
burg = (bet[(bet.typ == "RA") & (bet.art_einheit == "FONDS")]
        .groupby("jahr").betrag.sum())
MEINE["Zahlungsflüsse an BURGEF"] = burg
ges = (bet[(bet.typ == "RA") & (bet.gesellschaft.str.contains("Gesundheit Burgenland"))]
       .groupby("jahr").betrag.sum())
MEINE["Zahlungsflüsse an Gesundheit Burgenland"] = ges

rows = []
for kennzahl in MEINE:
    ref_k = ref[ref.kennzahl == kennzahl]
    if ref_k.empty:
        continue
    for _, r in ref_k.iterrows():
        jahr = int(r.jahr)
        if jahr not in MEINE[kennzahl].index:
            continue
        mein = float(MEINE[kennzahl].loc[jahr])
        diff = mein - float(r.wert)
        rel = diff / float(r.wert) * 100 if r.wert else 0.0
        if abs(rel) < 0.05:
            bewertung = "stimmt überein"
        elif kennzahl.startswith("Zahlungsflüsse"):
            bewertung = "Abgrenzung (Finanzposition vs. Kreditor/Leistungsaustausch)"
        else:
            bewertung = "Abweichung"
        rows.append({"kennzahl": kennzahl, "jahr": jahr, "eigene_auswertung": mein,
                     "lrh": float(r.wert), "differenz": diff, "differenz_pct": rel,
                     "bewertung": bewertung, "quelle": r.quelle})

df = pd.DataFrame(rows)
df.to_csv(OUT, index=False, encoding="utf-8")

pd.set_option("display.width", 200)
d = df.copy()
for c in ("eigene_auswertung", "lrh", "differenz"):
    d[c] = (d[c] / 1e6).round(2)
d["differenz_pct"] = d.differenz_pct.round(2)
print(d[["kennzahl", "jahr", "eigene_auswertung", "lrh", "differenz", "differenz_pct", "bewertung"]]
      .to_string(index=False))
print("\nÜbereinstimmungen:", (df.bewertung == "stimmt überein").sum(), "von", len(df))
print("->", OUT)
