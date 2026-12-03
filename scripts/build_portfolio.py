"""
Beteiligungsportfolio des Landes Burgenland zum 31.12.2025.

Quelle: Rechnungsabschluss 2025, Anlage 6j "Nachweis über unmittelbare Beteiligungen
der Gebietskörperschaft" (S. 325-330). Die Werte wurden aus dem PDF uebernommen;
Buchwert/Eigenkapital/Finanzverbindlichkeiten in EUR.

Erzeugt: data/processed/beteiligungen_portfolio.csv
"""
import csv
import os

PROC = os.path.join(os.getcwd(), "data", "processed")
OUT = os.path.join(PROC, "beteiligungen_portfolio.csv")

# name, art, anteil, buchwert, eigenkapital, bilanzsumme, finanzverbindlichkeiten, jahresergebnis
ROWS = [
    ("Landesholding Burgenland GmbH (Konzern)", "verbunden", "100 %",
     22305165.35, 22305165.35, 3966389499.57, 1934241787.18, 39677264.84),
    ("WindPV Holding GmbH", "verbunden", "51 %",
     65342380.41, 128122314.53, 129272409.88, 0.0, 1048924.55),
    ("Burgenländische Krankenanstalten-Gesellschaft m.b.H. (Gesundheit Burgenland)",
     "verbunden", "10 % (+90 % LHB)",
     5826950.00, 58269500.00, 523807434.66, 256687085.14, -18807398.41),
    ("LIB – Landesimmobilien Burgenland GmbH", "verbunden", "0,01 % (+99,99 % LHB)",
     3356.48, 27214702.15, 491986091.88, 385922101.84, 362841.33),
    ("Burgenländische Mobilitätsorganisationsgesellschaft mbH (BUMOG)", "verbunden", "100 %",
     0.0, -22337865.50, 24343223.61, 38560503.41, -11824203.60),
    ("Digital Burgenland GmbH", "verbunden", "33 %",
     270641.38, 811924.14, 6423556.86, 0.0, 13103.92),
    ("Vermögens- und Beteiligungsverwaltung Burgenland GmbH", "verbunden", "100 %",
     108454.46, 108454.46, 120642.46, 0.0, -50494.25),
    ("Verkehrsverbund Ost-Region (VOR) GmbH", "sonstige", "12 %",
     3378336.29, 28152802.39, 151884697.00, 0.0, -13944141.99),
    ("AVITA Resort GmbH", "assoziiert", "24 %",
     28904.77, 120436.49, 446584.92, 0.0, 11698.23),
    ("Österreich Wein Marketing GmbH", "sonstige", "15 %",
     819722.34, 5464815.61, 7120109.12, 0.0, -3805342.47),
    ("ASFINAG Service GmbH", "sonstige", "1,67 %",
     487194.01, 29231640.44, 124340879.91, 0.0, 34693347.66),
    ("Nationale Anti Doping Agentur Austria GmbH", "sonstige", "5 %",
     58900.49, 1178009.75, 1759139.28, 0.0, 202964.62),
    ("Gesundheitsplanungs GmbH", "sonstige", "3,7 %",
     568.33, 15344.99, 15344.99, 0.0, 35.21),
    ("Erste burgenländische gemeinnützige Siedlungsgenossenschaft", "sonstige", "1 Anteil",
     21.80, 231249339.46, 854692368.56, 572732248.26, 6163702.85),
    ("Oberwarter gemeinnützige Bau-, Wohn- und Siedlungsgenossenschaft", "sonstige", "8 Anteile",
     174.40, 291689048.53, 2210404471.11, 1811475390.28, 3556135.09),
]

with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["name", "art", "anteil", "buchwert", "eigenkapital", "bilanzsumme",
                "finanzverbindlichkeiten", "jahresergebnis"])
    w.writerows(ROWS)

summe = sum(r[3] for r in ROWS)
schulden = sum(r[6] for r in ROWS)
print(f"Portfolio: {len(ROWS)} Einheiten, Buchwert {summe/1e6:.1f} Mio, "
      f"Finanzverbindlichkeiten (Summe, ohne Konsolidierung) {schulden/1e9:.2f} Mrd")
print("->", OUT)
