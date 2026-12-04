"""Gemeinsame Bausteine für alle Seiten der Website (Navigation, Shell, CSS)."""
import html
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASH = os.path.join(ROOT, "dashboard")

# (Dateiname, Menütitel, Quelldatei, Seitentitel, Untertitel)
# Quelldatei None = das Dashboard aus template.html
SEITEN = [
    ("index.html", "Übersicht", None,
     "Finanzmonitor Land Burgenland",
     "Landesvoranschläge und Rechnungsabschlüsse 2016–2026: Einnahmen, Ausgaben, "
     "Finanzierungssaldo, Aufgabenbereiche und Vermögensentwicklung im Zeitvergleich."),
    ("konzern.html", "Konzern", "__KONZERN__",
     "Konzern Burgenland – Land und Beteiligungen zusammen",
     "Was der öffentliche Sektor Burgenland tatsächlich kostet: Land und Landesholding-Konzern "
     "in einer Rechnung, ohne Doppelzählungen."),
    ("beteiligungen.html", "Beteiligungen", "__BETEILIGUNGEN__",
     "Beteiligungen des Landes im Zeitvergleich",
     "Sechs Rechnungsabschlüsse, eine Zeitreihe: Eigenkapital, Bilanzsumme, Ergebnis und "
     "Finanzschulden jeder Beteiligung – mit Frühwarnzeichen."),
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
        <li>gesundheit-burgenland.at › Geschäftsberichte 2018–2025</li>
        <li>burgef.at › Tätigkeitsberichte 2017–2024</li>
      </ul>
    </div>
  </div>
</footer>
"""


def nav_html(aktiv: str) -> str:
    teile = []
    for i, (datei, titel, _, _, _) in enumerate(SEITEN):
        if i == 6:  # Trenner vor den Abgleichen
            teile.append('<span class="sep"></span>')
        cls = ' class="on"' if datei == aktiv else ""
        teile.append(f'<a href="{datei}"{cls}>{html.escape(titel)}</a>')
    return "".join(teile)


def extrahiere_css(template: str) -> str:
    m = re.search(r"<style>(.*?)</style>", template, re.S)
    if not m:
        raise RuntimeError("CSS-Block im Template nicht gefunden")
    return m.group(1)


def lade_css() -> str:
    with io.open(os.path.join(DASH, "template.html"), encoding="utf-8") as fh:
        return extrahiere_css(fh.read())


def shell(css: str, aktiv: str, titel: str, untertitel: str, body: str,
          zusatz_css: str = "") -> str:
    """Vollständige HTML-Seite mit Kopf, Navigation, Inhalt und Fuß."""
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titel)} – Finanzmonitor Land Burgenland</title>
<style>{css}{zusatz_css}</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <nav class="topnav">{nav_html(aktiv)}</nav>
    <h1>{html.escape(titel)}</h1>
    <p class="sub">{html.escape(untertitel)}</p>
  </div>
</header>
{body}
{FOOTER}
</body>
</html>
"""


def ziel_ordner() -> tuple[str, bool]:
    """Liest --out aus der Kommandozeile und legt den Zielordner an."""
    import sys

    ziel = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else DASH
    ziel = ziel if os.path.isabs(ziel) else os.path.join(ROOT, ziel)
    separat = os.path.abspath(ziel) != os.path.abspath(DASH)
    os.makedirs(ziel, exist_ok=True)
    return ziel, separat
