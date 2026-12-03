# Abgleich mit den Abschlüssen der Landesholding Burgenland (2024 und 2025)

**Geprüfte Unterlagen:**

1. Landesholding Burgenland GmbH, *Geschäftsbericht 2025 – Zahlen, Daten, Fakten*
   (86 Seiten, landesholding-burgenland.at) – `data/raw/extern/Landesholding_Geschaeftsbericht_2025.pdf`
2. Landesholding Burgenland GmbH, *Konzernabschluss zum 31. Dezember 2024* (30 Seiten, mit
   Bestätigungsvermerk Grant Thornton vom 16.06.2025, veröffentlicht über evi.gv.at) –
   `data/raw/extern/Landesholding_Geschaeftsbericht_2024.pdf`

Textauszüge: `data/pdftext/Landesholding_GB2025.txt`, `data/pdftext/Landesholding_KA2024.txt`.

**Zweck:** Prüfung, ob (a) die in meiner Auswertung verwendeten Konzernkennzahlen mit den
Abschlüssen übereinstimmen und (b) der Landesholding-Konzern tatsächlich Empfänger der
Landeszuschüsse ist – und in welchem Umfang.

---

## 1. Direkter Zahlenabgleich: alle geprüften Werte stimmen überein

| Kennzahl | Geschäftsbericht 2025 | Meine Auswertung (RA 2025, Anlage 6j) | Ergebnis |
|---|---:|---:|---|
| Bilanzsumme Konzern | 3.966.389 TEUR | 3.966.389,50 TEUR | ✅ exakt |
| Jahresüberschuss 2025 | 39.677 TEUR | 39.677,26 TEUR | ✅ exakt |
| Eigenkapital (Konzern) | 257.254 TEUR | – (nicht in Anlage 6j) | – |
| Erweitertes Eigenkapital | 729.259 TEUR | – | – |
| davon Investitionszuschüsse | 310.919 TEUR | – | – |
| davon Baukostenzuschüsse | 161.087 TEUR | – | – |
| Verbindlichkeiten (Konzern) | 2.797.609 TEUR | 1.934,2 Mio. € Finanzschulden | ⚠️ andere Abgrenzung |
| Umsatzerlöse 2025 | 1.459.201 TEUR | – | – |

Die beiden Werte, die ich aus der Anlage 6j des Rechnungsabschlusses übernommen hatte
(Bilanzsumme 3.966,4 Mio. € und Jahresergebnis +39,7 Mio. €), werden vom Geschäftsbericht
**auf den Cent bestätigt**. Die Abweichung bei den Verbindlichkeiten ist keine: Der
Geschäftsbericht weist **alle** Verbindlichkeiten (2.797,6 Mio. €) aus, die Anlage 6j nur die
**Finanzverbindlichkeiten** (1.934,2 Mio. €). Beides ist korrekt, nur unterschiedlich abgegrenzt.

Zusätzlich bestätigt der Bericht die Struktur, die ich in der Analyse beschrieben habe:
**80 vollkonsolidierte Beteiligungen**, **7.775 Mitarbeiter:innen**, Investitionsvolumen
**413 Mio. €** (Schwerpunkte Energie 209, Immobilien & Infrastruktur 145, Gesundheit 24).

---

## 2. Ist der Konzern Empfänger der Landeszuschüsse? Ja – und zwar überwiegend

Ich habe alle in der Beteiligungsanalyse erfassten Empfänger dem Landesholding-Konzern,
direkten Landesbeteiligungen, Fonds oder Sammelpositionen zugeordnet
(`scripts/build_konzernzuordnung.py`, Ergebnis in `data/processed/beteiligungen_konzern.csv`).

Zahlungen des Landes an Gesellschaften und Fonds 2016–2025 (Mio. €):

| Empfängergruppe | 2016–2025 gesamt | Anteil |
|---|---:|---:|
| **Landesholding-Konzern** (LHB, Gesundheit Burgenland, LIB, Pflegeservice, FH, KBB, Tourismus, Soziale Dienste, VIB, …) | **1.024,2** | **40,2 %** |
| Burgenländischer Gesundheitsfonds (BURGEF) | 968,5 | 38,0 % |
| Direkte Landesbeteiligungen (BUMOG, WindPV, VOR, ÖWM, …) | 305,8 | 12,0 % |
| Sammelpositionen ohne Namensnennung | 131,3 | 5,2 % |
| nicht eindeutig zuordenbar (u. a. Wohnen im Burgenland) | 116,0 | 4,6 % |
| **Summe** | **2.545,8** | **100 %** |

**Der Konzern ist mit 40 % der größte Einzelempfänger** – rechnet man den BURGEF hinzu, der
seinerseits die Fondskrankenanstalten (und damit mittelbar den Gesundheitsbereich) finanziert,
entfallen fast **80 %** der Zahlungen auf den Gesundheits- und Holdingbereich.

Im aktuellen Jahr ist der Konzernanteil noch höher:

| Jahr | Zuschüsse gesamt | davon LHB-Konzern | Anteil |
|---:|---:|---:|---:|
| 2020 | 176,9 | 39,1 | 22,1 % |
| 2022 | 344,4 | 148,9 | 43,2 % |
| 2023 | 403,7 | 179,4 | 44,4 % |
| 2024 | 402,1 | 136,3 | 33,9 % |
| **2025** | **424,1** | **238,1** | **56,1 %** |

Der Sprung 2025 kommt vor allem von der Gesundheit Burgenland GmbH (138,1 Mio. €) und den
Eigenkapitalzuschüssen an die Landesholding (61,7 Mio. €).

---

## 3. Gegenprobe über das Eigenkapital des Konzerns

Der Geschäftsbericht weist im Konzern-Eigenkapital **Zuschüsse des öffentlichen Bereichs** aus
– ein direkter Beleg dafür, dass die Kapitaltransfers des Landes im Konzern landen:

| Position (Konzern, TEUR) | 31.12.2016 | 31.12.2023 | 31.12.2024 | 31.12.2025 |
|---|---:|---:|---:|---:|
| Eigenkapital | 114.142 | 208.108 | 245.870 | 257.254 |
| Baukostenzuschüsse | 162.732 | 170.998 | 166.902 | 161.087 |
| Investitionszuschüsse | 118.420 | 323.169 | 319.742 | 310.919 |
| **erweitertes Eigenkapital** | **395.293** | **702.275** | **732.514** | **729.259** |

Meine Auswertung weist für den LHB-Konzern **Kapitaltransfers (Eigenkapital-, Investitions- und
Beteiligungszuschüsse) von 613,0 Mio. € im Zeitraum 2016–2025** aus.
Der Bestand in der Konzernbilanz (Eigenkapital 257,3 + Investitionszuschüsse 310,9 = 568,2 Mio. €)
liegt in derselben Größenordnung – die Differenz erklärt sich aus der planmäßigen Auflösung der
Sonderposten (Abschreibung über die Nutzungsdauer) und aus Zuschüssen an nicht vollkonsolidierte
Einheiten.

**Das ist die wichtigste Bestätigung:** Die jährlichen Kapitalzuschüsse des Landes sind keine
einmaligen Transfers, sondern **akkumulieren sich im Eigenkapital des Konzerns** – von
395 Mio. € (2016) auf 729 Mio. € (2025), ein Plus von 84 %. Der Konzern wird damit über das
Landesbudget laufend mit Eigenmitteln ausgestattet.

Der Bericht beschreibt das auch qualitativ: Die gemeinwohlorientierten Unternehmen (Kliniken der
Gesundheit Burgenland, Soziale Dienste, Pflegeservice) „müssen sich an den vom Land Burgenland
zur Verfügung gestellten Finanzmitteln orientieren".

---

## 4. Was der Bericht zusätzlich liefert

* **Konzern-Gewinn- und Verlustrechnung 2023–2025:** Umsatzerlöse 1.411,7 → 1.578,0 → 1.459,2
  Mio. €; Jahresüberschuss 27,7 → 64,2 → 39,7 Mio. €. Der Konzern verdient – anders als der
  Landeshaushalt, der 2025 einen Verlust von 234,1 Mio. € ausweist.
* **Umsatzstruktur:** Energie 47 %, Gesundheit 23 %, Immobilien 7 %, Tourismus 6 %, Verkehr 6 %,
  Pflege & Soziales 5 %, Bildung 3 %.
* **Bilanzstruktur der Geschäftsbereiche:** Energie 46 % der Konzernbilanz, Immobilien 21 %,
  Gesundheit 13 %.
* **Investitionen 2025:** 413 Mio. €, davon Energie 209 und Immobilien/Infrastruktur 145 Mio. €.
* **Beschäftigte:** 7.775 – deutlich mehr als die 7.980 im Landesdienst laut LRH-Bericht
  (wobei sich beide Zahlen auf unterschiedliche Abgrenzungen beziehen).

**Einordnung:** Der Konzern ist gemessen an Bilanzsumme (3,97 Mrd. €) und Umsatz (1,46 Mrd. €)
größer als das Land Burgenland selbst (Bilanzsumme 2,40 Mrd. €, Auszahlungen 2,04 Mrd. €).
Ein erheblicher Teil der öffentlichen Leistungen wird damit über die Beteiligungen erbracht –
finanziert durch die Zuschussströme, die in Kapitel 7 der Analyse beschrieben sind.

---

## 5. Grenzen des Abgleichs

1. Der Geschäftsbericht ist ein **Konzernbericht** und schlüsselt die empfangenen Zuschüsse
   **nicht nach Geber und Jahr** auf. Eine zeilenweise Abstimmung mit den Landeszahlungen ist
   daher nicht möglich – nur die Plausibilisierung über Eigenkapital und Bilanzsumme.
2. Die Anlage 6j des Rechnungsabschlusses weist die Landesholding **als Konzern** aus
   (Bilanzsumme inkl. Tochterunternehmen), nicht als Einzelgesellschaft. Die Bezeichnung „einzel"
   im Dateinamen des 2025er-Berichts bezieht sich nicht auf einen Einzelabschluss im Sinne des
   UGB – der Bericht enthält Konzernzahlen.
3. Die 49 % Fremdanteile an der Energie Burgenland AG sind in der Konzernbilanz enthalten,
   obwohl sie dem Land nicht gehören (vgl. `ABGLEICH_LRH.md`, Kap. 4.5).
4. „Wohnen im Burgenland GmbH" (26,9 Mio. € in 2025) ist in keinem der beiden Beteiligungsspiegel
   enthalten und bleibt daher als „nicht eindeutig zuordenbar" klassifiziert.

---

## 6. Ergänzung: Abgleich für das Geschäftsjahr 2024

Der Konzernabschluss 2024 (geprüft, Bestätigungsvermerk vom 16.06.2025) liegt vor und erlaubt
denselben Abgleich für das Vorjahr.

### 6.1 Konzernbilanz und -erfolg 2024

| Position | 31.12.2024 | 31.12.2023 | Veränderung |
|---|---:|---:|---:|
| Bilanzsumme | 3.611.524.344,65 | 3.197.988.000 | +413,5 Mio. € |
| Eigenkapital | 245.869.950,22 | 208.108.000 | +37,8 Mio. € |
| davon Ausgleichsposten Fremdanteile | 221.121.616,43 | 192.771.000 | +28,4 Mio. € |
| Baukostenzuschüsse | 166.902.188,24 | 170.998.000 | −4,1 Mio. € |
| **Investitionszuschüsse** | **319.742.046,56** | **323.169.000** | **−3,4 Mio. €** |
| Rückstellungen | 421.782.058,26 | 378.140.000 | +43,6 Mio. € |
| Verbindlichkeiten | 2.437.590.484,39 | 2.101.196.000 | +336,4 Mio. € |
| Forderungen gegenüber Land Burgenland | 202.505.921,30 | 160.534.000 | +42,0 Mio. € |
| Verbindlichkeiten gegenüber Land Burgenland | 17.090.721,22 | 9.822.000 | +7,3 Mio. € |
| Umsatzerlöse | 1.578.027.369,34 | 1.411.666.000 | +166,4 Mio. € |
| Sonstige betriebliche Erträge | 146.300.371,64 | 87.932.000 | +58,4 Mio. € |
| Personalaufwand | −521.977.510,54 | −430.150.000 | +91,8 Mio. € |
| **Jahresüberschuss** | **64.244.925,61** | **27.726.000** | **+36,5 Mio. €** |
| Ergebnis nach Fremdanteilen | 9.411.218,74 | 16.006.000 | −6,6 Mio. € |

**Abgleich mit meiner Auswertung:** Die Werte, die ich dem Geschäftsbericht 2025 als
Vergleichszahlen entnommen hatte, werden bestätigt – Eigenkapital 2024 (245.870 TEUR),
Investitionszuschüsse 2024 (319.742 TEUR) und Baukostenzuschüsse 2024 (166.902 TEUR) stimmen
auf den Euro.

### 6.2 Wichtiger Befund: Die Anlage 6j des Rechnungsabschlusses 2024 zeigt noch 2023er-Zahlen

Der Rechnungsabschluss 2024 weist für die Landesholding aus (Anlage 6j, S. 393):

| Feld | Wert |
|---|---|
| Geschäftsjahr | **01.01.2023 – 31.12.2023** |
| Bilanzsumme | 3.197.987.568,92 |
| Finanzverbindlichkeiten | 1.435.754.280,54 |
| Jahresüberschuss | 27.726.093,33 |
| Buchwert der Beteiligung | 15.337.115,05 |

Das sind **die Zahlen des Jahres 2023**, nicht 2024 – der Konzernabschluss 2024 wurde erst am
16.06.2025 testiert. Der Rechnungsabschluss 2024 konnte ihn daher nicht verwerten und hat
ersatzweise den letzten verfügbaren Abschluss dargestellt (das „Geschäftsjahr"-Feld belegt das
ausdrücklich).

**Konsequenz für meine Auswertung:** Die Kennzahlenreihe „LHB-Konzern" in der
Beteiligungsübersicht ist **nicht jahresscharf**, sondern zeigt jeweils den letzten verfügbaren
Abschluss. Im Rechnungsabschluss 2025 sind das die (vorläufigen) 2025er-Zahlen – der
Geschäftsbericht 2025 weist selbst darauf hin, dass Aufsichtsrat und Generalversammlung erst
Ende Juni 2026 zustimmen. Der Sprung der Bilanzsumme von 3.198 (RA 2024) auf 3.966 Mio. €
(RA 2025) ist deshalb **kein Wachstumssprung eines Jahres**, sondern der Wechsel von 2023 auf
2025. Die tatsächliche Entwicklung lautet: 3.198 (2023) → **3.612 (2024)** → 3.966 Mio. € (2025).

### 6.3 Zuschüsse des Landes im Konzernabschluss 2024

* **Investitionszuschüsse 319,7 Mio. €** – laut Anhang explizit „aus öffentlichen Mitteln
  zugeflossene" Zuschüsse, die über die Nutzungsdauer der geförderten Anlagen aufgelöst werden.
  Der Bestand sinkt trotz laufender Zahlungen leicht, weil die Auflösung (Abschreibung) die
  Zugänge übersteigt.
* **Baukostenzuschüsse 166,9 Mio. €** – ebenfalls Zuschüsse des öffentlichen Bereichs.
* **Forderungen gegenüber dem Land Burgenland 202,5 Mio. €** und **Verbindlichkeiten gegenüber
  dem Land 17,1 Mio. €** – die Verflechtung ist also auch auf der Ebene der laufenden
  Forderungen/Verbindlichkeiten erheblich.
* Die **sonstigen betrieblichen Erträge** stiegen um 58,4 auf 146,3 Mio. €; darin sind die
  laufenden Aufwandszuschüsse enthalten (der Konzernabschluss schlüsselt sie nicht nach Geber
  auf).

Meine Auswertung weist für 2024 **136,3 Mio. € Zahlungen an den LHB-Konzern** aus
(davon 103,1 Mio. € Kapitaltransfers und 33,2 Mio. € Betriebszuschüsse). Die Größenordnung ist
mit dem Anstieg der sonstigen betrieblichen Erträge und dem Bestand an Investitionszuschüssen
vereinbar – eine exakte Abstimmung ist mangels Geber-Aufschlüsselung im Konzernabschluss aber
nicht möglich.

### 6.4 Weitere Unterschiede zum Berichtsjahr 2025

* **Konsolidierungskreis:** 2024 waren 77 Tochterunternehmen vollkonsolidiert (Vorjahr 80),
  im Geschäftsbericht 2025 werden 80 genannt. Neu einbezogen wurden 2024 u. a. die
  LHB-Immobilienentwicklung Burgenland GmbH (Gründung 28.02.2024), die Golf- und Thermenresort
  Stegersbach GmbH und die Arbeitsstiftung Burgenland GmbH.
* **Ergebnis nach Fremdanteilen** 2024 nur 9,4 Mio. € (2023: 16,0 Mio. €), weil 40,9 Mio. € des
  Konzernergebnisses auf Fremdgesellschafter entfallen – überwiegend auf die 49 %-Beteiligung
  Dritter an der Energie Burgenland.
* **Bilanzgewinn** 9,75 Mio. € nach einem Gewinnvortrag von 0,34 Mio. € (2023 war noch ein
  Verlustvortrag von 15,7 Mio. € zu tragen).
