"""
Baut die komplette Website: Dashboard + alle Berichte als Unterseiten
im einheitlichen Design mit gemeinsamer Navigation.

Erzeugt in dashboard/ (oder --out <ordner>):
  index.html, konzern.html, analyse.html, wirtschaftsbericht-land.html,
  wirtschaftsbericht-landesholding.html, abgleich-lrh.html,
  abgleich-landesholding.html, methodik.html
"""
import html
import io
import os
import re

import markdown

from site_common import DASH, ROOT, SEITEN, lade_css, nav_html, shell, ziel_ordner
from build_konzern import KONZERN_CSS, konzern_body
from build_beteiligungen_page import BETEILIGUNGEN_CSS, body as beteiligungen_body

# Interne Verweise von .md auf die generierten Seiten
MAPPING = {
    "ANALYSE.md": "analyse.html",
    "WIRTSCHAFTSBERICHT_LAND.md": "wirtschaftsbericht-land.html",
    "WIRTSCHAFTSBERICHT_LANDESHOLDING.md": "wirtschaftsbericht-landesholding.html",
    "ABGLEICH_LRH.md": "abgleich-lrh.html",
    "ABGLEICH_LANDESHOLDING.md": "abgleich-landesholding.html",
    "README.md": "methodik.html",
}


def markdown_zu_html(md_text: str) -> str:
    # Die H1 steht bereits im Seitenkopf – im Fließtext nicht doppelt zeigen
    zeilen = md_text.splitlines()
    if zeilen and zeilen[0].startswith("# "):
        md_text = "\n".join(zeilen[1:]).lstrip("\n")

    md = markdown.Markdown(extensions=["tables", "toc", "fenced_code", "sane_lists"],
                           extension_configs={"toc": {"toc_depth": "2", "permalink": False}})
    body = md.convert(md_text)

    for quelle, ziel in MAPPING.items():
        body = body.replace(f'href="{quelle}"', f'href="{ziel}"')

    body = body.replace("<table>", '<div class="table-wrap"><table>')
    body = body.replace("</table>", "</table></div>")

    if body.count("<h2") >= 3:
        punkte = []
        for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', body, re.S):
            text = re.sub(r"<[^>]+>", "", m.group(2)).strip()
            punkte.append(f'<li><a href="#{m.group(1)}">{html.escape(text)}</a></li>')
        body = f'<div class="toc"><b>Inhalt</b><ul>{"".join(punkte)}</ul></div>' + body
    return body


def verankere(body: str) -> str:
    """Gibt jedem <h2> eine Sprungmarke, damit Kapitel direkt verlinkbar sind."""
    umlaut = {"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}

    def ersetze(m):
        titel = re.sub(r"<[^>]+>", "", m.group(1)).strip().lower()
        for a, b in umlaut.items():
            titel = titel.replace(a, b)
        anker = re.sub(r"[^a-z0-9]+", "-", titel).strip("-")[:48]
        return f'<h2 id="{anker}">{m.group(1)}</h2>'
    return re.sub(r"<h2>(.*?)</h2>", ersetze, body, flags=re.S)


def main():
    ziel, separat = ziel_ordner()
    css = lade_css()

    with io.open(os.path.join(DASH, "template.html"), encoding="utf-8") as fh:
        template = fh.read()
    daten = io.open(os.path.join(DASH, "data.json"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(DASH, "data.json")) else "{}"

    erzeugt = []
    for datei, titel, quelle, seiten_titel, untertitel in SEITEN:
        ziel_pfad = os.path.join(ziel, datei)
        if quelle is None:
            seite = template.replace("<!--NAV-->", nav_html(datei))
            seite = seite.replace("__DATA__", daten)
            seite = seite.replace("<title>Finanzmonitor Land Burgenland 2016–2026</title>",
                                  f"<title>{html.escape(seiten_titel)} – Finanzmonitor</title>")
        elif quelle == "__KONZERN__":
            seite = shell(css, datei, seiten_titel, untertitel, verankere(konzern_body()),
                          KONZERN_CSS)
        elif quelle == "__BETEILIGUNGEN__":
            seite = shell(css, datei, seiten_titel, untertitel,
                          verankere(beteiligungen_body()), BETEILIGUNGEN_CSS)
        else:
            md_text = io.open(os.path.join(ROOT, quelle), encoding="utf-8").read()
            inhalt = f'<main class="wrap"><article class="doc">{markdown_zu_html(md_text)}</article></main>'
            seite = shell(css, datei, seiten_titel, untertitel, inhalt)
        with io.open(ziel_pfad, "w", encoding="utf-8") as fh:
            fh.write(seite)
        erzeugt.append((datei, os.path.getsize(ziel_pfad)))

    if separat:
        with io.open(os.path.join(ziel, ".nojekyll"), "w", encoding="utf-8") as fh:
            fh.write("")

    for datei, groesse in erzeugt:
        print(f"  {datei:<38}{groesse/1024:8.0f} KB")
    print(f"\n{len(erzeugt)} Seiten in {ziel} erzeugt.")


if __name__ == "__main__":
    main()
