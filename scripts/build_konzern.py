"""
Erzeugt den Inhalt der Seite „Konzern Burgenland" (Land + Landesholding-Konzern).

Datenbasis 2024:
  Land  – Rechnungsabschluss 2024 (Ergebnisrechnung, Vermögensrechnung, Anlage 6g)
  Konzern – geprüfter Konzernabschluss 2024 der Landesholding Burgenland GmbH
  Interne Transfers – eigene Auswertung der Positionsebene (beteiligungen_positionen.csv)
"""

# ---------------------------------------------------------------- Daten (Mio EUR)
LAND = dict(
    aufwand=1798.8, ertraege=1571.3, saldo=-227.5,
    personal=400.0, sach=131.0, transfer=1144.1, finanz=91.4, afa=31.7,
    finanzschulden=796.6, investitionen=21.1, beschaeftigte=7980, haftungen=1557.3,
)
KONZERN = dict(
    aufwand=1732.6, ertraege=1796.7, saldo=64.2,
    personal=522.0, material=800.6, abschreibungen=143.5, sonstige=219.9,
    finanz=32.7, steuern=13.9,
    finanzschulden=1693.0, investitionen=425.7, beschaeftigte=7335,
)
INTERN = dict(gesamt=136.3, operativ=33.2, kapital=103.1)

KONS = dict(
    aufwand=LAND["aufwand"] + KONZERN["aufwand"] - INTERN["gesamt"],
    ertraege=LAND["ertraege"] + KONZERN["ertraege"] - INTERN["operativ"],
)
KONS["saldo"] = KONS["ertraege"] - KONS["aufwand"]
KONS["personal"] = LAND["personal"] + KONZERN["personal"]
KONS["sach"] = LAND["sach"] + KONZERN["material"] + KONZERN["sonstige"]
KONS["transfer"] = LAND["transfer"] - INTERN["gesamt"]
KONS["afa"] = LAND["afa"] + KONZERN["abschreibungen"]
KONS["finanz"] = LAND["finanz"] + KONZERN["finanz"]
KONS["steuern"] = KONZERN["steuern"]
KONS["finanzschulden"] = LAND["finanzschulden"] + KONZERN["finanzschulden"]
KONS["investitionen"] = LAND["investitionen"] + KONZERN["investitionen"]
KONS["beschaeftigte"] = LAND["beschaeftigte"] + KONZERN["beschaeftigte"]
KONS["haftungen"] = LAND["haftungen"]

# Aufwendungen des Landes nach Aufgabenbereichen (Gruppen 0–9), 2024
AUFGABEN_LAND = [
    ("Gesundheit", 266.7), ("Soziale Wohlfahrt und Wohnbauförderung", 416.4),
    ("Unterricht, Erziehung, Sport und Wissenschaft", 374.0),
    ("Vertretungskörper und allgemeine Verwaltung", 330.2),
    ("Finanzwirtschaft", 207.0), ("Wirtschaftsförderung", 91.5),
    ("Straßen- und Wasserbau, Verkehr", 72.7), ("Kunst, Kultur und Kultus", 21.2),
    ("Öffentliche Ordnung und Sicherheit", 15.0), ("Dienstleistungen", 3.9),
]
# Umsatzerlöse des Konzerns nach Tätigkeitsbereichen, 2024
AUFGABEN_KONZERN = {
    "Energie": 906.9, "Gesundheit": 308.2, "Tourismus": 84.9, "Verkehr": 73.9,
    "Soziales & Pflege": 68.7, "Immobilien & Infrastruktur": 55.9, "Bildung": 44.3,
    "Wirtschaft": 18.3, "Kultur": 12.3, "Sport": 1.7, "Sonstige": 3.1,
}
MATRIX = [
    ("Gesundheit", 266.7, 308.2),
    ("Soziales und Pflege", 416.4, 68.7),
    ("Bildung", 374.0, 44.3),
    ("Verwaltung", 330.2, 3.1),
    ("Finanzwirtschaft", 207.0, 0.0),
    ("Verkehr", 72.7, 73.9),
    ("Wirtschaft", 91.5, 18.3),
    ("Energie", 0.0, 906.9),
    ("Tourismus", 0.0, 84.9),
    ("Immobilien", 0.0, 55.9),
    ("Kultur und Sport", 21.2, 14.0),
    ("Sicherheit", 15.0, 0.0),
    ("Dienstleistungen", 3.9, 0.0),
]
# Interne Transfers 2024 nach Empfängergruppe (eigene Auswertung)
TRANSFERS = [
    ("Konzernfinanzierung (Eigenkapital, Holding)", 58.4),
    ("Gesundheit (Krankenanstalten)", 42.2),
    ("Soziales und Pflege", 16.2),
    ("Bildung (Fachhochschule, Haydn)", 13.6),
    ("Wirtschaft (Businessparks, Digital)", 2.5),
    ("Verkehr (Infrastruktur, Seebahn)", 1.6),
    ("Tourismus (Gästehäuser)", 1.4),
    ("Immobilien (Landesimmobilien)", 0.5),
]
SCHULDEN_LAND = [(2020, 868.7), (2021, 866.2), (2022, 824.9), (2023, 831.1),
                 (2024, 796.6), (2025, 960.7)]
SCHULDEN_KONZERN = [(2023, 1435.8), (2024, 1693.0), (2025, 1934.2)]

# Gesundheit Burgenland (KRAGES) – Geschäftsberichte 2018–2025, Werte in TEUR
GESUND = [
    # Jahr, Umsatzerlöse, Bilanzsumme, Anlagevermögen, Eigenkapital, Abgang vor Deckung, Zahlung Land
    (2016, 158647, 138358, 60957, 29664, None, 25.8),
    (2017, 165573, 196066, 63701, 77077, None, 15.5),
    (2018, 174819, 205026, 73364, 77077, None, 8.6),
    (2019, 180901, 367176, 81380, 77077, None, 48.3),
    (2020, 197736, 390825, 89935, 77077, 6.0, 4.4),
    (2021, 210173, 423257, 131405, 77077, 31.4, 58.0),
    (2022, 220353, 431073, 189520, 77077, 26.6, 60.3),
    (2023, 252975, 453074, 235204, 77077, 90.5, 78.9),
    (2024, 309357, 492714, 262343, 77077, 42.2, 42.2),
    (2025, 337910, 523807, 265333, 58270, -18.8, 138.1),
]
GESUND_2025 = dict(mitarbeiter=2792, betten=633, stationaer=35289, ambulant=183066,
                   operationen=20577, geburten=948, einwohner=None)

# Burgenländischer Gesundheitsfonds – Tätigkeitsberichte 2023/2024, Mio EUR
BURGEF_BILANZ = [
    # Jahr, Bilanzsumme, Forderungen, Bankguthaben, Rücklagen, Rückstellungen, Verbindlichkeiten, davon KA
    (2022, 76.9, 56.0, 19.9, 9.1, 8.9, 57.9, 45.1),
    (2023, 78.3, 56.2, 22.1, 9.7, 6.3, 62.3, 50.7),
    (2024, 73.9, 52.9, 21.0, 13.4, 4.1, 56.4, 53.8),
]
BURGEF_MITTEL = [
    # (Position, 2024) – Summe 428,6
    ("Beiträge der Sozialversicherung", 188.4),
    ("Beiträge des Landes", 165.4),
    ("Beiträge des Bundes", 36.7),
    ("Beiträge der Gemeinden", 21.4),
    ("Sonstige Mittel und Erträge", 16.7),
]
BURGEF_VERWENDUNG = [
    # (Position, 2024) – Summe 428,6
    ("Zahlungen an Fondskrankenanstalten", 402.5),
    ("Strukturmittel (Planung, Gesundheitsförderung)", 19.4),
    ("Verwaltungsaufwand", 1.7),
    ("Betriebsergebnis (Zuführung zu Rücklagen)", 3.7),
]


def f(x, d=1):
    """Deutsche Zahlformatierung mit typografischem Minus."""
    return (f"{x:,.{d}f}".replace(",", "·").replace(".", ",").replace("·", ".")
            .replace("-", "\u2212"))


def bar(label, wert, maxwert, farbe="var(--rot)", zusatz="", d=1):
    breite = max(wert / maxwert * 100, 1.5) if maxwert else 0
    return (f'<div class="bar-row"><span class="bar-label">{label}</span>'
            f'<span class="bar-track"><span class="bar-fill" style="width:{breite:.1f}%;'
            f'background:{farbe}"></span></span>'
            f'<span class="bar-val">{f(wert, d)}{zusatz}</span></div>')


def kpi(label, wert, einheit, note):
    return (f'<div class="card kpi"><div class="label">{label}</div>'
            f'<div class="value">{wert}<small>{einheit}</small></div>'
            f'<div class="note">{note}</div></div>')


def konzern_body() -> str:
    max_matrix = max(a + b for _, a, b in MATRIX)
    matrix_zeilen = "".join(
        f'<tr><td>{name}</td><td class="num">{f(a) if a else "–"}</td>'
        f'<td class="num">{f(b) if b else "–"}</td>'
        f'<td class="num"><b>{f(a + b)}</b></td>'
        f'<td class="mbar"><span style="width:{(a + b) / max_matrix * 100:.1f}%"></span></td></tr>'
        for name, a, b in sorted(MATRIX, key=lambda r: -(r[1] + r[2])))

    max_transfer = TRANSFERS[0][1]
    transfer_zeilen = "".join(
        f'<tr><td>{name}</td><td class="num">{f(w)}</td>'
        f'<td class="mbar"><span style="width:{w / max_transfer * 100:.1f}%"></span></td></tr>'
        for name, w in TRANSFERS)

    max_schuld = max(max(v for _, v in SCHULDEN_LAND), max(v for _, v in SCHULDEN_KONZERN))
    konzern_dict = dict(SCHULDEN_KONZERN)
    schuld_zeilen = ""
    for jahr, land in SCHULDEN_LAND:
        schuld_zeilen += (
            f'<div class="bar-row"><span class="bar-label">{jahr}</span>'
            f'<span class="bar-track"><span class="bar-fill" '
            f'style="width:{land / max_schuld * 100:.1f}%;background:var(--rot)"></span></span>'
            f'<span class="bar-val">{f(land)}</span></div>')
        if jahr in konzern_dict:
            konzern = konzern_dict[jahr]
            schuld_zeilen += (
                f'<div class="bar-row sub"><span class="bar-label"></span>'
                f'<span class="bar-track"><span class="bar-fill" '
                f'style="width:{konzern / max_schuld * 100:.1f}%;background:var(--blau)"></span></span>'
                f'<span class="bar-val">{f(konzern)}</span></div>')

    aufwand_teile = [
        ("Personalaufwand", KONS["personal"], "var(--rot)"),
        ("Sach- und Materialaufwand", KONS["sach"], "var(--rot)"),
        ("Transfers an Dritte", KONS["transfer"], "var(--blau)"),
        ("Abschreibungen", KONS["afa"], "var(--gold)"),
        ("Finanzaufwand", KONS["finanz"], "var(--ink-soft)"),
    ]

    # ---- Gesundheit Burgenland
    max_umsatz = max(g[1] for g in GESUND)
    gesund_zeilen = ""
    for jahr, umsatz, bilanz, anlage, ek, abgang, land in GESUND:
        ab_txt = "–" if abgang is None else f(abgang)
        if jahr == 2025:
            ab_txt = f'<span class="neg">{f(abgang)}*</span>'
        gesund_zeilen += (
            f'<tr><td>{jahr}</td><td class="num">{f(umsatz / 1000)}</td>'
            f'<td class="num">{f(bilanz / 1000)}</td><td class="num">{f(anlage / 1000)}</td>'
            f'<td class="num">{f(ek / 1000)}</td><td class="num">{ab_txt}</td>'
            f'<td class="num">{f(land)}</td></tr>')

    gesund_bars = "".join(
        bar(str(jahr), umsatz / 1000, max_umsatz / 1000, "var(--rot)")
        for jahr, umsatz, *_ in GESUND[-6:])

    # ---- Burgenländischer Gesundheitsfonds
    burgef_bilanz_zeilen = "".join(
        f'<tr><td>{jahr}</td><td class="num">{f(bilanz)}</td><td class="num">{f(ford)}</td>'
        f'<td class="num">{f(bank)}</td><td class="num">{f(rueck)}</td>'
        f'<td class="num">{f(rueckst)}</td><td class="num">{f(verb)}</td>'
        f'<td class="num"><b>{f(ka)}</b></td></tr>'
        for jahr, bilanz, ford, bank, rueck, rueckst, verb, ka in BURGEF_BILANZ)

    max_mittel = max(w for _, w in BURGEF_MITTEL)
    burgef_herkunft = "".join(
        bar(name, w, max_mittel, "var(--blau)") for name, w in BURGEF_MITTEL)
    max_verw = max(w for _, w in BURGEF_VERWENDUNG)
    burgef_verwendung = "".join(
        bar(name, w, max_verw, "var(--rot)") for name, w in BURGEF_VERWENDUNG)

    return f"""
<main class="wrap">

  <section class="card intro-card">
    <h2>Warum eine konsolidierte Rechnung?</h2>
    <p>Das Land Burgenland erbringt einen erheblichen Teil seiner Leistungen nicht selbst, sondern
      über die <b>Landesholding Burgenland GmbH</b> und ihre Tochtergesellschaften – Krankenanstalten,
      Pflege, Bildung, Kultur, Verkehr, Immobilien und Energie. Beide Rechenwerke getrennt zu lesen,
      ergibt ein schiefes Bild: Das Land weist 2024 einen Verlust von <b>{f(abs(LAND['saldo']))} Mio. €</b>
      aus, der Konzern einen Gewinn von <b>{f(KONZERN['saldo'])} Mio. €</b> – und in beiden Zahlen
      steckt teilweise <i>dieselbe</i> Überweisung.</p>
    <p>Diese Seite rechnet beide zusammen. Konsolidiert werden der Kernhaushalt des Landes und der
      Konzern der Landesholding. Nicht enthalten sind der Burgenländische Gesundheitsfonds (ein Fonds,
      keine Gesellschaft), die direkten Landesbeteiligungen außerhalb des Konzerns (BUMOG, VOR,
      Wohnen im Burgenland, WindPV) und die Gemeinden.</p>
  </section>

  <div class="grid kpi-grid">
    {kpi("Konsolidierte Ausgaben 2024", f(KONS['aufwand']), " Mio €",
         f"Land {f(LAND['aufwand'])} + Konzern {f(KONZERN['aufwand'])} − intern {f(INTERN['gesamt'])}")}
    {kpi("Konsolidiertes Ergebnis", f(KONS['saldo']), " Mio €",
         f"gegenüber {f(LAND['saldo'])} Mio € im Landeshaushalt")}
    {kpi("Beschäftigte", f(KONS['beschaeftigte'], 0), "",
         f"Land {f(LAND['beschaeftigte'], 0)} + Konzern {f(KONZERN['beschaeftigte'], 0)}")}
    {kpi("Finanzschulden", f(KONS['finanzschulden']), " Mio €",
         f"Land {f(LAND['finanzschulden'])} + Konzern {f(KONZERN['finanzschulden'])}")}
    {kpi("Haftungen des Landes", f(KONS['haftungen']), " Mio €",
         f"{f(KONS['haftungen'] / KONS['aufwand'] * 100, 0)} % der konsolidierten Ausgaben")}
    {kpi("Investitionen", f(KONS['investitionen']), " Mio €",
         f"Land {f(LAND['investitionen'])} + Konzern {f(KONZERN['investitionen'])}")}
  </div>

  <section class="card">
    <h2>Wie aus zwei Haushalten eine Rechnung wird</h2>
    <p class="hint">Aufwand und Ertrag beider Rechenwerke, bereinigt um die Zahlungen des Landes an
      den Konzern. Alle Werte in Mio. €, Rechnungsjahr 2024.</p>
    <div class="table-wrap">
    <table class="k-table">
      <thead><tr><th>Position</th><th class="num">Land</th><th class="num">Konzern</th>
        <th class="num">intern</th><th class="num">konsolidiert</th></tr></thead>
      <tbody>
        <tr><td>Ausgaben / Aufwand</td><td class="num">{f(LAND['aufwand'])}</td>
          <td class="num">{f(KONZERN['aufwand'])}</td>
          <td class="num neg">−{f(INTERN['gesamt'])}</td>
          <td class="num"><b>{f(KONS['aufwand'])}</b></td></tr>
        <tr><td>Einnahmen / Erträge</td><td class="num">{f(LAND['ertraege'])}</td>
          <td class="num">{f(KONZERN['ertraege'])}</td>
          <td class="num neg">−{f(INTERN['operativ'])}</td>
          <td class="num"><b>{f(KONS['ertraege'])}</b></td></tr>
        <tr class="summe"><td>Saldo</td><td class="num neg">{f(LAND['saldo'])}</td>
          <td class="num pos">+{f(KONZERN['saldo'])}</td><td class="num">–</td>
          <td class="num"><b>{f(KONS['saldo'])}</b></td></tr>
      </tbody>
    </table>
    </div>
    <div class="explain">
      <b>Warum 136,3 Mio. € auf der Ausgabenseite, aber nur 33,2 Mio. € auf der Einnahmenseite?</b>
      Von den {f(INTERN['gesamt'])} Mio. €, die das Land 2024 an den Konzern zahlt, sind
      {f(INTERN['kapital'])} Mio. € Kapitaltransfers – Eigenkapitalzufuhren und
      Investitionszuschüsse. Sie erhöhen beim Konzern das Eigenkapital bzw. die
      Investitionszuschüsse und laufen dort <i>nicht</i> durch die Gewinn- und Verlustrechnung.
      Nur die {f(INTERN['operativ'])} Mio. € Betriebszuschüsse sind auf beiden Seiten erfolgswirksam.
    </div>
    <div class="bridge">
      <span class="br-item neg">−{f(abs(LAND['saldo']))}<small>Land</small></span>
      <span class="br-op">+</span>
      <span class="br-item pos">{f(KONZERN['saldo'])}<small>Konzern</small></span>
      <span class="br-op">=</span>
      <span class="br-item">−{f(abs(LAND['saldo'] + KONZERN['saldo']))}<small>Summe</small></span>
      <span class="br-op">+</span>
      <span class="br-item">{f(INTERN['kapital'])}<small>Kapitaltransfers</small></span>
      <span class="br-op">=</span>
      <span class="br-item strong">{f(KONS['saldo'])}<small>konsolidiert</small></span>
    </div>
    <p class="hint" style="margin-top:10px">Der Unterschied zwischen der Summenspalte und dem
      konsolidierten Ergebnis ({f(KONS['saldo'] - (LAND['saldo'] + KONZERN['saldo']), 1)} Mio. €)
      entspricht genau den Kapitaltransfers an den Konzern: Sie sind im Landeshaushalt Aufwand,
      im Konzern dagegen eine Bilanzposition. Gerundungsbedingt weicht die Brücke um 0,1 Mio. € ab.</p>
  </section>

  <section class="card">
    <h2>Wofür das Geld ausgegeben wird</h2>
    <p class="hint">Konsolidierte Ausgaben 2024 nach Aufwandsarten.</p>
    {''.join(bar(name, wert, KONS['aufwand'], farbe) for name, wert, farbe in aufwand_teile)}
    <p class="hint" style="margin-top:8px">Personal- und Transferausgaben machen zusammen
      {f((KONS['personal'] + KONS['transfer']) / KONS['aufwand'] * 100, 0)} % der konsolidierten
      Ausgaben aus – der öffentliche Sektor Burgenland ist überwiegend eine Personal- und
      Umverteilungsmaschine, nicht ein Investitionsbetrieb.</p>
  </section>

  <section class="card">
    <h2>Was der Konzern vom Land bekommt</h2>
    <p class="hint">Zahlungen des Landes an Gesellschaften und Fonds 2024 – insgesamt
      {f(402.2)} Mio. €. Davon entfallen {f(INTERN['gesamt'])} Mio. € auf den
      Landesholding-Konzern.</p>
    {bar("Zuschüsse an alle Gesellschaften und Fonds", 402.2, 402.2, "var(--ink-soft)")}
    {bar("davon an den Landesholding-Konzern", INTERN['gesamt'], 402.2, "var(--rot)")}
    {bar("davon Betriebszuschüsse (erfolgswirksam)", INTERN['operativ'], 402.2, "var(--blau)")}
    {bar("davon Kapitaltransfers", INTERN['kapital'], 402.2, "var(--gold)")}
    <div class="table-wrap" style="margin-top:18px">
    <table class="k-table">
      <thead><tr><th>Empfängergruppe im Konzern</th><th class="num">Mio €</th><th></th></tr></thead>
      <tbody>{transfer_zeilen}</tbody>
    </table>
    </div>
  </section>

  <section class="card">
    <h2>Aufgabenmatrix: wer macht was</h2>
    <p class="hint">Aufwendungen des Landes nach Aufgabenbereichen und Umsatzerlöse des Konzerns nach
      Tätigkeitsbereichen, 2024. Die Spalte „gesamt" ist eine Bruttobetrachtung – die
      {f(INTERN['gesamt'])} Mio. € internen Transfers sind darin noch enthalten.</p>
    <div class="table-wrap">
    <table class="k-table matrix">
      <thead><tr><th>Aufgabe</th><th class="num">Land</th><th class="num">Konzern</th>
        <th class="num">gesamt</th><th></th></tr></thead>
      <tbody>{matrix_zeilen}</tbody>
      <tfoot>
        <tr class="summe"><td>Summe</td><td class="num">{f(LAND['aufwand'])}</td>
          <td class="num">{f(1578.0)}</td><td class="num">{f(LAND['aufwand'] + 1578.0)}</td><td></td></tr>
        <tr class="summe"><td>abzüglich interne Transfers</td><td class="num"></td>
          <td class="num"></td><td class="num neg">−{f(INTERN['gesamt'])}</td><td></td></tr>
        <tr class="summe stark"><td>konsolidiert</td><td class="num"></td><td class="num"></td>
          <td class="num">{f(LAND['aufwand'] + 1578.0 - INTERN['gesamt'])}</td><td></td></tr>
      </tfoot>
    </table>
    </div>
    <p class="hint" style="margin-top:8px">Gesundheit ist mit rund
      {f((266.7 + 308.2) / (LAND['aufwand'] + 1578.0 - INTERN['gesamt']) * 100, 0)} % die größte
      Aufgabe, gefolgt von Sozialem und Pflege. Der Energiebereich ist der einzige Block, der
      überwiegend aus Markterlösen und nicht aus dem Landesbudget finanziert wird.</p>
  </section>

  <section class="card">
    <h2>Schulden, Investitionen, Beschäftigte</h2>
    <div class="duo">
      <div>
        <h3>Finanzschulden (Mio. €)</h3>
        <div class="legende"><span class="lg rot"></span>Land <span class="lg blau"></span>Konzern</div>
        {schuld_zeilen}
      </div>
      <div>
        <h3>Land und Konzern im Vergleich (2024)</h3>
        {bar("Finanzschulden Land", LAND['finanzschulden'], 2490, "var(--rot)")}
        {bar("Finanzschulden Konzern", KONZERN['finanzschulden'], 2490, "var(--blau)")}
        {bar("Investitionen Land", LAND['investitionen'], 446, "var(--rot)")}
        {bar("Investitionen Konzern", KONZERN['investitionen'], 446, "var(--blau)")}
        {bar("Beschäftigte Land", LAND['beschaeftigte'], 15315, "var(--rot)", "", 0)}
        {bar("Beschäftigte Konzern", KONZERN['beschaeftigte'], 15315, "var(--blau)", "", 0)}
        <p class="hint" style="margin-top:10px">Der Konzern hat mehr als doppelt so viele
          Finanzschulden wie das Land selbst und investiert zwanzigmal so viel. Ein großer Teil
          dieser Schulden ist über die Landeshaftungen von {f(KONS['haftungen'])} Mio. € abgesichert.</p>
      </div>
    </div>
  </section>

  <section class="card">
    <h2>Der größte Block: Gesundheit Burgenland</h2>
    <p class="hint">Die Gesundheit Burgenland – Burgenländische Krankenanstalten-Gesellschaft m.b.H.
      (KRAGES) betreibt die vier Kliniken Kittsee, Oberpullendorf, Oberwart und Güssing. Sie ist
      mit Abstand die größte Einheit im Konzern. Werte in Mio. €, Quelle: Geschäftsberichte
      2018–2025 der Gesellschaft.</p>

    <div class="grid kpi-grid vier" style="margin-bottom:18px">
      {kpi("Umsatzerlöse 2025", f(337.9), " Mio €", "2016: 158,6 Mio € – mehr als verdoppelt")}
      {kpi("Beschäftigte", f(GESUND_2025['mitarbeiter'], 0), "",
           f"{f(GESUND_2025['betten'], 0)} Betten an vier Standorten")}
      {kpi("Bilanzsumme 2025", f(523.8), " Mio €", "Anlagevermögen 265,3 Mio €")}
      {kpi("Eigenkapital 2025", f(58.3), " Mio €", "2024: 77,1 Mio € – Rücklage aufgelöst")}
    </div>

    <div class="duo">
      <div>
        <h3>Umsatzerlöse (Mio. €)</h3>
        {gesund_bars}
      </div>
      <div>
        <h3>Leistung 2025</h3>
        {bar("Stationäre Aufenthalte", GESUND_2025['stationaer'], 183066, "var(--blau)", "", 0)}
        {bar("Ambulante Patient*innen", GESUND_2025['ambulant'], 183066, "var(--blau)", "", 0)}
        {bar("Operationen", GESUND_2025['operationen'], 183066, "var(--rot)", "", 0)}
        {bar("Geburten", GESUND_2025['geburten'], 183066, "var(--rot)", "", 0)}
        <p class="hint" style="margin-top:10px">Belagstage 164.281, durchschnittliche Verweildauer
          4,6 Tage. Die Zahl der ambulanten Patient*innen ist 2025 um 8,2 % gestiegen, die
          LKF-Punkte im ambulanten Bereich haben sich mehr als verdoppelt.</p>
      </div>
    </div>

    <div class="table-wrap" style="margin-top:22px">
    <table class="k-table matrix">
      <thead><tr><th>Jahr</th><th class="num">Umsatzerlöse</th><th class="num">Bilanzsumme</th>
        <th class="num">Anlagevermögen</th><th class="num">Eigenkapital</th>
        <th class="num">Abgang vor Deckung</th><th class="num">Zahlung Land</th></tr></thead>
      <tbody>{gesund_zeilen}</tbody>
    </table>
    </div>

    <div class="explain">
      <b>Ein Ergebnis von null ist keine Leistung.</b> Die Gesellschaft hat mit dem Eigentümer
      Land 1993 eine Finanzierungsgarantie („Abgangsdeckung") vereinbart: Das Land deckt den
      Abgang, das Jahresergebnis ist dadurch ausgeglichen. Die Zeile „Abgang vor Deckung" zeigt,
      was die Kliniken tatsächlich erwirtschaften – 2023 waren es 90,5 Mio. €, 2024 noch 42,2 Mio. €.
      2025 hat das Land auf Wunsch der Eigentümer die Abgangsdeckung um 18,8 Mio. € gekürzt; die
      Gesellschaft hat den Fehlbetrag durch Auflösung einer Gewinnrücklage ausgeglichen. Das
      Eigenkapital sank dadurch von 77,1 auf 58,3 Mio. € – der Landeshaushalt wurde um denselben
      Betrag entlastet.
    </div>

    <p class="hint">Die Spalte „Zahlung Land" zeigt die Zuschüsse des Landes an die Gesellschaft
      laut Rechnungsabschluss (Betriebs-, Investitions- und Eigenkapitalzuschüsse). Sie entspricht
      nicht eins zu eins der Abgangsdeckung, weil ein Teil der Krankenanstaltenfinanzierung über den
      Burgenländischen Gesundheitsfonds läuft. 2026 sind 400 Mio. € Betriebszuschuss veranschlagt.
      Werte 2016/2017 aus dem Bericht 2018, ab 2018 aus dem jeweils jüngsten Bericht.</p>
  </section>

  <section class="card">
    <h2>Der Burgenländische Gesundheitsfonds: die Zentrale dazwischen</h2>
    <p class="hint">Der BURGEF ist kein Unternehmen, sondern ein Fonds des Landes. Er sammelt die
      Beiträge von Bund, Sozialversicherung, Land und Gemeinden ein und bezahlt damit die
      Fondskrankenanstalten. Deshalb ist er in der Konsolidierung oben nicht enthalten – ohne ihn
      ist die Gesundheitsfinanzierung aber nicht zu verstehen. Werte in Mio. €, Quelle:
      Tätigkeitsberichte 2023 und 2024.</p>

    <div class="grid kpi-grid vier" style="margin-bottom:18px">
      {kpi("Bilanzsumme 2024", f(73.9), " Mio €", "2023: 78,3 Mio €")}
      {kpi("Mittel 2024", f(428.6), " Mio €", "davon Land 165,4 (38,6 %)")}
      {kpi("An Krankenanstalten", f(402.5), " Mio €", "93,9 % der Mittelverwendung")}
      {kpi("Verbindlichkeiten gg. Kliniken", f(53.8), " Mio €", "die Kliniken finanzieren vor")}
    </div>

    <h3>Bilanz des Fonds (Mio. €)</h3>
    <div class="table-wrap">
    <table class="k-table matrix">
      <thead><tr><th>Jahr</th><th class="num">Bilanzsumme</th><th class="num">Forderungen</th>
        <th class="num">Bankguthaben</th><th class="num">Rücklagen</th>
        <th class="num">Rückstellungen</th><th class="num">Verbindlichkeiten</th>
        <th class="num">davon gg. Kliniken</th></tr></thead>
      <tbody>{burgef_bilanz_zeilen}</tbody>
    </table>
    </div>
    <p class="hint" style="margin-top:8px">Der Fonds hat kein Eigenkapital, nur Rücklagen
      (13,4 Mio. €). Die Bilanzsumme von 73,9 Mio. € entspricht etwa zwei Monatsumsätzen – der
      Fonds ist eine Durchlaufstelle. Auffällig ist die Position „Verbindlichkeiten gegenüber
      Krankenanstalten": Sie steigt von 45,1 (2022) über 50,7 (2023) auf 53,8 Mio. € (2024).
      Das sind Zahlungen, die am Jahresende noch offen sind – die Kliniken finanzieren den Fonds
      also vor.</p>

    <div class="duo" style="margin-top:20px">
      <div>
        <h3>Mittelherkunft 2024 (Mio. €)</h3>
        {burgef_herkunft}
      </div>
      <div>
        <h3>Mittelverwendung 2024 (Mio. €)</h3>
        {burgef_verwendung}
      </div>
    </div>
    <p class="hint" style="margin-top:10px">Die Mittelverwendung summiert sich auf 427,3 Mio. €
      und liegt damit um 1,3 Mio. € unter den Mitteln – der Gesundheitsförderungsfonds deckt einen
      Teil seiner Ausgaben aus eigenen Rücklagen.</p>

    <div class="explain" style="margin-top:20px">
      <b>Der Fonds hat mehr Geld vom Land als der Landeshaushalt zeigt.</b> Der Rechnungsabschluss
      2024 weist Zahlungen des Landes an den BURGEF von <b>118,2 Mio. €</b> aus. Der Fonds selbst
      verbucht für 2024 „Beiträge des Landes" von <b>165,4 Mio. €</b> – eine Differenz von
      47,2 Mio. €. Für 2023 gilt dasselbe Muster: 121,1 Mio. € im Rechnungsabschluss (Landeswert
      laut Finanzposition) gegenüber 130,2 Mio. € laut Fonds. Der Landes-Rechnungshof hat die
      Lücke 2023 mit 40,4 Mio. € beziffert (Rechnungsabschluss 121,14 / Buchhaltung 161,50). Die
      Zahlen des Fonds stützen damit den Befund: Die tatsächliche Landesleistung für die
      Krankenanstalten ist deutlich höher als jene Position, die im Budget dafür vorgesehen ist.
    </div>

    <p class="hint">Die Bilanz und die Gewinn- und Verlustrechnung werden in den Tätigkeitsberichten
      nur als Grafik abgebildet; die Werte wurden daraus übernommen. Die Abgrenzung zwischen
      „Beiträgen des Landes" (Fonds) und den Zahlungen im Rechnungsabschluss ist nicht identisch –
      Perioden, Kassa- und Rechnungslegung können abweichen. Ein Tätigkeitsbericht für 2025 liegt
      noch nicht vor.</p>
  </section>

  <section class="card">
    <h2>Grenzen dieser Konsolidierung</h2>
    <ul class="limits">
      <li><b>Bruttogröße:</b> Die Energie Burgenland AG ist zu 100 % ihrer Vermögens- und
        Schuldpositionen im Konzernabschluss enthalten, obwohl dem Land nur 51 % gehören.
        Bilanzsumme und Schulden des Konzerns sind dadurch überzeichnet.</li>
      <li><b>Markterlöse:</b> {f(906.9 / 1578.0 * 100, 0)} % des Konzernumsatzes stammen aus dem
        Energiegeschäft – wirtschaftliche Tätigkeit, keine Daseinsvorsorge. Ein Teil der
        konsolidierten Einnahmen ist daher kein öffentliches Geld.</li>
      <li><b>Perimeter:</b> Nicht konsolidiert sind der Burgenländische Gesundheitsfonds
        ({f(118.2)} Mio. € Zuschuss 2024; Bilanz und Mittelströme sind oben gesondert dargestellt),
        die direkten Landesbeteiligungen außerhalb des Konzerns (BUMOG, VOR, Wohnen im Burgenland,
        WindPV – zusammen {f(265.8)} Mio. €) und die Gemeinden.</li>
      <li><b>Keine Vollkonsolidierung:</b> Forderungen und Verbindlichkeiten zwischen Land und
        Konzern (2024: {f(202.5)} Mio. € Forderungen des Konzerns gegen das Land) sind nicht
        saldiert, Bewertungsmethoden nicht vereinheitlicht.</li>
      <li><b>Jahresabgrenzung:</b> Die Konzernzahlen 2024 stammen aus dem geprüften
        Konzernabschluss (Testat 16.06.2025), die Landeswerte aus dem Rechnungsabschluss 2024.
        Die 2025er-Werte der Beteiligungen sind vorläufig.</li>
      <li><b>Kein Konzernabschluss des Landes:</b> Das Land erstellt keinen eigenen
        Gesamtabschluss. Diese Seite ist eine Annäherung aus zwei getrennten Rechenwerken, kein
        geprüfter Konzernabschluss im Sinne des UGB oder der IPSAS.</li>
    </ul>
  </section>

</main>
"""


KONZERN_CSS = """
  .intro-card p{max-width:96ch}
  .kpi-grid{grid-template-columns:repeat(3,1fr)}
  .kpi-grid.vier{grid-template-columns:repeat(4,1fr)}
  @media (max-width:1000px){ .kpi-grid{grid-template-columns:repeat(2,1fr)} }
  @media (max-width:640px){ .kpi-grid{grid-template-columns:1fr} }
  .k-table{width:100%;border-collapse:collapse;font-size:13.5px;margin:6px 0 4px}
  .k-table th{background:#fafbfc;text-align:left;padding:9px 10px;border-bottom:2px solid var(--linie);
    font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--ink-soft);font-weight:600}
  .k-table td{padding:8px 10px;border-bottom:1px solid #f1f3f6}
  .k-table .num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
  .k-table tr.summe td{border-top:2px solid var(--linie);border-bottom:0;padding-top:11px}
  .k-table tr.stark td{font-size:14.5px}
  .k-table tfoot td{background:#fcfbfa}
  .pos{color:var(--gruen)} .neg{color:var(--rot)}
  .explain{background:#fbf7f5;border-left:3px solid var(--rot);border-radius:0 8px 8px 0;
    padding:13px 16px;font-size:13.5px;margin:14px 0 18px;color:var(--ink)}
  .bridge{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:14px;margin-top:6px}
  .br-item{background:#f6f7f9;border:1px solid var(--linie);border-radius:9px;
    padding:8px 13px;font-weight:600;display:flex;flex-direction:column;line-height:1.2}
  .br-item small{font-weight:400;font-size:11px;color:var(--ink-soft);margin-top:2px}
  .br-item.neg{color:var(--rot)} .br-item.pos{color:var(--gruen)}
  .br-item.strong{background:#fff5f4;border-color:#e6c9c5;color:var(--rot)}
  .br-op{font-weight:700;color:var(--ink-soft)}
  .bar-row{display:grid;grid-template-columns:250px 1fr 74px;gap:12px;align-items:center;
    margin:5px 0;font-size:13px}
  .bar-row.sub{margin-top:-2px;margin-bottom:9px}
  .bar-label{color:var(--ink-soft);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .bar-track{background:#eef0f3;border-radius:6px;height:20px;overflow:hidden;display:block}
  .bar-fill{display:block;height:100%;border-radius:6px}
  .bar-val{text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
  .mbar{width:22%;padding-right:0!important}
  .mbar span{display:block;height:9px;border-radius:5px;background:var(--rot);opacity:.75}
  .matrix .mbar span{background:var(--rot)}
  .duo{display:grid;grid-template-columns:1fr 1fr;gap:34px;margin-top:6px}
  .duo h3{margin:0 0 8px;font-size:15px}
  .legende{font-size:12px;color:var(--ink-soft);margin-bottom:8px}
  .lg{display:inline-block;width:10px;height:10px;border-radius:3px;margin:0 5px 0 10px}
  .lg.rot{background:var(--rot)} .lg.blau{background:var(--blau)}
  .limits li{margin:7px 0;max-width:96ch}
  @media (max-width:900px){ .duo{grid-template-columns:1fr} .bar-row{grid-template-columns:150px 1fr 62px} }
"""
