"""
Baut die Seite „Beteiligungen" aus der Anlage-6j-Zeitreihe (2020–2025).

Erzeugt den HTML-Inhalt für dashboard/beteiligungen.html; die Seitenschale
liefert site_common.shell().
"""
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(ROOT, "data", "processed")


def f(x, d=1):
    if x is None or pd.isna(x):
        return "–"
    return (f"{x:,.{d}f}".replace(",", "·").replace(".", ",").replace("·", ".")
            .replace("-", "\u2212"))


def mio(x):
    return None if x is None or pd.isna(x) else x / 1e6


def lade():
    d = pd.read_csv(os.path.join(PROC, "beteiligungen_historie.csv"))
    d["name"] = d.name.str.strip()
    return d


def kennzahlen(d):
    """Verdichtet die Zeitreihe auf eine Zeile je Einheit."""
    zeilen = []
    for schluessel, g in d.groupby("schluessel"):
        g = g.sort_values("jahr")
        name = g.name.value_counts().idxmax()
        letzte = g.dropna(subset=["bilanzsumme"]).tail(1)
        if letzte.empty:
            letzte = g.tail(1)
        l = letzte.iloc[0]
        erste = g.dropna(subset=["eigenkapital"]).head(1)
        ek_erst = erste.iloc[0]["eigenkapital"] if len(erste) else None
        ergebnisse = g.dropna(subset=["jahresergebnis"]).jahresergebnis
        zeilen.append(dict(
            schluessel=schluessel, name=name,
            sektion=g.sektion.mode().iat[0] if not g.sektion.mode().empty else "unmittelbar",
            art=g.art.dropna().iat[0] if g.art.notna().any() else None,
            anteil=g.anteil.dropna().iat[-1] if g.anteil.notna().any() else None,
            jahre=g.jahr.nunique(), erstes_jahr=int(g.jahr.min()), letztes_jahr=int(l.jahr),
            bilanzsumme=l.bilanzsumme, eigenkapital=l.eigenkapital,
            jahresergebnis=l.jahresergebnis,
            finanzverbindlichkeiten=l.finanzverbindlichkeiten,
            ek_erstes=ek_erst,
            ek_delta=(l.eigenkapital - ek_erst) if (ek_erst is not None
                                                    and not pd.isna(l.eigenkapital)) else None,
            verlustjahre=int((ergebnisse < 0).sum()),
            neg_ek_jahre=int((g.eigenkapital < 0).sum()),
        ))
    return pd.DataFrame(zeilen)


def flags(r):
    out = []
    if r["eigenkapital"] is not None and not pd.isna(r["eigenkapital"]) and r["eigenkapital"] < 0:
        out.append(("negativ", "negatives Eigenkapital"))
    if r["verlustjahre"] >= 3:
        out.append(("warn", f"Verlust in {r['verlustjahre']} Jahren"))
    elif r["verlustjahre"] == 2:
        out.append(("warn", "Verlust in 2 Jahren"))
    if r["ek_delta"] is not None and r["ek_erstes"] and r["ek_erstes"] > 0 \
            and r["ek_delta"] < -0.2 * r["ek_erstes"]:
        out.append(("warn", "Eigenkapital gesunken"))
    return out


def body():
    d = lade()
    k = kennzahlen(d)
    k = k.sort_values("bilanzsumme", ascending=False, na_position="last")

    konzern = k[k.schluessel == "landesholding-konzern"]
    konzern_bs = mio(konzern.iloc[0]["bilanzsumme"]) if len(konzern) else None
    negativ = k[(k.eigenkapital < 0)].shape[0]
    verluste = k[k.verlustjahre >= 2].shape[0]
    einheiten = len(k)
    mehrheit = k[k.anteil.fillna(0) >= 50]

    zeilen = ""
    for _, r in k.iterrows():
        fl = flags(r)
        marker = "".join(f'<span class="flag {art}">{text}</span>' for art, text in fl) or "–"
        anteil = "–" if pd.isna(r["anteil"]) else f(r["anteil"], 1)
        zeilen += (
            f'<tr><td class="name">{r["name"]}</td>'
            f'<td class="num">{anteil}</td>'
            f'<td class="num">{f(mio(r["eigenkapital"]))}</td>'
            f'<td class="num">{f(mio(r["bilanzsumme"]))}</td>'
            f'<td class="num">{f(mio(r["jahresergebnis"]))}</td>'
            f'<td class="num">{f(mio(r["finanzverbindlichkeiten"]))}</td>'
            f'<td class="num">{r["jahre"]}</td>'
            f'<td class="flags">{marker}</td></tr>')

    # Entwicklung: Einheiten mit den größten Eigenkapitalveränderungen
    mit_ek = k.dropna(subset=["ek_delta"]).sort_values("ek_delta")
    verschlechtert = mit_ek.head(5)
    verbessert = mit_ek.tail(5).iloc[::-1]
    entwicklung = ""
    for _, r in pd.concat([verschlechtert, verbessert]).iterrows():
        entwicklung += (
            f'<tr><td class="name">{r["name"]}</td>'
            f'<td class="num">{f(mio(r["ek_erstes"]))}</td>'
            f'<td class="num">{f(mio(r["eigenkapital"]))}</td>'
            f'<td class="num {"neg" if r["ek_delta"] < 0 else "pos"}">'
            f'{f(mio(r["ek_delta"]))}</td></tr>')

    return f"""
<main class="wrap">
  <section class="card intro-card">
    <h2>Beteiligungen im Zeitvergleich</h2>
    <p>Die Anlage 6j zum Rechnungsabschluss weist jedes Jahr für jede unmittelbare und mittelbare
      Beteiligung dieselben Kennzahlen aus: Anteil, Buchwert, Eigenkapital, Bilanzsumme,
      Finanzverbindlichkeiten und Jahresergebnis. Aus sechs Rechnungsabschlüssen (2020–2025)
      entsteht daraus eine Zeitreihe – und damit ein Blick auf die Entwicklung, den die
      Jahresbetrachtung nicht liefert.</p>
    <p>Grundlage sind {einheiten} Einheiten mit insgesamt {len(d)} Jahreswerten. Die Werte stammen
      aus den Bilanzen der Gesellschaften, die diese selbst an das Land melden; sie sind nicht
      testiert und teilweise geschätzt.</p>
  </section>

  <div class="grid kpi-grid vier">
    {kpi("Einheiten erfasst", f(einheiten, 0), "", "unmittelbar und mittelbar")}
    {kpi("Konzern-Landesholding", f(konzern_bs), " Mio €",
         "Bilanzsumme 2025 – das konsolidierte Dach")}
    {kpi("Negatives Eigenkapital", f(negativ, 0), " Einheiten",
         "überschuldet oder durch Verluste aufgezehrt")}
    {kpi("Verlustserie", f(verluste, 0), " Einheiten", "Verlust in mindestens zwei Jahren")}
  </div>

  <section class="card">
    <h2>Alle Beteiligungen im Überblick</h2>
    <p class="hint">Werte in Mio. €, jeweils letztes verfügbares Jahr. „Jahre" zählt, in wie vielen
      Rechnungsabschlüssen die Einheit vorkommt. Anteil = Anteil der Gebietskörperschaft in Prozent.
      Die Tabelle ist nach Bilanzsumme sortiert.</p>
    <div class="table-wrap">
    <table class="k-table matrix bet">
      <thead><tr><th>Einheit</th><th class="num">Anteil</th><th class="num">Eigenkapital</th>
        <th class="num">Bilanzsumme</th><th class="num">Ergebnis</th>
        <th class="num">Finanzschulden</th><th class="num">Jahre</th><th>Auffälligkeiten</th></tr></thead>
      <tbody>{zeilen}</tbody>
    </table>
    </div>
    <p class="hint" style="margin-top:10px">Die Bilanzsummen sind <b>nicht addierbar</b>: Die
      Konzern-Landesholding enthält ihre Töchter bereits, und die großen Wohnbaugenossenschaften
      stehen hier, obwohl das Land nur eine Stimme oder wenige Anteile hält. Eine Summe über alle
      Zeilen wäre keine Aussage über das Beteiligungsvermögen des Landes.</p>
  </section>

  <section class="card">
    <h2>Wo sich das Eigenkapital am stärksten verändert hat</h2>
    <p class="hint">Vergleich des ersten mit dem letzten verfügbaren Jahr, nur Einheiten mit
      mindestens zwei Beobachtungen. Werte in Mio. €.</p>
    <div class="table-wrap">
    <table class="k-table">
      <thead><tr><th>Einheit</th><th class="num">Eigenkapital erstes Jahr</th>
        <th class="num">letztes Jahr</th><th class="num">Veränderung</th></tr></thead>
      <tbody>{entwicklung}</tbody>
    </table>
    </div>
  </section>

  <section class="card">
    <h2>Was die Zahlen nicht sagen</h2>
    <ul class="limits">
      <li><b>Keine Testierung:</b> Die Anlage 6j ist eine Meldung der Beteiligungen an das Land,
        kein geprüfter Abschluss. Das Eigenkapital wird teilweise als „geschätztes Nettovermögen"
        ausgewiesen.</li>
      <li><b>Jahresversatz:</b> Die Einheiten melden den zuletzt verfügbaren Abschluss. Im
        Rechnungsabschluss 2024 steht bei der Landesholding noch das Geschäftsjahr 2023, im
        Rechnungsabschluss 2025 bereits 2025 (vorläufig).</li>
      <li><b>Wechselnder Kreis:</b> Zwischen 20 und 23 Einheiten pro Jahr; neu aufgenommene oder
        ausgeschiedene Beteiligungen verzerren Summen und Trends.</li>
      <li><b>Keine Aussage über Leistung:</b> Eigenkapital und Ergebnis sagen nichts darüber, ob
        die Gesellschaft ihren öffentlichen Auftrag erfüllt. Für die Krankenanstalten ist das
        Ergebnis durch die Abgangsdeckung des Landes konstruktionsbedingt null.</li>
      <li><b>Namensvarianten:</b> Einheiten werden in den Anlagen unterschiedlich lang ausgeschrieben.
        Zusammengeführt wurde über den Namensbeginn; die Landesholding heißt ab 2022 „Konzern
        Landesholding Burgenland GmbH".</li>
    </ul>
  </section>
</main>
"""


def kpi(label, wert, einheit, note):
    return (f'<div class="card kpi"><div class="label">{label}</div>'
            f'<div class="value">{wert}<small>{einheit}</small></div>'
            f'<div class="note">{note}</div></div>')


BETEILIGUNGEN_CSS = """
  .kpi-grid{grid-template-columns:repeat(4,1fr)}
  @media (max-width:1000px){ .kpi-grid{grid-template-columns:repeat(2,1fr)} }
  @media (max-width:640px){ .kpi-grid{grid-template-columns:1fr} }
  .k-table{width:100%;border-collapse:collapse;font-size:13px}
  .k-table th{background:#fafbfc;text-align:left;padding:9px 10px;border-bottom:2px solid var(--linie);
    font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--ink-soft);font-weight:600}
  .k-table td{padding:7px 10px;border-bottom:1px solid #f1f3f6;vertical-align:top}
  .k-table .num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
  .k-table .name{max-width:330px}
  .bet td.name{font-weight:500}
  .pos{color:var(--gruen)} .neg{color:var(--rot)}
  .flag{display:inline-block;padding:2px 7px;border-radius:6px;font-size:11px;
    margin:1px 4px 1px 0;white-space:nowrap}
  .flag.negativ{background:#fbe9e8;color:#8c1c21}
  .flag.warn{background:#fdf4e3;color:#8a6100}
  .flags{max-width:230px}
  .limits li{margin:7px 0;max-width:96ch}
  .intro-card p{max-width:96ch}
"""
