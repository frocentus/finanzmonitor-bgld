"""Sammelt die Kennzahlen fuer den Wirtschaftsbericht des Landes Burgenland 2024/2023."""
import os

import pandas as pd

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")

# ---------------------------------------------------------------- Positionsebene
d = pd.read_csv(os.path.join(PROC, "facts_ra_doppik.csv"))
d = d[(d.stand == "RA") & (d.haushalt == "E") & (d.jahr.isin([2023, 2024]))].copy()
d["post"] = d.post.fillna("").astype(str)
d["p2"] = d.post.str[:2]

res = {}
for jahr in (2023, 2024):
    a = d[(d.jahr == jahr) & (d.art == "AUS")]
    e = d[(d.jahr == jahr) & (d.art == "EIN")]

    def s(df, gruppen):
        return float(df[df.p2.isin(gruppen)].betrag.sum())

    personal = s(a, [p for p in a.p2.unique() if p.startswith("5")])
    material = s(a, ["40", "41", "42", "43", "44", "45", "46", "47", "48", "49"])
    sach_ohne_afa = s(a, ["60", "61", "62", "63", "64", "66", "67"]) + material
    abschreibungen = float(a[a.post.str.startswith("6800")].betrag.sum()
                           + a[a.post.str.startswith(("6810", "6820", "6830"))].betrag.sum())
    zuweisungen = float(a[a.post.str.startswith(("6860", "6881"))].betrag.sum())
    sach = sach_ohne_afa + abschreibungen + zuweisungen + s(a, ["70", "71", "72"])
    transfer = s(a, ["73", "74", "75", "76", "77", "78", "79"])
    finanz = s(a, ["65", "69"])
    aufwand = float(a.betrag.sum())

    finanzertraege = s(e, ["88", "89"])
    ertraege = float(e.betrag.sum())

    res[jahr] = dict(personal=personal, sach=sach, sach_ohne_afa=sach_ohne_afa,
                     abschreibungen=abschreibungen, zuweisungen=zuweisungen,
                     transfer=transfer, finanz=finanz, aufwand=aufwand,
                     ertraege=ertraege, finanzertraege=finanzertraege,
                     beteiligungsbewertung=float(a[a.post.str.startswith("6940")].betrag.sum()),
                     zinsen=float(a[a.p2 == "65"].betrag.sum()),
                     instandhaltung=float(a[a.p2 == "61"].betrag.sum()),
                     eigene_ertraege=s(e, ["81", "82", "84"]),
                     ertragsanteile=s(e, ["83"]),
                     transferertraege=s(e, ["85", "86", "87"]))

# ---------------------------------------------------------------- Vermoegensrechnung
v = pd.read_csv(os.path.join(PROC, "vermoegensrechnung.csv"))
def bil(jahr, pos, code=False):
    spalte = v.code.astype(str) if code else v.position.astype(str)
    hit = v[(v.jahr == jahr) & (spalte == pos)]
    return float(hit.iloc[0]["ende"]) if len(hit) else None

for jahr in (2023, 2024):
    r = res[jahr]
    r["bilanzsumme"] = bil(jahr, "A") + bil(jahr, "B") if bil(jahr, "A") else None
    r["langfristiges"] = bil(jahr, "A")
    r["sachanlagen"] = bil(jahr, "A.II")
    r["beteiligungen"] = bil(jahr, "A.IV")
    r["liquide"] = bil(jahr, "B.III")
    r["nettovermoegen"] = bil(jahr, "C")
    r["investzuschuesse"] = bil(jahr, "D.I")
    r["finanzschulden"] = (bil(jahr, "1411", True) or 0) + (bil(jahr, "1511", True) or 0)

# Bilanzsumme aus der Summenzeile
summe = v[v.bezeichnung.astype(str).str.startswith("Summe Aktiva")]
for jahr in (2023, 2024):
    hit = summe[summe.jahr == jahr]
    if len(hit):
        res[jahr]["bilanzsumme"] = float(hit.iloc[0]["ende"])

# ---------------------------------------------------------------- Anlagenspiegel
anlagen = {2024: dict(zugaenge=21_141_061.01, abgaenge=2_635_013.21,
                      abschreibungen=29_080_935.65, stand_vor=904_325_317.21,
                      stand_nach=893_751_779.36)}

# ---------------------------------------------------------------- Landesseite
l = pd.read_csv(os.path.join(PROC, "lrh_referenz.csv"))
def lrh(name, jahr):
    hit = l[(l.kennzahl == name) & (l.jahr == jahr)]
    return float(hit.iloc[0].wert) if len(hit) else None

bet = pd.read_csv(os.path.join(PROC, "beteiligungen_zeitreihe.csv"))
zusch = bet[bet.typ == "RA"].groupby("jahr").betrag.sum()

for jahr in (2023, 2024):
    res[jahr]["haftungen"] = lrh("Gesamthaftungen", jahr)
    res[jahr]["personalstand"] = lrh("Personalstand (Personen, Anhang)", jahr)
    res[jahr]["zuschuesse_gesellschaften"] = float(zusch.get(jahr, 0.0))

h23 = anlagen[2024]
res[2023]["anlagen_zugaenge"] = None      # aus RA 2023 nachzutragen
res[2023]["anlagen_abschreibungen"] = None
res[2024]["anlagen_zugaenge"] = h23["zugaenge"]
res[2024]["anlagen_abschreibungen"] = h23["abschreibungen"]
res[2024]["anlagen_abgaenge"] = h23["abgaenge"]

def m(x):
    return None if x is None else x / 1e6

print(f"{'Position':<34}{'2024':>12}{'2023':>12}")
for k in res[2024]:
    a, b = m(res[2024].get(k)), m(res[2023].get(k))
    sa = f"{a:12.1f}" if a is not None else f"{'–':>12}"
    sb = f"{b:12.1f}" if b is not None else f"{'–':>12}"
    print(f"{k:<34}{sa}{sb}")

pd.DataFrame([{"kennzahl": k, "wert_2024": res[2024].get(k), "wert_2023": res[2023].get(k)}
              for k in res[2024]]).to_csv(
    os.path.join(PROC, "land_rohdaten.csv"), index=False, encoding="utf-8")
print("\n-> data/processed/land_rohdaten.csv")
