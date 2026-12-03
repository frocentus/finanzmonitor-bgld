"""
Baut die komplette Website: Dashboard + alle Berichte als Unterseiten
im einheitlichen Design mit gemeinsamer Navigation.

Erzeugt in dashboard/:
  index.html                        (Dashboard)
  analyse.html                      (ANALYSE.md)
  wirtschaftsbericht-land.html      (WIRTSCHAFTSBERICHT_LAND.md)
  wirtschaftsbericht-landesholding.html
  abgleich-lrh.html                (ABGLEICH_LRH.md)
  abgleich-landesholding.html      (ABGLEICH_LANDESHOLDING.md)
  methodik.html                    (README.md)
"""
import html
import io
import os
import re
import shutil
import sys

import markdown

ROOT = os.getcwd()
DASH = os.path.join(ROOT, "dashboard")

# (Dateiname, Menütitel, Quelldatei, Seitentitel, Untertitel)
SEITEN = [
    ("index.html", "Übersicht", None,
     "Finanzmonitor Land Burgenland",
     "Landesvoranschläge und Rechnungsabschlüsse 2016–2026: Einnahmen, Ausgaben, "
     "Finanzierungssaldo, Aufgabenbereiche und Vermögensentwicklung im Zeitvergleich."),
    ("analyse.html", "Analyse", "ANALYSE.md",
     "Analyse der Landesfinanzen 2016–2026",
     "Gesamthaushalt, Aufgabenbereiche, Plan und Rechnung, Vermögen, Schulden, Haftungen "
     "und Beteiligungen – gegengeprüft am Prüfungsbericht des Landes-Rechnungshofs."),
    ("wirtschaftsbericht-land.html", "Bericht Land", "WIRTSCHAFTSBERICHT_LAND.md",
     "Wirtschaftsbericht Land Burgenland 2024",
     "Wirtschaftsprüferische Analyse des Kernhaushalts: Kennzahlen, Vermögens-, Finanz- und "
     "Ertragslage, Substanzerhalt, Risiken, SWOT und Prüferfragen."),
    ("wirtschaftsbericht-landesholding.html", "Bericht Landesholding",
     "WIRTSCHAFTSBERICHT_LANDESHOLDING.md",
     "Wirtschaftsbericht Landesholding Burgenland 2024",
     "Wirtschaftsprüferische Analyse des Konzerns auf Basis des geprüften Konzernabschlusses "
     "2024: Kennzahlen, Infrastruktur, Risiken, SWOT und Prüferfragen."),
    ("abgleich-lrh.html", "Abgleich LRH", "ABGLEICH_LRH.md",
     "Abgleich mit dem Landes-Rechnungshof",
     "Systematischer Zahlenvergleich der eigenen Auswertung mit dem Prüfungsbericht zum "
     "Rechnungsabschluss 2023 – 28 von 44 Werten stimmen auf den Cent."),
    ("abgleich-landesholding.html", "Abgleich Landesholding", "ABGLEICH_LANDESHOLDING.md",
     "Abgleich mit den Abschlüssen der Landesholding",
     "Konzernabschluss 2024 und Geschäftsbericht 2025 im Vergleich mit der eigenen Auswertung "
     "sowie Analyse des Konzerns als Zuschussempfänger."),
    ("methodik.html", "Methodik", "README.md",
     "Datenbasis, Methodik und Reproduzierbarkeit",
     "Quellen, Aufbau des Projekts, Abgrenzungen, Validierung und Grenzen der Aussagekraft."),
]

FOOTER = """
<footer>
  <div class="wrap foot-grid">
    <div>
      <h3>Methodik</h3>
      <ul>
        <li>Ausgewertet wurden alle auf der Website des Landes verfügbaren Landesvoranschläge und
            Rechnungsabschlüsse ab 2016 (PDF, XLSX) sowie Detailbudgets, Voranschlagsvergleichsrechnungen
            und Vermögensrechnungen.</li>
        <li>2020 erfolgte die Umstellung von der Kameralistik auf die VRV 2015 (Doppik). Vergleiche über
            2020 hinweg beziehen sich daher auf die Zahlungsströme.</li>
        <li>Gegengeprüft am Prüfungsbericht des Landes-Rechnungshofs zum RA 2023 und an den
            Abschlüssen der Landesholding Burgenland 2024/2025.</li>
      </ul>
    </div>
    <div>
      <h3>Hinweise</h3>
      <ul>
        <li>Werte in Mio. Euro, kaufmännisch gerundet; Rundungsdifferenzen sind möglich.</li>
        <li>2016–2019 umfassen ordentlichen und außerordentlichen Haushalt ohne Fonds und
            Teilrechnungsanschläge.</li>
        <li>Der Nachtragsvoranschlag (NVA) ist der Gesamtvoranschlag nach allen Nachträgen.</li>
      </ul>
    </div>
    <div>
      <h3>Quellen</h3>
      <ul>
        <li>burgenland.at › Verwaltung › Abteilung 3 – Finanzen › Landesvoranschläge</li>
        <li>burgenland.at › Verwaltung › Abteilung 3 – Finanzen › Rechnungsabschlüsse</li>
        <li>blrh.at › Prüfungsbericht „Rechnungsabschluss 2023"</li>
        <li>landesholding-burgenland.at › Geschäftsbericht 2025</li>
      </ul>
    </div>
  </div>
</footer>
"""


def nav_html(aktiv: str) -> str:
    teile = []
    for i, (datei, titel, _, _, _) in enumerate(SEITEN):
        if i == 4:  # Trenner vor den Abgleichen
            teile.append('<span class="sep"></span>')
        cls = ' class="on"' if datei == aktiv else ""
        teile.append(f'<a href="{datei}"{cls}>{html.escape(titel)}</a>')
    return "".join(teile)


def extrahiere_css(template: str) -> str:
    m = re.search(r"<style>(.*?)</style>", template, re.S)
    if not m:
        raise RuntimeError("CSS-Block im Template nicht gefunden")
    return m.group(1)


def markdown_zu_html(md_text: str, datei: str) -> tuple[str, str]:
    # Die H1 steht bereits im Seitenkopf – im Fließtext nicht doppelt zeigen
    zeilen = md_text.splitlines()
    if zeilen and zeilen[0].startswith("# "):
        md_text = "\n".join(zeilen[1:]).lstrip("\n")

    md = markdown.Markdown(extensions=["tables", "toc", "fenced_code", "sane_lists"],
                           extension_configs={"toc": {"toc_depth": "2", "permalink": False}})
    body = md.convert(md_text)
    toc = md.toc
    # interne Links auf .md-Dateien auf die generierten Seiten umbiegen
    mapping = {
        "ANALYSE.md": "analyse.html",
        "WIRTSCHAFTSBERICHT_LAND.md": "wirtschaftsbericht-land.html",
        "WIRTSCHAFTSBERICHT_LANDESHOLDING.md": "wirtschaftsbericht-landesholding.html",
        "ABGLEICH_LRH.md": "abgleich-lrh.html",
        "ABGLEICH_LANDESHOLDING.md": "abgleich-landesholding.html",
        "README.md": "methodik.html",
    }
    for quelle, ziel in mapping.items():
        body = body.replace(f'href="{quelle}"', f'href="{ziel}"')
    # Tabellen für schmale Displays in Wrapper legen
    body = body.replace("<table>", '<div class="table-wrap"><table>')
    body = body.replace("</table>", "</table></div>")
    # TOC nur bei mehr als drei Abschnitten (Python-Markdown liefert bereits ein <div class="toc">)
    anzahl = body.count("<h2")
    toc_html = ""
    if anzahl >= 3:
        inner = re.sub(r"^\s*<div class=\"toc\">|</div>\s*$", "", toc.strip())
        inner = re.sub(r"^\s*<ul>\s*<li><a href=\"#[^\"]*\">[^<]*</a>\s*<ul>|</ul>\s*</li>\s*</ul>\s*$",
                       "", inner).strip()
        toc_html = f'<div class="toc"><b>Inhalt</b><ul>{_toc_punkte(body)}</ul></div>'
    return toc_html + body, toc


def _toc_punkte(body: str) -> str:
    """Erzeugt eine flache Inhaltsliste aus den H2-Überschriften."""
    punkte = []
    for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', body, re.S):
        text = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        punkte.append(f'<li><a href="#{m.group(1)}">{html.escape(text)}</a></li>')
    return "".join(punkte)


def doc_seite(css: str, aktiv: str, titel: str, untertitel: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titel)} – Finanzmonitor Land Burgenland</title>
<style>{css}</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <nav class="topnav">{nav_html(aktiv)}</nav>
    <h1>{html.escape(titel)}</h1>
    <p class="sub">{html.escape(untertitel)}</p>
  </div>
</header>
<main class="wrap">
  <article class="doc">{body}</article>
</main>
{FOOTER}
</body>
</html>
"""


def main():
    ziel_ordner = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else DASH
    ziel_ordner = ziel_ordner if os.path.isabs(ziel_ordner) else os.path.join(ROOT, ziel_ordner)
    separat = os.path.abspath(ziel_ordner) != os.path.abspath(DASH)
    os.makedirs(ziel_ordner, exist_ok=True)

    with io.open(os.path.join(DASH, "template.html"), encoding="utf-8") as fh:
        template = fh.read()
    css = extrahiere_css(template)
    data = io.open(os.path.join(DASH, "data.json"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(DASH, "data.json")) else "{}"

    erzeugt = []
    for datei, titel, quelle, seiten_titel, untertitel in SEITEN:
        ziel = os.path.join(ziel_ordner, datei)
        if quelle is None:
            # Dashboard aus dem Template
            seite = template.replace("<!--NAV-->", nav_html(datei))
            seite = seite.replace("__DATA__", data)
            seite = seite.replace(f"<title>Finanzmonitor Land Burgenland 2016–2026</title>",
                                  f"<title>{html.escape(seiten_titel)} – Finanzmonitor</title>")
        else:
            md_text = io.open(os.path.join(ROOT, quelle), encoding="utf-8").read()
            body, _ = markdown_zu_html(md_text, quelle)
            seite = doc_seite(css, datei, seiten_titel, untertitel, body)
        with io.open(ziel, "w", encoding="utf-8") as fh:
            fh.write(seite)
        erzeugt.append((datei, os.path.getsize(ziel)))

    # Für den separaten Ausgabeordner (CI) nur die Website-Dateien übernehmen
    if separat:
        for datei, _ in erzeugt:
            pass
        with io.open(os.path.join(ziel_ordner, ".nojekyll"), "w", encoding="utf-8") as fh:
            fh.write("")

    for datei, groesse in erzeugt:
        print(f"  {datei:<38}{groesse/1024:8.0f} KB")
    print(f"\n{len(erzeugt)} Seiten in {ziel_ordner} erzeugt.")


if __name__ == "__main__":
    main()
