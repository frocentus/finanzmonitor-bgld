"""
Gemeinsame Hilfsfunktionen fuer die XLSX-Parser (Spaltenerkennung).
"""
import re

PLAIN_YEAR = re.compile(r"(20\d{2})")


def to_num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace("\u00a0", "")
    if s in ("", "-"):
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def classify(label):
    """Spaltenbeschriftung -> (haushalt F/E/None, art VA/RA, jahr)."""
    lu = label.upper().replace(".", " ")
    if "DIFFERENZ" in lu or "UNTERSCHIED" in lu:
        return None
    m = PLAIN_YEAR.search(lu)
    if not m:
        return None
    hh = None
    if re.search(r"\bFH\b|FHH", lu):
        hh = "F"
    elif re.search(r"\bEH\b|EHH", lu):
        hh = "E"
    art = "RA" if re.search(r"\bRA\b|RECHNUNG", lu) else "VA"
    return hh, art, int(m.group(1))


def mv_group(mv):
    """MVAG -> Klasse op / inv / fin (None wenn unbekannt)."""
    s = str(mv or "").strip()
    if len(s) < 2 or not s[0].isdigit():
        return None
    return {"1": "op", "2": "op", "3": "inv", "4": "inv",
            "5": "fin", "6": "fin"}.get(s[1])


def find_header_row(rows, keys=("Finanzposition", "Gruppe (HH", "Abschnitt")):
    for i, r in enumerate(rows[:10]):
        joined = " | ".join("" if c is None else str(c) for c in r)
        if any(k in joined for k in keys):
            return i
    return None


def mv_columns(header):
    cols = []
    for i, h in enumerate(header):
        s = ("" if h is None else str(h)).strip().upper()
        if s.startswith("MV"):
            cols.append(i)
    return cols


# Gruppennamen sind stabiler als die Gruppennummer (in einzelnen Dateien
# ist die Nummer falsch, z.B. "Gruppe 4 - Kunst, Kultur und Kultus").
_GRUPPEN_PREFIXE = [
    ("VERTRETUNGSK", "0"),
    ("OFFENTLICHEORDNUNG", "1"),
    ("UNTERRICHT", "2"),
    ("KUNST", "3"),
    ("SOZIALE", "4"),
    ("GESUNDHEIT", "5"),
    ("STRASSEN", "6"),
    ("WIRTSCHAFTSFORDERUNG", "7"),
    ("DIENSTLEISTUNGEN", "8"),
    ("FINANZWIRTSCHAFT", "9"),
]


def gruppe_aus_name(name):
    n = re.sub(r"[^A-ZÄÖÜ]", "", (name or "").upper())
    if not n:
        return None
    n = (n.replace("Ä", "A").replace("Ö", "O").replace("Ü", "U"))
    for prefix, nr in _GRUPPEN_PREFIXE:
        if n.startswith(prefix):
            return nr
    return None
