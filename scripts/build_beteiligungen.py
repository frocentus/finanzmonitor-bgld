"""
Klassifiziert Zuschuesse, Transfers und Kapitalzufuehrungen des Landes an
externe Gesellschaften, Fonds und Beteiligungen (2016-2026).

Grundlage sind die Positionsebenen (Finanzposition + Positionstext) der
Detailbudgets/Vergleichsrechnungen (2020-2026) und der kameralen Extrakte (2016-2019).

Erzeugt:
  data/processed/beteiligungen_zeitreihe.csv   jahr, typ, gesellschaft, art, kategorie, betrag
  data/processed/beteiligungen_positionen.csv  Einzelpositionen (Nachvollziehbarkeit)
  data/processed/beteiligungen_bilanz.csv      Beteiligungen laut Vermoegensrechnung
"""
import os
import re

import pandas as pd

ROOT = os.getcwd()
PROC = os.path.join(ROOT, "data", "processed")

# ---------------------------------------------------------------------------
# Zuordnung: (Muster im Positionstext, Name, Art, Standardkategorie)
#   Art: GES = Gesellschaft, FONDS = Fonds/Einrichtung des Landes
# ---------------------------------------------------------------------------
MAPPING = [
    (r"BURGEF|GESUNDHEITSFONDS", "Burgenländischer Gesundheitsfonds (BURGEF)", "FONDS", "BETRIEB"),
    (r"KRAGES|BURGENLÄNDISCHE KRANKENANSTALTEN|GESUNDHEIT BURGENLAND|KLINIK (OBERWART|GOLS|EISENSTADT)",
     "Gesundheit Burgenland GmbH (KRAGES)", "GES", "BETRIEB"),
    (r"^KRANKENANSTALTEN\b", "Gesundheit Burgenland GmbH (KRAGES)", "GES", "BETRIEB"),
    (r"\bBUMOG\b|MOBILITÄTSORGANISATIONSGESELLSCHAFT", "BUMOG (Mobilitätsorganisationsges. mbH)", "GES", "BETRIEB"),
    (r"VERKEHRSVERB", "Verkehrsverbund Ost-Region GmbH (VOR)", "GES", "BETRIEB"),
    (r"WOHNEN IM BURGENLAND", "Wohnen im Burgenland GmbH", "GES", "BETRIEB"),
    (r"PFLEGESERVICE", "Pflegeservice Burgenland GmbH", "GES", "BETRIEB"),
    (r"FACHHOCHSCHULE BURGENLAND|HOCHSCHULE FÜR ANGEW|HOCHSCHULE F\.ANGEW|HOCHSCHULE BURGENLAND",
     "Hochschule Burgenland GmbH (FH)", "GES", "BETRIEB"),
    (r"JOSEPH HAYDN", "Joseph Haydn Privathochschule GmbH", "GES", "BETRIEB"),
    (r"LANDESHOLDING", "Landesholding Burgenland GmbH", "GES", "EK"),
    (r"\bKBB\b|KULTUR-BETRIEBE", "KBB – Kultur-Betriebe Burgenland GmbH", "GES", "BETRIEB"),
    (r"TOURISMUS ?BURGENLAND|BGLD\. ?TOURISMUS", "Burgenland Tourismus GmbH", "GES", "BETRIEB"),
    (r"VERKEHRSINFR|NEUSIEDL(ER)?\.? ?SEEB|NEUSIEDLER SEE|SEEB( AHN)?",
     "Verkehrsinfrastruktur Burgenland GmbH / Neusiedler Seebahn", "GES", "BETRIEB"),
    (r"BUSINESSPARK HEILIGENKREUZ|BUSINESS-PARK HEILIGENKREUZ", "Businesspark Heiligenkreuz GmbH", "GES", "BETRIEB"),
    (r"BUSINESSPARK MÜLLENDORF|BUSINESS PARK MÜLLENDORF", "Businesspark Müllendorf GmbH", "GES", "BETRIEB"),
    (r"DIGITAL BURGENLAND|DIGITAL BGLD|RECHENZENTRUM", "Digital Burgenland GmbH", "GES", "BETRIEB"),
    (r"SOZIALE DIENSTE", "Soziale Dienste Burgenland GmbH", "GES", "BETRIEB"),
    (r"RAABERBAHN", "Raaberbahn AG", "GES", "BETRIEB"),
    (r"WIRTSCHAFTSAGENTUR", "Wirtschaftsagentur Burgenland GmbH", "GES", "BETRIEB"),
    (r"FORSCHUNG BURGENLAND", "Forschung Burgenland GmbH", "GES", "BETRIEB"),
    (r"JOANNEUM RESEARCH", "Joanneum Research GmbH", "GES", "BETRIEB"),
    (r"ÖSTERREICH WEIN", "Österreich Wein Marketing GmbH", "GES", "BETRIEB"),
    (r"GÄSTEHÄUSER", "Gästehäuser Burgenland GmbH", "GES", "BETRIEB"),
    (r"SEEMANAGEMENT", "Seemanagement Burgenland GmbH", "GES", "BETRIEB"),
    (r"\bLIB\b|LANDESIMMOBILIEN", "LIB – Landesimmobilien Burgenland GmbH", "GES", "BETRIEB"),
    (r"\bRSV\b", "RSV", "GES", "EK"),
    (r"\bFUBAK\b", "FUBAK", "GES", "EK"),
    (r"\bHOSPAL\b", "HosPal", "GES", "BETRIEB"),
    (r"WINDPV", "WindPV Holding GmbH", "GES", "BETEILIGUNG"),
    (r"STAMMKAPITAL|BETEILIGUNG AN .*GMBH|ERWERB V\.BETEILIGUNG",
     "Kapitalbeteiligungen (diverse Gesellschaften)", "GES", "BETEILIGUNG"),
]

SAMMEL = [
    (r"^TRANSPORTS? AN BETEILIGUNGEN DES LANDES$", "Transfers an Beteiligungen des Landes (Sammelposition)", "GES"),
    (r"^TRANSFERS? AN BETEILIGUNGEN DES LANDES$", "Transfers an Beteiligungen des Landes (Sammelposition)", "GES"),
    (r"^TRANSFERS? A\.? ?BETEILIGUNG", "Transfers an Beteiligungen des Landes (Sammelposition)", "GES"),
    (r"^KAPITALTRANSFERS? AN BETEILIGUNGEN", "Transfers an Beteiligungen des Landes (Sammelposition)", "GES"),
    (r"^KAPITALTRANSF\.? ?A\.? ?BETEILIGUNG", "Transfers an Beteiligungen des Landes (Sammelposition)", "GES"),
    (r"^GESELLSCHAFTERZUSCHUSS FÜR EIGENKAPITAL$", "Gesellschafterzuschuss Eigenkapital (Sammelposition)", "GES"),
    (r"^GESELLSCHAFTERZUSCHUSS FÜR INVESTITIONEN$", "Gesellschafterzuschuss Investitionen (Sammelposition)", "GES"),
    (r"^TRANSFERS? AN UNTERNEHMEN", "Transfers an Unternehmen (Sammelposition)", "GES"),
]

# Keine Gesellschafts-/Fondszuschuesse
AUSSCHLUSS = [
    r"GEMEINDE", r"LANDTAGSKLUB", r"POL\.? ?PARTEIEN", r"HAUSHALT", r"LANDWIRTSCHAFTSKAMMER",
    r"BUNDESGESUNDHEITSAGENTUR", r"PENSIONSKASSE", r"JUSTIZANSTALT", r"PRIV\. ?GEMEINN",
    r"TRÄGER ÖFFENTLICHEN RECHTS", r"VERRECHNUNG PERSONALAUFWAND", r"\bSUG\b", r"EEZG",
    r"SOZIALUNTERSTÜTZUNG", r"BILDUNGSNETZWERK", r"PERSONALKOSTENFÖRDERUNG",
]

KAT_LABEL = {
    "BETRIEB": "Betriebs- und Investitionszuschüsse",
    "EK": "Eigenkapital-/Gesellschafterzuschüsse",
    "INVEST": "Investitionszuschüsse",
    "BETEILIGUNG": "Erwerb von Beteiligungen",
    "SAMMEL": "Sammelpositionen (ohne Namensnennung)",
}


def feinkategorie(text, post):
    p = str(post)
    t = text.upper()
    if p.startswith("08") or "EIGENKAPITAL" in t or "STAMMKAPITAL" in t:
        return "EK"
    if "INVESTITION" in t or "BAULICHE" in t or p in ("7451", "7452", "7453", "7454"):
        return "INVEST"
    if "BETRIEBSZUSCHUSS" in t or "ABGANGS" in t or "LAUFENDE" in t or "LFD" in t or "BETR.ZUSCH" in t:
        return "BETRIEB"
    return None


def classify(text, post):
    t = (text or "").upper().strip()
    if not t:
        return None
    for a in AUSSCHLUSS:
        if re.search(a, t):
            return None
    for pat, name, art, kat in MAPPING:
        if re.search(pat, t, flags=re.I):
            return {"name": name, "art": art, "kat": feinkategorie(text, post) or kat}
    for pat, name, art in SAMMEL:
        if re.search(pat, t):
            return {"name": name, "art": art, "kat": feinkategorie(text, post) or "BETRIEB"}
    return None


def load_positions():
    frames = []
    lva = pd.read_csv(os.path.join(PROC, "facts_lva_doppik.csv"))
    lva = lva[(lva.haushalt == "F") & (lva.art == "AUS")].copy()
    lva["typ"] = "LVA"
    frames.append(lva)
    ra = pd.read_csv(os.path.join(PROC, "facts_ra_doppik.csv"))
    ra = ra[(ra.haushalt == "F") & (ra.art == "AUS")].copy()
    ra["typ"] = ra["stand"].map({"RA": "RA", "VA": "NVA"})
    frames.append(ra)
    d = pd.concat(frames, ignore_index=True)
    d["post"] = d.post.fillna("").astype(str)
    # nur echte Transferposten (Mieten, Gebuehren und Leistungsentgelte ausschliessen)
    d = d[d.post.str.match(r"^(73|74|76|77|08|80)")]
    d = d.rename(columns={"pos_text": "text"})
    return d[["jahr", "typ", "post", "text", "betrag", "gruppe"]]


def load_kameral():
    k = pd.read_csv(os.path.join(PROC, "facts_kameral.csv"))
    k = k[k.richtung == "AUS"].copy()
    k = k[k["post"].astype(str).str.match(r"^(73|74|76|77|08|80)")]
    k = k.rename(columns={"bezeichnung": "text", "stand": "typ"})
    return k[["jahr", "typ", "post", "text", "betrag", "gruppe"]]


def main():
    alle = pd.concat([load_positions(), load_kameral()], ignore_index=True)
    alle["text"] = alle.text.fillna("").astype(str)

    treffer = []
    for row in alle.itertuples():
        treffer_kl = classify(row.text, row.post)
        if not treffer_kl:
            continue
        treffer.append({"jahr": int(row.jahr), "typ": row.typ, "art_einheit": treffer_kl["art"],
                        "gesellschaft": treffer_kl["name"], "kategorie": treffer_kl["kat"],
                        "post": str(row.post), "text": row.text, "betrag": float(row.betrag),
                        "gruppe": str(row.gruppe)})
    t = pd.DataFrame(treffer)
    t.to_csv(os.path.join(PROC, "beteiligungen_positionen.csv"), index=False, encoding="utf-8")

    agg = (t.groupby(["jahr", "typ", "art_einheit", "gesellschaft", "kategorie"], as_index=False)
           .agg(betrag=("betrag", "sum"), positionen=("betrag", "size")))
    agg.to_csv(os.path.join(PROC, "beteiligungen_zeitreihe.csv"), index=False, encoding="utf-8")

    pd.set_option("display.width", 215)
    ra = t[t.typ == "RA"]
    print("Gesellschaften/Fonds (RA) je Jahr und Kategorie (Mio EUR):")
    print((ra.pivot_table(index="jahr", columns="kategorie", values="betrag", aggfunc="sum") / 1e6).round(1))
    print("\nNach Einheitenart (RA, Mio EUR):")
    print((ra.pivot_table(index="jahr", columns="art_einheit", values="betrag", aggfunc="sum") / 1e6).round(1))
    print("\nTop-Empfänger (RA 2016–2025, Mio EUR):")
    print((ra.groupby(["gesellschaft", "art_einheit"]).betrag.sum().sort_values(ascending=False)
           / 1e6).head(20).round(1).to_string())

    # Beteiligungen laut Vermoegensrechnung
    v = pd.read_csv(os.path.join(PROC, "vermoegensrechnung.csv"))
    picks = {"Beteiligungen gesamt": "A.IV",
             "Beteiligungen an verbundenen Unternehmen": "A.IV.1",
             "Beteiligungen an assoziierten Unternehmen": "A.IV.2",
             "Sonstige Beteiligungen": "A.IV.3",
             "Verwaltete Einrichtungen (kontrolliert)": "A.IV.4"}
    rows = []
    for jahr, sub in v.groupby("jahr"):
        for name, pos in picks.items():
            hit = sub[sub.position.astype(str) == pos]
            if len(hit):
                rows.append({"jahr": int(jahr), "kennzahl": name,
                             "betrag": float(hit.iloc[0]["ende"])})
    pd.DataFrame(rows).to_csv(os.path.join(PROC, "beteiligungen_bilanz.csv"),
                              index=False, encoding="utf-8")


if __name__ == "__main__":
    main()
