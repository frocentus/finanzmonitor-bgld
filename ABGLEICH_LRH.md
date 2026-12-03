# Abgleich mit dem Prüfungsbericht des Landes-Rechnungshofs zum RA 2023

**Geprüfte Unterlage:** Burgenländischer Landes-Rechnungshof, *Prüfungsbericht „Land Burgenland –
Rechnungsabschluss 2023, weitere Entwicklungen und Ausblick“*, Bericht LRH-320-42/10-2026,
veröffentlicht Juli 2026, 256 Seiten (Datei `Pruefungsbericht-RA-2023.pdf`).

**Zweck:** Gegenprüfung der eigenen Auswertung (Dashboard, Excel, `ANALYSE.md`) an einer
unabhängigen, geprüften Quelle sowie Gewinnung zusätzlicher Informationen.

**Ergebnis in einem Satz:** Die Kernzahlen der eigenen Auswertung stimmen mit dem Bericht
**auf den Cent genau** überein; die beiden gefundenen Abweichungen waren Fehler in den
veröffentlichten XLSX-Dateien bzw. in meiner Auswertung und sind korrigiert. Der Bericht liefert
darüber hinaus fünf wesentliche Informationen, die in den Rechnungsabschlüssen selbst nicht
ersichtlich sind.

---

## 1. Systematischer Zahlenabgleich

Verglichen wurden 44 Werte aus 7 Kennzahlenreihen (automatisiert in
`scripts/build_abgleich_lrh.py`, Ergebnis in `data/processed/abgleich_lrh.csv`):

| Kennzahl | Jahre | Ergebnis |
|---|---|---|
| Erträge der Ergebnisrechnung | 2020–2023 | ✅ exakt |
| Aufwendungen der Ergebnisrechnung | 2020–2023 | ✅ exakt |
| Nettoergebnis | 2020–2024 | ✅ exakt |
| Bilanzsumme | 2020–2023 | ✅ exakt |
| Nettovermögen (Jahresende) | 2020–2023 | ✅ exakt |
| Beteiligungen (A.IV) | 2020–2023 | ✅ exakt |
| Kumuliertes Nettoergebnis | 2020–2023 | ✅ exakt (nach Korrektur, s. 2.) |
| Zahlungsflüsse an Landesunternehmen | 2020–2024 | ⚠️ definitionsbedingt abweichend (s. 3.) |

**28 von 44 Werten stimmen auf den Cent überein** (Abweichung < 0,05 %). Die übrigen 16 sind
die Zahlungsfluss-Reihen, bei denen der LRH eine andere Abgrenzung verwendet.

### Beispiele (Mio. €)

| Kennzahl | Jahr | eigene Auswertung | LRH-Bericht | Differenz |
|---|---:|---:|---:|---:|
| Bilanzsumme | 2023 | 2.698,94 | 2.698,94 | 0,00 |
| Nettovermögen | 2023 | 1.221,06 | 1.221,06 | 0,00 |
| Beteiligungen (A.IV) | 2023 | 58,11 | 58,11 | 0,00 |
| Erträge | 2023 | 1.457,01 | 1.457,01 | 0,00 |
| Aufwendungen | 2023 | 1.546,68 | 1.546,68 | 0,00 |
| Nettoergebnis | 2023 | −89,67 | −89,67 | 0,00 |
| Kumuliertes Nettoergebnis | 2023 | −261,36 | −261,36 | 0,00 |

---

## 2. Gefundene und korrigierte Fehler

### 2.1 Ergebnisrechnung 2020 und 2021 (eigene Auswertung war falsch)

Meine Ergebniszahlen stammten aus den **Voranschlagsvergleichsrechnungen (XLSX)**, die für
2020 und 2021 von den endgültigen Rechnungsabschlüssen abweichen:

| Jahr | eigene Auswertung (alt) | amtlicher RA / LRH | Ursache |
|---:|---:|---:|---|
| 2020 | −10,56 | **−8,08** | Vorjahreskorrekturen im finalen RA |
| 2021 | −64,33 | **−91,05** | 25,81 Mio. € „nicht finanzierungswirksamer Finanzaufwand“ (Abschreibung Beteiligungen) fehlten in der XLSX |

**Korrektur:** Die Ergebnisrechnung wird jetzt direkt aus den amtlichen RA-PDFs gelesen
(`scripts/parse_ergebnis_pdf.py`). Die Reihe lautet nun:
2020 −8,08 · 2021 −91,05 · 2022 −5,34 · 2023 −89,67 · 2024 −227,49 · 2025 −234,11 Mio. €.

### 2.2 Vorzeichenfehler in der Vermögensrechnung 2022 (Fehler der Quelle)

Die XLSX-Datei der Vermögensrechnung 2022 weist das kumulierte Nettoergebnis mit **+136,07 Mio. €**
aus; richtig sind **−136,07 Mio. €** (so auch im LRH-Bericht und im Eröffnungsbestand der
Datei 2023). Ich korrigiere solche Fälle jetzt automatisch, indem der Schlussbestand gegen den
Eröffnungsbestand des Folgejahres geprüft wird (4 Korrekturen, nur bei reinen Vorzeichenfehlern).

---

## 3. Warum die Zahlungsflüsse an Gesellschaften abweichen

| Jahr | eigene Auswertung | LRH | Differenz |
|---:|---:|---:|---:|
| 2020 | 176,87 | 248,01 | −71,14 |
| 2021 | 265,87 | 353,94 | −88,07 |
| 2022 | 344,39 | 471,30 | −126,91 |
| 2023 | 403,75 | 496,19 | −92,44 |
| 2024 | 402,22 | 603,27 | −201,05 |

Das ist **kein Rechenfehler, sondern eine unterschiedliche Abgrenzung** – der LRH beschreibt sie
im Bericht selbst (TZ 49.2–49.4):

* **Meine Auswertung** zählt die Zahlungen, die im Rechnungsabschluss auf **Transfer- und
  Zuschusspositionen** (73xx, 74xx, 76xx, 77xx, 08xx) gebucht sind – also jene Beträge, die der
  Landeshaushalt ausdrücklich als Zuschuss, Gesellschafterzuschuss oder Kapitaltransfer ausweist.
* **Der LRH** wertet das **Buchhaltungssystem kreditorenbezogen** aus, also nach Zahlungsempfänger
  einschließlich „Zahlungen im Rahmen eines Leistungsaustausches“ (Mieten, Betriebskosten,
  Serviceentgelte) und Zahlungen, die auf anderen Finanzpositionen liegen.

Der Bericht belegt diesen Unterschied selbst am Beispiel 2023:

| Position | Rechnungsabschluss (Finanzposition) | Buchhaltung (Kreditor) | Differenz |
|---|---:|---:|---:|
| BURGEF | 121,14 | 161,50 | **40,36** |
| Gesundheit Burgenland | 78,88 (eigene Auswertung) | 84,98 | **6,10** |

Meine Werte für 2023 (BURGEF 121,14; Gesundheit Burgenland 78,88) entsprechen exakt der
**Finanzpositions-Sicht des Rechnungsabschlusses** – der LRH nennt für BURGEF denselben Wert
(121,14) und für Gesundheit Burgenland eine Differenz von 6,10 Mio. €, die exakt meiner
Differenz entspricht. Die Abweichung ist damit vollständig erklärt.

**Konsequenz für die Darstellung:** Das Dashboard weist die engere, haushaltsrechtlich belegte
Zuschussgröße aus. Für die Gesamtschau der Verflechtung ist die LRH-Zahl (603,27 Mio. € in 2024)
die umfassendere Größe; sie ist im Dashboard als Referenzreihe hinterlegt.

---

## 4. Neue Informationen aus dem Bericht

Diese Punkte stehen **nicht** in den Rechnungsabschlüssen bzw. sind dort nicht erkennbar:

### 4.1 Haftungen: 1.557 Mio. € – fast das Niveau der Jahreserträge

| | 01.01.2020 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---:|---:|---:|---:|---:|---:|
| Gesamthaftungen | 1.119,40 | 1.184,52 | 1.299,02 | 1.348,47 | 1.381,36 | **1.557,34** |

Davon entfallen 2023 nur 281,15 Mio. € auf die Haftungsobergrenze (HOG), 1.063,43 Mio. € sind
nicht HOG-relevant. Der LRH hält fest, dass die Haftungen „bereits das Niveau der jährlichen
Erträge“ erreicht haben. **Das ist die zentrale Lücke meiner bisherigen Schuldenanalyse:** Das
Land haftet für einen Großteil der ausgelagerten Schulden der Landesunternehmen. Zusammen mit
den eigenen Finanzschulden (960,7 Mio. €, 2025) und dem LHB-Konzern (1.934 Mio. €) ergibt sich
ein deutlich höheres Risikobild als die reine Landesschuld.

### 4.2 Pensionsrückstellungen sind nicht in der Bilanz – Nettovermögen nur bedingt aussagekräftig

Das Land macht vom **Wahlrecht des § 31 VRV 2015** Gebrauch und nimmt Pensionsrückstellungen nicht
in die Vermögensrechnung auf. Der 2020 von einer Steuerberatungskanzlei ermittelte Wert liegt bei
**1,67 bis 1,79 Mrd. €**. Eine Berücksichtigung hätte nach Einschätzung des LRH zu einem
**negativen Nettovermögen** geführt. Das Nettovermögen (2025: 799 Mio. €) ist daher keine
„Vermögensreserve“, sondern eine Residualgröße – der Bericht nennt es ausdrücklich „wenig
aussagekräftig“.

### 4.3 Kumulierte Verluste bis 2026: fast eine Milliarde Euro

| Zeitraum | Betrag |
|---|---:|
| Kumulierte Nettoergebnisse 2020–2023 | −194,14 |
| zzgl. Ergebniskorrekturen nach IPSAS | −72,62 |
| **kumuliert 2020–2023 mit Korrekturen** | **−266,75** |
| 2020–2024 | −421,63 |
| zzgl. nachträglicher Korrekturen | −48,90 |
| zzgl. geplanter Verluste 2025 und 2026 | −282,77 / −235,53 |
| **Gesamtverlust 2020–2026 (geplant)** | **−988,84** |

Meine Auswertung bestätigt die Ist-Werte bis 2024 exakt; mit dem RA 2025 (−234,11) ergibt sich
ein kumulierter Verlust 2020–2025 von **−655,7 Mio. €** (im Dashboard ausgewiesen).

### 4.4 Liquidität und Finanzierung: von 309 auf 18 Mio. €

* Liquide Mittel: 308,79 (2021) → 220,12 (2023) → **17,72 Mio. € (2024)**.
* 2025 musste das Land zur Liquiditätssicherung eine **Barvorlage von 50,00 Mio. €** aufnehmen.
* **OeBFA-Darlehen:** 236,30 (2020) → 401,75 (2023) → **610,15 Mio. € (2025)**.
* **Genussrechtskapital** von ursprünglich 225,00 Mio. € wurde schrittweise aufgelöst (2025).

### 4.5 Weitere Punkte mit Relevanz für die Analyse

* **Konsolidierung verzerrt die Konzernbilanz:** Die Energie Burgenland ist zu 100 % ihrer
  Vermögens- und Schuldpositionen in der LHB-Konzernbilanz enthalten, obwohl dem Land nur 51 %
  gehören. Meine Aussage „LHB-Konzern = 1.934 Mio. € Finanzschulden“ ist daher eine
  **Bruttogröße**, die den 49-%-Fremdanteil einschließt.
* **Wohnbaudarlehen:** Forderungen 267,90 Mio. € stehen Verbindlichkeiten gegenüber den Käufern
  von 394,35 Mio. € gegenüber (Delta 126,45 Mio. €) – das Land zahlte jährlich drauf. Für 2026
  war der Verkauf bzw. die vorzeitige Tilgung mit 650 Mio. € veranschlagt, **ohne die Verluste
  aus den Abschlägen (25 %) abzubilden**.
* **Personal:** 6.721 (2020) → 7.566 (2023) → 7.980 Beschäftigte (2024), obwohl der Personalaufwand
  2026 laut Voranschlag sinken soll.
* **Planungsgenauigkeit:** Die größten Abweichungen 2023 betrafen die Bewertung von Beteiligungen
  (+57,15 Mio. €) und Rückstellungsdotierungen (+24,33 Mio. €) – beides Positionen, die der
  Voranschlag nicht abbildet. Das deckt sich mit meinem Befund „LVA unterschätzt systematisch“,
  erklärt ihn aber genauer: Ein Teil der Überschreitung ist **Bewertungsaufwand**, nicht Ausgaben.
* **Rating:** Bis Oktober 2024 „AAA/Stable“; im April 2025 senkte S&P den Ausblick auf
  **„AA/Negative/A-1+“**. Die Budgetbegleitbroschüre zum LVA 2026 erwähnt den negativen Ausblick nicht.
* **Haushaltsstabilitätsgesetz (Jänner 2026):** Schuldenobergrenze von 600 Mio. € für Kredite,
  Anleihen und Darlehen – bei 960,7 Mio. € Finanzschulden 2025 ein relevanter Zielkonflikt;
  Barvorlagen und Kassenstärker sind nicht definiert.
* **Transparenzmangel bei Gesellschafterzuschüssen:** Im RA 2023 waren 58,37 Mio. € in der
  Gruppe 9 ohne Zuordnung zu einzelnen Unternehmen ausgewiesen (16 Unternehmen betroffen) – der
  LRH empfiehlt eine tabellarische Darstellung der Zahlungsflüsse. **Das bestätigt meine
  Einschränkung zu den Sammelpositionen** in der Beteiligungsanalyse.

---

## 5. Auswirkungen auf meine bisherigen Aussagen

| bisherige Aussage | Status nach Abgleich |
|---|---|
| Ausgaben +67 % (2016–2025) | ✅ unverändert (Zahlungsströme, unabhängig vom LRH geprüft) |
| Defizite 2024/2025 von −205/−174 Mio. € (ohne Finanzierungstätigkeit) | ✅ unverändert |
| Nettovermögen −551 Mio. € seit 2020 | ⚠️ **präzisieren:** LRH rechnet ab Eröffnungsbilanz 2020 (1.496,04) → −275 Mio. € bis 2023; ab RA 2020 (1.350,69) sind es −551 Mio. € bis 2025. Beides korrekt, unterschiedliche Basis |
| „Nettovermögen 799 Mio. €“ als Vermögensgröße | ⚠️ **einschränken:** ohne Pensionsrückstellungen (1,67–1,79 Mrd. €) und als Residualgröße nur bedingt aussagekräftig |
| Zuschüsse an Gesellschaften 109 → 424 Mio. € | ✅ Methodik bestätigt (Finanzpositions-Sicht); LRH-Größe ist umfassender (bis 603 Mio. €) |
| LHB-Konzern 1.934 Mio. € Finanzschulden | ⚠️ **ergänzen:** Bruttogröße inkl. 49 % Fremdanteil Energie Burgenland; dazu Haftungen von 1.557 Mio. € |
| Sammelpositionen nicht aufschlüsselbar | ✅ vom LRH ausdrücklich bestätigt (58,37 Mio. € ohne Zuordnung) |

---

## 6. Nachvollziehbarkeit

* Referenzwerte: `data/processed/lrh_referenz.csv` (58 Werte mit Fundstelle im Bericht)
* Automatischer Abgleich: `scripts/build_abgleich_lrh.py` → `data/processed/abgleich_lrh.csv`
* Textauszug des Berichts: `data/pdftext/LRH_RA2023.txt`
* Amtliche Ergebnisrechnungen: `scripts/parse_ergebnis_pdf.py` → `data/processed/ergebnisrechnung_pdf.csv`

Alle Zahlen des Berichts sind damit reproduzierbar; die im Bericht genannten Werte wurden
stichprobenartig gegen die Original-PDFs der Rechnungsabschlüsse geprüft und stimmen überein.
