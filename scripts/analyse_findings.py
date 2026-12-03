"""Leitet die Kennzahlen fuer den Analyseteil ab und schreibt sie als Report."""
import os

import pandas as pd

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(ROOT, "data", "analyse_kennzahlen.txt")

kz = pd.read_csv(os.path.join(PROC, "kennzahlen_jahre.csv"))
g = pd.read_csv(os.path.join(PROC, "gruppen_zeitreihe.csv"))
bil = pd.read_csv(os.path.join(PROC, "vermoegen_kennzahlen.csv"))
ug = pd.read_csv(os.path.join(PROC, "untergliederungen.csv"))

lines = []
def p(*a):
    s = " ".join(str(x) for x in a)
    lines.append(s)
    print(s)

p("=" * 78)
p("A) GESAMTHAUSHALT (Mio EUR)")
p("=" * 78)
k = kz.pivot_table(index="jahr", columns="typ",
                   values=["aus_total", "aus_op_inv", "ein_total", "saldo_total", "saldo_op_inv"])
p((k / 1e6).round(1).to_string())

p("\nWachstum Ausgaben ohne Finanzierungstätigkeit (RA):")
ra = kz[(kz.typ == "RA")].set_index("jahr")
for a, b in [(2016, 2019), (2019, 2025), (2016, 2025), (2020, 2025)]:
    if a in ra.index and b in ra.index:
        p(f"  {a}->{b}: {ra.loc[a,'aus_op_inv']/1e6:8.1f} -> {ra.loc[b,'aus_op_inv']/1e6:8.1f} "
          f"= {((ra.loc[b,'aus_op_inv']/ra.loc[a,'aus_op_inv'])-1)*100:+6.1f} % "
          f"(p.a. {((ra.loc[b,'aus_op_inv']/ra.loc[a,'aus_op_inv'])**(1/(b-a))-1)*100:+5.1f} %)")

p("\n" + "=" * 78)
p("B) GRUPPEN (Rechnung, Ausgaben, Mio EUR)")
p("=" * 78)
gr = g[(g.typ == "RA") & (g.richtung == "AUS")].pivot_table(
    index="gruppe", columns="jahr", values="betrag", aggfunc="sum") / 1e6
p(gr.round(1).to_string())
p("\nVeränderung 2016->2025 und Anteile:")
for gid in sorted(gr.index):
    v16, v25 = gr.loc[gid, 2016], gr.loc[gid, 2025]
    s16, s25 = gr[2016].sum(), gr[2025].sum()
    p(f"  Gruppe {gid}: {v16:7.1f} -> {v25:7.1f} ({v25/v16*100-100:+6.1f} %)  "
      f"Anteil {v16/s16*100:4.1f} -> {v25/s25*100:4.1f} %")

p("\n" + "=" * 78)
p("C) PLAN vs. RECHNUNG")
p("=" * 78)
for j in range(2016, 2026):
    l = kz[(kz.jahr == j) & (kz.typ == "LVA")]
    n = kz[(kz.jahr == j) & (kz.typ == "NVA")]
    r = kz[(kz.jahr == j) & (kz.typ == "RA")]
    if len(r) == 0:
        continue
    lv = l.aus_op_inv.iloc[0] / 1e6 if len(l) else float("nan")
    nv = n.aus_op_inv.iloc[0] / 1e6 if len(n) else float("nan")
    rv = r.aus_op_inv.iloc[0] / 1e6
    p(f"  {j}: LVA {lv:7.1f} | NVA {nv:7.1f} | RA {rv:7.1f} "
      f"| RA-LVA {rv-lv:+6.1f} ({(rv/lv-1)*100:+5.1f} %) | RA-NVA {rv-nv:+6.1f}")

p("\n" + "=" * 78)
p("D) VERMÖGEN UND SCHULDEN (Mio EUR, Jahresende)")
p("=" * 78)
b = bil.pivot_table(index="jahr", columns="kennzahl", values="ende") / 1e6
keep = [c for c in ["Summe Aktiva", "Nettovermögen", "Langfristige Finanzschulden",
                    "Kurzfristige Finanzschulden", "Sachanlagen", "Beteiligungen",
                    "Liquide Mittel", "Ausgegebene Darlehen (langfristig)",
                    "Langfristige Rückstellungen", "Kumuliertes Nettoergebnis"] if c in b.columns]
p(b[keep].round(1).to_string())
b["Finanzschulden"] = b.get("Langfristige Finanzschulden", 0) + b.get("Kurzfristige Finanzschulden", 0)
p("\nFinanzschulden: " + ", ".join(f"{j}: {v:.1f}" for j, v in b["Finanzschulden"].items()))

p("\n" + "=" * 78)
p("E) GRÖSSTE UNTERGLIEDERUNGEN 2025 (Auszahlungen)")
p("=" * 78)
u = ug[(ug.jahr == 2025) & (ug.haushalt == "F") & (ug.art == "AUS")]
u = u.groupby(["ug", "ug_name", "gruppe"], as_index=False).betrag.sum().sort_values("betrag", ascending=False)
tot = u.betrag.sum()
for _, r in u.head(12).iterrows():
    p(f"  {r.ug} {r.ug_name[:52]:<52} {r.betrag/1e6:7.1f} Mio ({r.betrag/tot*100:4.1f} %)")

p("\n" + "=" * 78)
p("F) UNTERGLIEDERUNGEN: VERÄNDERUNG 2024 -> 2025 (Auszahlungen)")
p("=" * 78)
u24 = ug[(ug.jahr == 2024) & (ug.haushalt == "F") & (ug.art == "AUS")].groupby("ug").betrag.sum()
u25 = ug[(ug.jahr == 2025) & (ug.haushalt == "F") & (ug.art == "AUS")].groupby("ug").betrag.sum()
delta = (u25 - u24).dropna().sort_values()
name = ug.drop_duplicates("ug").set_index("ug").ug_name
p("Größte Rückgänge:")
for k_, v in delta.head(5).items():
    p(f"  {k_} {str(name.get(k_,''))[:50]:<50} {v/1e6:+7.1f} Mio")
p("Größte Zuwächse:")
for k_, v in delta.tail(5)[::-1].items():
    p(f"  {k_} {str(name.get(k_,''))[:50]:<50} {v/1e6:+7.1f} Mio")

p("\n" + "=" * 78)
p("G) EINNAHMENSTRUKTUR (Rechnung, Mio EUR)")
p("=" * 78)
ge = g[(g.typ == "RA") & (g.richtung == "EIN")].pivot_table(
    index="gruppe", columns="jahr", values="betrag", aggfunc="sum") / 1e6
p(ge.round(1).to_string())

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
print("\n->", OUT)
