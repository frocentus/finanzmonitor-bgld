"""
Liest die Anlagen 6j (unmittelbare und mittelbare Beteiligungen) aus den
Rechnungsabschlüssen 2020-2025 und erzeugt eine Zeitreihe je Gesellschaft.

Die Anlage ist eine Folge von Blöcken mit beschrifteten Zeilen („1 Name der Einheit …").
Die Zeilennummerierung unterscheidet sich zwischen unmittelbaren und mittelbaren
Beteiligungen, deshalb wird nicht über die Nummer, sondern über die Beschriftung
zugeordnet. Namen und Werte können über mehrere Zeilen laufen.

Erzeugt: data/processed/beteiligungen_historie.csv
"""
import glob
import os
import re

import pandas as pd
import pdfplumber

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(ROOT, "data", "processed")
JAHRE = (2020, 2021, 2022, 2023, 2024, 2025)

# Beschriftung (am Zeilenanfang, nach der Nummer) -> Feldname
LABELS = [
    ("Name der Einheit", "name"),
    ("Firmenbuchnummer", "firmenbuch"),
    ("Beteiligungsart", "art"),
    ("Stamm-/Grundkapital", "stammkapital"),
    ("Obergesellschaft", "obergesellschaft"),
    ("Anteil der Obergesellschaft in %", "anteil_ober"),
    ("Anteil der Gebietskörperschaft in %", "anteil_roh"),
    ("Buchwert der Beteiligung", "buchwert"),
    ("Geschäftsjahr", "geschaeftsjahr"),
    ("Eigenkapital", "eigenkapital_roh"),
    ("Bilanzsumme", "bilanzsumme"),
    ("Finanzverbindlichkeiten", "finanzverbindlichkeiten"),
    ("Jahresüberschuss/Jahresfehlbetrag", "jahresergebnis"),
    ("Gewinnausschüttung an die Gebietskörperschaft", "ausschuettung"),
    ("Klassifikation gem. ESVG", "esvg"),
    ("Konzernabschluss", "konzern"),
]


def zahl(text):
    """Deutsche Zahl ('1.234,56', '-1.234,56', '100%') in float; sonst None."""
    if not text:
        return None
    t = text.strip().replace(" ", "").replace("\u00a0", "")
    t = re.sub(r"^S\.?", "", t)
    t = t.rstrip("%")
    neg = t.startswith("\u2212") or t.startswith("-") or (t.startswith("(") and t.endswith(")"))
    t = t.strip("()").lstrip("\u2212-")
    if not re.fullmatch(r"[\d.,]+", t):
        return None
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif t.count(".") > 1:
        t = t.replace(".", "")
    try:
        return -float(t) if neg else float(t)
    except ValueError:
        return None


def anlage_text(pdf_pfad):
    with pdfplumber.open(pdf_pfad) as pdf:
        seiten = [pg.extract_text() or "" for pg in pdf.pages]
    return "\n".join(t for t in seiten if "Name der Einheit" in t)


def trimm_zeile(z):
    """Entfernt die Zeilennummer am Anfang und liefert (Beschriftung, Wert) oder None."""
    z = z.strip()
    m = re.match(r"^\d{1,2}\s+(.*)$", z)
    if m:
        z = m.group(1).strip()
    for label, feld in LABELS:
        if z.startswith(label):
            return feld, label, z[len(label):].strip()
    return None


def parse_jahr(text, jahr):
    roh = []
    aktuell = None
    feld = None
    sektion = None
    vorherige = ""

    for zeile in text.splitlines():
        if not zeile.strip():
            continue
        if "Angaben zur" in zeile and "Beteiligung" in zeile:
            sektion = "mittelbar" if "unmittelbar" not in zeile else "unmittelbar"
            vorherige = ""
            continue

        treffer = trimm_zeile(zeile)
        if treffer and treffer[0] == "name":
            aktuell = {k: "" for _, k in LABELS}
            aktuell["sektion"] = sektion
            roh.append(aktuell)
            feld = "name"
            wert = treffer[2]
            # Bei langen Namen steht der erste Teil in der Zeile davor
            if not wert and vorherige and not trimm_zeile(vorherige) \
                    and "Position Attribut" not in vorherige:
                wert = vorherige
            aktuell["name"] = wert
            vorherige = zeile
            continue
        if treffer and aktuell is not None:
            feld = treffer[0]
            aktuell[feld] = treffer[2]
            vorherige = zeile
            continue
        if aktuell is not None and feld:
            if re.fullmatch(r"\d{1,3}", zeile.strip()):
                continue  # Seitenzahl
            aktuell[feld] = (aktuell[feld] + " " + zeile.strip()).strip()
        vorherige = zeile

    ergebnis = []
    for r in roh:
        name = re.sub(r"\s+", " ", r.get("name", "")).strip(" .;")
        if not name:
            continue
        ek_roh = re.sub(r"^.{0,40}?31\.\d{2}\.\d{4}\s*", "", r.get("eigenkapital_roh", ""))
        m = re.match(r"([\d.,]+)\s*%", r.get("anteil_roh", "") or "")
        ergebnis.append({
            "jahr": jahr,
            "sektion": r.get("sektion") or "unmittelbar",
            "name": name,
            "art": (r.get("art") or "").strip() or None,
            "obergesellschaft": re.sub(r"\s+", " ", r.get("obergesellschaft", "")).strip() or None,
            "anteil_ober": zahl(r.get("anteil_ober")),
            "anteil": zahl(m.group(1)) if m else None,
            "anteil_roh": (r.get("anteil_roh") or "").strip() or None,
            "stammkapital": zahl(r.get("stammkapital")),
            "buchwert": zahl(re.sub(r"^\d{4}\s*", "", r.get("buchwert", ""))),
            "bilanzsumme": zahl(r.get("bilanzsumme")),
            "finanzverbindlichkeiten": zahl(r.get("finanzverbindlichkeiten")),
            "jahresergebnis": zahl(r.get("jahresergebnis")),
            "eigenkapital": zahl(ek_roh),
            "esvg": (r.get("esvg") or "").strip() or None,
            "konzern": (r.get("konzern") or "").strip() or None,
        })
    return ergebnis


def normalisiere(name):
    """Bereinigt Silbentrennung, Klammerzusätze und Leerzeichen in Einheitennamen."""
    n = re.sub(r"\s+", " ", name).strip(" .;,")
    # Silbentrennung am Zeilenende auflösen, aber "Dach- und" erhalten
    n = re.sub(r"-\s+(?!(und|oder|sowie|bzw)\b)", "", n)
    n = re.sub(r"\s*\([^)]*\)\s*$", "", n)   # Klammerzusätze wie "(BVOG)"
    n = n.replace("..", ".").strip(" .;,")
    return n


def kanonisch(name):
    """Schlüssel für den Jahresvergleich.

    Die Anlage 6j schreibt Einheiten über die Jahre unterschiedlich lang aus
    (z. B. mit oder ohne „registrierte Genossenschaft mit beschränkter Haftung").
    Der Schlüssel nutzt deshalb nur den Beginn des bereinigten Namens.
    """
    n = normalisiere(name).lower()
    # Die Landesholding heißt ab 2022 „Konzern Landesholding Burgenland GmbH"
    if n.startswith("landesholding burgenland") or n.startswith("konzern landesholding"):
        return "landesholding-konzern"
    schluessel = re.sub(r"[^a-z0-9]", "", n)
    return schluessel[:24]


def main():
    alle = []
    for jahr in JAHRE:
        treffer = glob.glob(os.path.join(ROOT, "data", "raw", "RA", str(jahr), "*.pdf"))
        if not treffer:
            print(f"  {jahr}: keine Datei")
            continue
        zeilen = parse_jahr(anlage_text(treffer[0]), jahr)
        alle.extend(zeilen)
        fehlend = sum(1 for z in zeilen if z["bilanzsumme"] is None)
        print(f"  {jahr}: {len(zeilen):>2} Einheiten, {fehlend} ohne Bilanzsumme")

    df = pd.DataFrame(alle)
    df["name"] = df.name.map(normalisiere)
    # Fußnoten und Fragmente aussortieren
    df = df[~df.name.str.startswith("(")]
    df = df[df.name.str.len() >= 8]
    df["schluessel"] = df.name.map(kanonisch)
    # je Schlüssel und Jahr nur einen Datensatz behalten (längster Name)
    df = (df.sort_values("name", key=lambda s: s.str.len(), ascending=False)
            .drop_duplicates(subset=["schluessel", "jahr"], keep="first"))
    # einheitliche Schreibweise: der häufigste Name je Schlüssel
    haeufig = (df.groupby(["schluessel", "name"]).size().reset_index(name="n")
                 .sort_values("n", ascending=False).drop_duplicates("schluessel"))
    df = df.merge(haeufig[["schluessel", "name"]].rename(columns={"name": "name_kanon"}),
                  on="schluessel", how="left")
    df["name"] = df["name_kanon"]
    df = df.drop(columns=["name_kanon"])

    df.to_csv(os.path.join(PROC, "beteiligungen_historie.csv"), index=False, encoding="utf-8")
    print(f"\n{len(df)} Zeilen, {df.schluessel.nunique()} Einheiten -> beteiligungen_historie.csv")
    print(df.groupby(["jahr", "sektion"]).size().to_string())
    print("\nEinheiten mit den meisten Jahren:")
    print(df.groupby("name").jahr.nunique().sort_values(ascending=False).head(6).to_string())


if __name__ == "__main__":
    main()
