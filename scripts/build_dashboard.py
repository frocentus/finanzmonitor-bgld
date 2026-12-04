"""
Baut dashboard/index.html aus template.html + data.json.

Hinweis: Die vollständige Website (Dashboard + Berichts-Unterseiten mit Navigation)
wird mit scripts/build_site.py erzeugt. Dieses Skript baut nur die Dashboard-Seite
und ist für Einzelanpassungen gedacht.
"""
import os

ROOT = os.getcwd()
DASH = os.path.join(ROOT, "dashboard")


def main():
    with open(os.path.join(DASH, "template.html"), encoding="utf-8") as fh:
        tpl = fh.read()
    with open(os.path.join(DASH, "data.json"), encoding="utf-8") as fh:
        daten = fh.read()

    # Navigation (identisch zu build_site.py)
    seiten = [
        ("index.html", "Übersicht"), ("konzern.html", "Konzern"),
        ("beteiligungen.html", "Beteiligungen"),
        ("analyse.html", "Analyse"),
        ("wirtschaftsbericht-land.html", "Bericht Land"),
        ("wirtschaftsbericht-landesholding.html", "Bericht Landesholding"),
        ("abgleich-lrh.html", "Abgleich LRH"),
        ("abgleich-landesholding.html", "Abgleich Landesholding"),
        ("methodik.html", "Methodik"),
    ]
    teile = []
    for i, (datei, titel) in enumerate(seiten):
        if i == 6:
            teile.append('<span class="sep"></span>')
        cls = ' class="on"' if datei == "index.html" else ""
        teile.append(f'<a href="{datei}"{cls}>{titel}</a>')
    nav = "".join(teile)

    html = tpl.replace("<!--NAV-->", nav).replace("__DATA__", daten)
    out = os.path.join(DASH, "index.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("geschrieben:", out, f"{os.path.getsize(out) / 1024:.0f} KB")
    print("Hinweis: für alle Unterseiten scripts/build_site.py ausführen.")


if __name__ == "__main__":
    main()
