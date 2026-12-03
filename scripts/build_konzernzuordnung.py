"""
Ordnet die Empfaenger von Landeszuschuessen dem Landesholding-Konzern, direkten
Landesbeteiligungen, Fonds oder Sammelpositionen zu und berechnet den Anteil.

Grundlage: Beteiligungsspiegel im RA 2025 (Anlage 6j/6k und LHB-Beteiligungsspiegel,
S. 325-358) sowie Geschaeftsbericht 2025 der Landesholding Burgenland.

Erzeugt: data/processed/beteiligungen_konzern.csv
"""
import os

import pandas as pd

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")

GRUPPE = {
    # LHB-Konzern (Landesholding Burgenland GmbH und ihre Tochterunternehmen)
    "Landesholding Burgenland GmbH": "LHB-Konzern",
    "Gesellschafterzuschuss Eigenkapital (Sammelposition)": "LHB-Konzern",
    "Gesundheit Burgenland GmbH (KRAGES)": "LHB-Konzern",
    "LIB – Landesimmobilien Burgenland GmbH": "LHB-Konzern",
    "Pflegeservice Burgenland GmbH": "LHB-Konzern",
    "Hochschule Burgenland GmbH (FH)": "LHB-Konzern",
    "KBB – Kultur-Betriebe Burgenland GmbH": "LHB-Konzern",
    "Burgenland Tourismus GmbH": "LHB-Konzern",
    "Soziale Dienste Burgenland GmbH": "LHB-Konzern",
    "Verkehrsinfrastruktur Burgenland GmbH / Neusiedler Seebahn": "LHB-Konzern",
    "Joseph Haydn Privathochschule GmbH": "LHB-Konzern",
    "Gästehäuser Burgenland GmbH": "LHB-Konzern",
    "Seemanagement Burgenland GmbH": "LHB-Konzern",
    "Forschung Burgenland GmbH": "LHB-Konzern",
    "Businesspark Heiligenkreuz GmbH": "LHB-Konzern",
    "Businesspark Müllendorf GmbH": "LHB-Konzern",
    "Wirtschaftsagentur Burgenland GmbH": "LHB-Konzern",
    "Digital Burgenland GmbH": "LHB-Konzern",
    # direkte Beteiligungen des Landes ausserhalb des LHB-Konzerns
    "BUMOG (Mobilitätsorganisationsges. mbH)": "Land direkt",
    "WindPV Holding GmbH": "Land direkt",
    "Verkehrsverbund Ost-Region GmbH (VOR)": "Land direkt",
    "Österreich Wein Marketing GmbH": "Land direkt",
    "Joanneum Research GmbH": "Land direkt",
    "Raaberbahn AG": "Land direkt",
    "Kapitalbeteiligungen (diverse Gesellschaften)": "Land direkt",
    # Fonds / Einrichtungen
    "Burgenländischer Gesundheitsfonds (BURGEF)": "Fonds",
    # nicht eindeutig zuordenbar
    "Transfers an Beteiligungen des Landes (Sammelposition)": "Sammelposition",
    "Transfers an Unternehmen (Sammelposition)": "Sammelposition",
    "Gesellschafterzuschuss Investitionen (Sammelposition)": "Sammelposition",
    "Wohnen im Burgenland GmbH": "unklar",
    "RSV": "unklar",
    "FUBAK": "unklar",
    "HosPal": "unklar",
}


def main():
    t = pd.read_csv(os.path.join(PROC, "beteiligungen_positionen.csv"))
    t["zugehoerigkeit"] = t.gesellschaft.map(GRUPPE).fillna("unklar")

    agg = (t.groupby(["jahr", "typ", "zugehoerigkeit"], as_index=False)["betrag"].sum())
    agg.to_csv(os.path.join(PROC, "beteiligungen_konzern.csv"), index=False, encoding="utf-8")

    pd.set_option("display.width", 200)
    ra = t[t.typ == "RA"]
    pivot = (ra.pivot_table(index="jahr", columns="zugehoerigkeit", values="betrag",
                            aggfunc="sum") / 1e6).round(1)
    pivot["Gesamt"] = pivot.sum(axis=1)
    pivot["Anteil LHB"] = (pivot.get("LHB-Konzern", 0) / pivot["Gesamt"] * 100).round(1)
    print(pivot.to_string())

    ges = ra.groupby("zugehoerigkeit").betrag.sum() / 1e6
    print("\nGesamt 2016–2025 nach Zuordnung (Mio EUR):")
    print(ges.round(1).sort_values(ascending=False).to_string())
    print("\nAnteil LHB-Konzern 2016–2025:",
          f"{ges.get('LHB-Konzern', 0) / ges.sum() * 100:.1f} %")
    unbekannt = t[~t.gesellschaft.isin(GRUPPE)]
    if len(unbekannt):
        print("\nNicht zugeordnete Empfänger:",
              sorted(unbekannt.gesellschaft.unique()))


if __name__ == "__main__":
    main()
