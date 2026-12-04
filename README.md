# Finanzmonitor Land Burgenland 2016–2026

[![Website](https://img.shields.io/badge/Website-frocentus.github.io%2Ffinanzmonitor--bgld-b3272d)](https://frocentus.github.io/finanzmonitor-bgld/)
[![Website bauen und veröffentlichen](https://github.com/frocentus/finanzmonitor-bgld/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/frocentus/finanzmonitor-bgld/actions/workflows/deploy-pages.yml)

Auswertung aller Landesvoranschläge und Rechnungsabschlüsse des Landes Burgenland ab 2016 –
von den Originaldokumenten über eine konsistente Datenbasis bis zum interaktiven Dashboard.

## Ergebnisse

| Datei | Inhalt |
|---|---|
| [`dashboard/index.html`](dashboard/index.html) | **Website-Einstieg**: Dashboard mit Navigation zu allen Berichten |
| [`dashboard/konzern.html`](dashboard/konzern.html) | **Konzern Burgenland**: Land und Landesholding-Konzern in einer konsolidierten Rechnung |
| [`dashboard/analyse.html`](dashboard/analyse.html) | Analyse der Landesfinanzen 2016–2026 |
| [`dashboard/wirtschaftsbericht-land.html`](dashboard/wirtschaftsbericht-land.html) | Wirtschaftsbericht Land Burgenland 2024 |
| [`dashboard/wirtschaftsbericht-landesholding.html`](dashboard/wirtschaftsbericht-landesholding.html) | Wirtschaftsbericht Landesholding-Konzern 2024 |
| [`dashboard/abgleich-lrh.html`](dashboard/abgleich-lrh.html) | Abgleich mit dem Prüfungsbericht des Landes-Rechnungshofs |
| [`dashboard/abgleich-landesholding.html`](dashboard/abgleich-landesholding.html) | Abgleich mit den Abschlüssen der Landesholding |
| [`dashboard/methodik.html`](dashboard/methodik.html) | Datenbasis, Methodik, Reproduzierbarkeit |
| [`export/Burgenland_Finanzen_2016-2026.xlsx`](export/Burgenland_Finanzen_2016-2026.xlsx) | Excel-Arbeitsmappe mit allen Zeitreihen, Detaildaten und Diagrammen |

Die Berichte liegen zusätzlich als Markdown vor (`ANALYSE.md`, `WIRTSCHAFTSBERICHT_LAND.md`,
`WIRTSCHAFTSBERICHT_LANDESHOLDING.md`, `ABGLEICH_LRH.md`, `ABGLEICH_LANDESHOLDING.md`);
die HTML-Seiten werden daraus automatisch erzeugt. Die Seite **Konzern Burgenland** wird
programmatisch aus `scripts/build_konzern.py` aufgebaut (konsolidierte Rechnung Land +
Landesholding-Konzern 2024).

Die Website benötigt keine Server-Komponente: `dashboard/index.html` im Browser öffnen, fertig.
Alle Unterseiten sind über die Menüleiste im Kopf erreichbar und funktionieren offline.

## Veröffentlichung auf GitHub Pages

Die Website wird bei jedem Push auf `main` automatisch gebaut und veröffentlicht:

**https://frocentus.github.io/finanzmonitor-bgld/**

Der Workflow [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml) läuft bei
jedem Push auf `main`, bei Pull Requests (dort nur Build-Prüfung, kein Deployment) und manuell
über `workflow_dispatch`. Er durchläuft vier Schritte:

1. **Website erzeugen** – `python scripts/build_site.py --out _site` wandelt die Markdown-Berichte
   in HTML um und rendert das Dashboard aus `template.html` + `data.json`.
2. **Ergebnis prüfen** – der Build bricht ab, wenn eine der acht Seiten fehlt oder die
   Navigation nicht enthalten ist.
3. **Artefakt hochladen** – `actions/upload-pages-artifact`.
4. **Veröffentlichen** – `actions/deploy-pages` schiebt das Artefakt auf GitHub Pages.

Voraussetzung im Repository: **Settings → Pages → Source: „GitHub Actions"**. Der Workflow
benötigt `pages: write` und `id-token: write` (bereits gesetzt).

Lokal bauen:

```bash
pip install -r requirements.txt
python scripts/build_site.py            # nach dashboard/
python scripts/build_site.py --out _site  # getrennt, wie in der CI
```

Die generierten HTML-Dateien sind nicht im Repository (siehe `.gitignore`) – sie entstehen beim
Build aus den Markdown-Quellen, `dashboard/template.html` und `dashboard/data.json`.


## Datenquellen

Alle Dokumente stammen von burgenland.at (Verwaltung → Abteilung 3 – Finanzen):

* **Landesvoranschläge 2016–2026** – LVA/PDF, Erläuterungen, Detailbudgets (XLSX), Nachtragsvoranschläge
* **Rechnungsabschlüsse 2016–2025** – RA/PDF, Beilagen, Erläuterungen, Aufstellungen,
  Voranschlagsvergleichsrechnungen (XLSX), Vermögensrechnungen (XLSX)
* **Querschnitte** – Voranschlags- und Rechnungsquerschnitte, Schuldennachweise
* **Beteiligungen** – Konzernabschluss 2024 und Geschäftsbericht 2025 der Landesholding Burgenland
  GmbH sowie Geschäftsberichte 2018–2025 der Gesundheit Burgenland (KRAGES)

**89 Dokumente, rund 290 MB**, heruntergeladen und versioniert in `data/raw/<Typ>/<Jahr>/`.
Die vollständige Liste inkl. URL und Dateigröße steht in `data/raw/manifest.json`.
Dazu kommen die Abschlüsse der Beteiligungen (Landesholding, Gesundheit Burgenland) in
`data/raw/extern/`.

## Aufbau des Projekts

```
data/
  raw/            Originaldokumente (PDF, XLSX) + manifest.json
  pdftext/        Textauszüge der ausgewerteten PDFs (Nachvollziehbarkeit)
  processed/      Zwischen- und Endergebnisse als CSV
dashboard/
  index.html      fertiges Dashboard (Daten eingebettet)
  template.html   Vorlage mit Platzhalter __DATA__
  data.json       Datengrundlage des Dashboards
export/           Excel-Arbeitsmappe
scripts/          vollständige, wiederholbare Pipeline
```

### Pipeline

```powershell
python scripts/download.py             # 1. Dokumente laden (idempotent, nutzt Cache)
python scripts/parse_lva_doppik.py     # 2. LVA-Detailbudgets 2020-2026 (Positionsebene)
python scripts/parse_ra_doppik.py      # 3. Voranschlagsvergleichsrechnungen 2020-2025
python scripts/parse_kameral.py        # 4. Kameral-extrakte 2016-2019
python scripts/parse_vermoegen.py      # 5. Vermögensrechnungen 2020-2025
python scripts/parse_pdf_querschnitt.py# 6. Voranschlags-/Rechnungsquerschnitte (PDF)
python scripts/parse_pdf_gruppen.py    # 7. Gruppenübersichten der kameralen PDFs
python scripts/parse_ergebnis_pdf.py   # 7b. Ergebnisrechnung aus den amtlichen RA-PDFs
python scripts/build_dataset.py        # 8. konsolidierte Datensätze + Kontrollen
python scripts/build_beteiligungen.py  # 9. Zuschüsse an Gesellschaften und Fonds
python scripts/build_portfolio.py      #10. Beteiligungsportfolio (Anlage 6j, RA 2025)
python scripts/parse_anlage6j.py       #10b. Anlage 6j 2020-2025 (Zeitreihe je Beteiligung)
python scripts/build_lrh_referenz.py   #11. Referenzwerte aus dem LRH-Prüfungsbericht
python scripts/build_abgleich_lrh.py   #12. automatischer Abgleich gegen den LRH-Bericht
python scripts/build_konzernzuordnung.py #12b. Empfänger → Landesholding-Konzern/Fonds
python scripts/build_dashboard_data.py #13. data.json für das Dashboard
python scripts/build_site.py           #14. komplette Website (Dashboard + Berichtsseiten)
python scripts/build_excel.py          #15. Excel-Arbeitsmappe
python scripts/analyse_findings.py     #16. Kennzahlen der Analyse ausgeben
```

Voraussetzungen: Python 3.12 mit `openpyxl`, `pandas`, `pdfplumber`, `xlsxwriter`.

## Methodik

### Zwei Rechnungssysteme

| Zeitraum | System | Datenquelle |
|---|---|---|
| 2016–2019 | Kameralistik (ordentlicher + außerordentlicher Haushalt) | Positionsextrakte (XLSX), Gruppenübersichten (PDF), Querschnitte (PDF) |
| 2020–2026 | VRV 2015 (Ergebnis- und Finanzierungshaushalt) | Detailbudgets, Voranschlagsvergleichsrechnungen, Vermögensrechnungen (XLSX) |

Vergleiche über die Systemgrenze hinweg erfolgen über die **Zahlungsströme**
(Ausgaben ↔ Auszahlungen), weil der Ergebnisbegriff der Kameralistik nicht dem
Ergebnishaushalt der VRV entspricht.

### Abgrenzungen

* **„Ohne Finanzierungstätigkeit“** = laufende Gebarung + Vermögensgebarung (kameral)
  bzw. MVAG-Klassen `op` + `inv` (Doppik). Damit bleiben Schuldenaufnahme/-tilgung,
  Darlehensvergabe und Rücklagenbewegungen außen vor.
* **LVA** = beschlossener Landesvoranschlag (Original), **NVA** = Gesamtvoranschlag nach
  Nachtrag, **RA** = Rechnungsabschluss (Ist).
* Kameral 2016–2019 ohne Fonds und Teilrechnungsanschläge.
* MVAG-Codes wurden dort, wo die Quelle sie fehlerhaft vergibt (z. B. „Gruppe 4“ für Kunst und
  Kultur in der Vergleichsrechnung 2025), über den Gruppennamen korrigiert.
* **Zuschüsse an Gesellschaften** werden aus den Transferposten (73xx, 74xx, 76xx, 77xx, 08xx)
  und dem Positionstext zugeordnet. Mieten, Betriebskosten und Leistungsentgelte (70xx–72xx)
  zählen nicht dazu. Nicht namentlich aufgeschlüsselte Sammelpositionen („Transfers an
  Beteiligungen des Landes“, „Transfers an Unternehmen“) bleiben als eigene Kategorie sichtbar.
  Der BURGEF ist ein Fonds (Krankenanstaltenfinanzierung), kein Unternehmen, und wird getrennt
  ausgewiesen.

### Validierung

Jede Extraktion wird gegen die veröffentlichten Summen geprüft:

* LVA 2024/2025/2026: Summe der Einzelpositionen = Summe der Summenzeilen der Detailbudgets
  (Abweichung 0,000 Mio. €).
* LVA 2016–2019: Gruppenübersichten aus PDF = Positionsextrakte = Voranschlagsquerschnitte
  (z. B. LVA 2019: 1.186,65 Mio. € in allen drei Quellen).
* RA 2016–2019: Rechnungsquerschnitt = Gliederung nach Gruppen (z. B. 2016: 1.301,1 Mio. €).
* Vermögensrechnung: Summe Aktiva = Summe Passiva in allen Jahren; Vorzeichenfehler einzelner
  Jahre werden über den Eröffnungsbestand des Folgejahres korrigiert.
* **Externer Abgleich:** 28 von 44 Kennzahlen stimmen auf den Cent mit dem Prüfungsbericht des
  Landes-Rechnungshofs zum RA 2023 überein (`ABGLEICH_LRH.md`). Die übrigen Werte weichen
  definitionsbedingt ab (Finanzposition vs. kreditorbezogene Buchhaltungsauswertung).
* Ergebnisrechnung 2020/2021 wird direkt aus den amtlichen RA-PDFs gelesen, weil die
  Voranschlagsvergleichsrechnungen (XLSX) hier abweichen.

## Zahlenstand und Korrekturen

**Datenstand:** 4. Dezember 2026. Berücksichtigt sind Rechnungsabschlüsse bis 2025 und
Landesvoranschläge bis 2026 (LVA 2026 als aktueller Beschluss).

### Quellen je Datensatz

| Datensatz | Quelle | Stand |
|---|---|---|
| Kennzahlen, Gruppen, Untergliederungen 2016–2026 | burgenland.at, Abteilung 3 – Finanzen | RA 2025 / LVA 2026 |
| Ergebnisrechnung 2020/2021 | amtliche RA-PDFs (nicht die VAVR-XLSX) | RA 2021 |
| Vermögensrechnung 2020–2025 | Vermögensrechnungen (XLSX) | RA 2025 |
| Haftungen, Personalstand | LRH-Prüfungsbericht zum RA 2023 | 2024 |
| Beteiligungen 2020–2025 | Anlage 6j der Rechnungsabschlüsse | RA 2025 |
| Konzern Landesholding | geprüfter Konzernabschluss 2024, Geschäftsbericht 2025 | 2025 |
| Gesundheit Burgenland | Geschäftsberichte 2018–2025 | 2025 |
| Burgenländischer Gesundheitsfonds | Tätigkeitsberichte 2023 und 2024 | 2024 |

### Dokumentierte Korrekturen

1. **Ergebnisrechnung 2020/2021:** Die Werte aus den Voranschlagsvergleichsrechnungen (XLSX)
   wichen von den amtlichen Rechnungsabschlüssen ab (−10,56 bzw. −64,33 Mio. € statt −8,08 bzw.
   −91,05 Mio. €; es fehlte ein Finanzaufwand von 25,81 Mio. €). Seit der Korrektur werden die
   PDFs gelesen.
2. **Kumuliertes Nettoergebnis 2022:** Die Vermögensrechnung wies das kumulierte Nettoergebnis
   mit positivem Vorzeichen aus (+136,07 statt −136,07 Mio. €). Fehlerhafte Vorzeichen werden
   automatisch über den Eröffnungsbestand des Folgejahres erkannt und korrigiert (vier Fälle).
3. **Anlage 6j — Jahresversatz:** Der Rechnungsabschluss 2024 weist für die Landesholding noch
   die Zahlen des Geschäftsjahres 2023 aus, der Rechnungsabschluss 2025 bereits (vorläufige)
   2025er-Werte. Die Zeitreihe der Beteiligungen ist daher nicht durchgehend jahresscharf.
4. **BURGEF — Abgrenzung:** Die Zahlungen des Landes an den Gesundheitsfonds im
   Rechnungsabschluss (118,2 Mio. € in 2024) und die „Beiträge des Landes" im Tätigkeitsbericht
   des Fonds (165,4 Mio. €) sind nicht identisch abgegrenzt. Beide Werte werden getrennt
   ausgewiesen, die Differenz ist dokumentiert.

## Bekannte Einschränkungen

* **Strukturbruch Gesundheit 2017:** Die Krankenanstalten (KRAGES) wurden aus dem
  Landeshaushalt herausgelöst; die Gruppe 5 fällt von 235,7 auf 121,9 Mio. €.
* **Sondereffekt 2026:** 650 Mio. € aus der Verwertung von Wohnbauförderdarlehen und
  213,6 Mio. € Darlehensaufnahmen prägen den Voranschlag; der positive Saldo „ohne
  Finanzierungstätigkeit“ ist kein struktureller Überschuss.
* **Kein vergleichbarer Schuldenstand vor 2020:** Die kameralen Schuldennachweise enthalten
  nur die Landesdarlehen (rund 270–278 Mio. €), nicht die gesamten Finanzschulden.
* Die kameralen Salden sind systematisch null (Haushaltsausgleich); Defizite zeigen sich nur
  in der laufenden Gebarung bzw. im Finanzierungssaldo.

## Lizenz

Texte und Auswertungen: **CC BY 4.0**, Quellcode: **MIT** – Details in [`LICENSE.md`](LICENSE.md).
Die ausgewerteten amtlichen Dokumente unterliegen den Nutzungsbedingungen der jeweiligen
Herausgeber und sind nicht Teil dieses Repositories.
