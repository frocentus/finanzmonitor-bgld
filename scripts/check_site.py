"""Prüft die erzeugten Seiten: Navigation, Seitenanzahl, interne Links.

Aufruf: python scripts/check_site.py [ordner]   (Standard: dashboard/)
"""
import io
import os
import re
import sys

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDNER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASIS, "dashboard")
ORDNER = ORDNER if os.path.isabs(ORDNER) else os.path.join(BASIS, ORDNER)
ERWARTET = ["index", "konzern", "beteiligungen", "analyse", "wirtschaftsbericht-land",
            "wirtschaftsbericht-landesholding", "abgleich-lrh",
            "abgleich-landesholding", "methodik"]

fehler = []
for name in ERWARTET:
    pfad = os.path.join(ORDNER, f"{name}.html")
    if not os.path.exists(pfad):
        fehler.append(f"fehlt: {name}.html")
        continue
    s = io.open(pfad, encoding="utf-8").read()
    m = re.search(r'<nav class="topnav">(.*?)</nav>', s, re.S)
    if not m:
        fehler.append(f"keine Navigation: {name}.html")
        continue
    links = re.findall(r'<a href="([^"]+)"', m.group(1))
    aktiv = len(re.findall(r'class="on"', m.group(1)))
    if len(links) != len(ERWARTET):
        fehler.append(f"{name}.html: {len(links)} statt {len(ERWARTET)} Menüpunkte")
    if aktiv != 1:
        fehler.append(f"{name}.html: {aktiv} aktive Menüpunkte")
    for ziel in links:
        if ziel.endswith(".html") and not os.path.exists(os.path.join(ORDNER, ziel)):
            fehler.append(f"{name}.html -> {ziel}: Zieldatei fehlt")
    # interne Links im Inhalt prüfen
    for ziel in set(re.findall(r'href="([a-z0-9\-]+\.html)(?:#[^"]*)?"', s)):
        if not os.path.exists(os.path.join(ORDNER, ziel)):
            fehler.append(f"{name}.html: toter Verweis auf {ziel}")

if fehler:
    print("FEHLER:")
    for f in fehler:
        print("  -", f)
    raise SystemExit(1)
print(f"OK: {len(ERWARTET)} Seiten, Navigation vollständig, keine toten internen Links.")
