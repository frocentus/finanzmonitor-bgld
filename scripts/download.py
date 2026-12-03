"""
Download der Landesvoranschlaege (LVA) und Rechnungsabschluesse (RA)
des Landes Burgenland von https://www.burgenland.at/ ... ab Jahr 2016.

Erzeugt:
  data/raw/<DOKUMENT_TYP>/<jahr>/<datei>
  data/raw/manifest.json   (URL, Jahr, Typ, Datei, Bytes, HTTP-Status)
"""
import json
import os
import ssl
import time
import urllib.error
import urllib.request

BASE = "https://www.burgenland.at"
# Arbeitsverzeichnis = Projektwurzel (bewusst nicht __file__, siehe README)
ROOT = os.getcwd()
if not os.path.isdir(os.path.join(ROOT, "scripts")):
    ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, "data", "raw")

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

LVA = "/fileadmin/user_upload/Downloads/Abt._3/"
RA = "/fileadmin/user_upload/Downloads/Abt._3/"

# (jahr, rolle, url)
LVA_FILES = [
    (2026, "Landesvoranschlag", LVA + "LVA_2026/LVA_2026.pdf"),
    (2026, "Erlaeuterungen", LVA + "LVA_2026/Erlaeuterungen_zum_LVA_2026.pdf"),
    (2026, "Detailbudget", LVA + "LVA_2026/Detailbudget_2026.xlsx"),

    (2025, "Landesvoranschlag", LVA + "LVA_2025/LVA_2025.pdf"),
    (2025, "Erlaeuterungen", LVA + "LVA_2025/Erlaeuterungen_LVA_2025.pdf"),
    (2025, "Detailbudget", LVA + "LVA_2025/Detailbudget_2025.xlsx"),
    (2025, "Nachtragsvoranschlag", LVA + "LVA_2026/NVA_2025.pdf"),

    (2024, "Landesvoranschlag", LVA + "LVA_2024/LVA_2024.pdf"),
    (2024, "Erlaeuterungen", LVA + "LVA_2024/Erlaeuterungen_LVA_2024.pdf"),
    (2024, "Detailbudget", LVA + "LVA_2024/Detailbudget_2024.xlsx"),
    (2024, "Nachtragsvoranschlag", LVA + "LVA_2024/NVA_2024.pdf"),

    (2023, "Landesvoranschlag", LVA + "LVA_2023/LVA_2023.pdf"),
    (2023, "Erlaeuterungen", LVA + "LVA_2023/Erlaeuterungen_LVA_2023_09.11.2022.pdf"),
    (2023, "Detailbudget_EHH", LVA + "LVA_2023/Detailbudget_EH_2023.xlsx"),
    (2023, "Detailbudget_FHH", LVA + "LVA_2023/Detailbudget_FH_2023.xlsx"),
    (2023, "Nachtragsvoranschlag", LVA + "LVA_2024/NVA_2023.pdf"),

    (2022, "Landesvoranschlag", LVA + "LVA_2022/LVA_2022_mit_Beschlussdatum.pdf"),
    (2022, "Erlaeuterungen", LVA + "LVA_2022/Erlaeuterungen_2022__Druck_11.11.pdf"),
    (2022, "Detailbudget_EHH", LVA + "LVA_2022/Detailbudget_EHH.xlsx"),
    (2022, "Detailbudget_FHH", LVA + "LVA_2022/Detailbudget_FHH.xlsx"),
    (2022, "Nachtragsvoranschlag", LVA + "LVA_2022/NVA_2022.pdf"),

    (2021, "Landesvoranschlag", LVA + "LVA_2021/LVA_2021.pdf"),
    (2021, "Erlaeuterungen_EHH", LVA + "LVA_2021/Erlaeuterungen_zum_Landesvoranschlag_2021_-_EHH.pdf"),
    (2021, "Erlaeuterungen_FHH", LVA + "LVA_2021/Erlaeuterungen_zum_Landesvoranschlag_2021_-_FHH.pdf"),
    (2021, "Detailbudget_EHH", LVA + "LVA_2021/Detailbudget_EHH.xlsx"),
    (2021, "Detailbudget_FHH", LVA + "LVA_2021/Detailbudget_FHH.xlsx"),
    (2021, "Nachtragsvoranschlag", LVA + "LVA_2021/NVA_2021_mit_Beschlussdatum.pdf"),

    (2020, "Landesvoranschlag", LVA + "LVA_2020/Veroeffentlichung_LVA_2020.pdf"),
    (2020, "Erlaeuterungen", LVA + "LVA_2020/Erlaeuterungen_2020.pdf"),
    (2020, "Detailbudget_EHH", LVA + "LVA_2020/Detailbudget_EHH_neu.xlsx"),
    (2020, "Detailbudget_FHH", LVA + "LVA_2020/Detailbudget_FHH_neu.xlsx"),
    (2020, "Nachtragsvoranschlag", LVA + "LVA_2020/NVA_2020_mit_Datum.pdf"),

    (2019, "Landesvoranschlag", LVA + "LVA_2019/Ordentlicher__Ausserordentlicher_und_Sondervoranschlag.pdf"),
    (2019, "Erlaeuterungen", LVA + "LVA_2019/Erlaeuterungen_Landesvoranschlag_2019.pdf"),
    (2019, "Nachtragsvoranschlag", LVA + "LVA_2019/Nachtragsvoranschlag_2019.pdf"),
    (2019, "VA_Extrakt", LVA + "LVA_2019/VA-Extrakt-2019_Refneu.xlsx"),
    (2019, "Voranschlagsquerschnitt", LVA + "LVA_2019/Voranschlagsquerschnitt.pdf"),
    (2019, "Schuldenstand", LVA + "LVA_2019/Nachweis_ueber_den_voraussichtlichen_Schuldenstand_und_Schuldendienst.pdf"),
    (2019, "Beschluss_Landtag", LVA + "LVA_2019/Beschluss_des_Burgenlaendischen_Landtages.pdf"),

    (2018, "Landesvoranschlag", LVA + "LVA_2018/LVA_18.xlsx"),
    (2018, "Erlaeuterungen", LVA + "LVA_2018/Erlaeuterungen_Landesvoranschlag_2018.pdf"),
    (2018, "Nachtragsvoranschlag", LVA + "LVA_2018/Nachtragsvoranschlag_2018.pdf"),
    (2018, "Voranschlagsquerschnitt", LVA + "LVA_2018/Voranschlagsquerschnitt.pdf"),
    (2018, "Schuldenstand", LVA + "LVA_2018/Nachweis_ueber_den_voraussichtlichen_Schuldenstand_und_Schuldendienst.pdf"),
    (2018, "Beschluss_Landtag", LVA + "LVA_2018/Beschluss_des_Burgenlaendischen_Landtages.pdf"),

    (2017, "Landesvoranschlag", LVA + "LVA_2017/Ordentlicher__Ausserordentlicher_und_Sondervoranschlag.pdf"),
    (2017, "Erlaeuterungen", LVA + "LVA_2017/Erlaeuterungen_LVA_2017.pdf"),
    (2017, "Nachtragsvoranschlag", LVA + "LVA_2017/NVA_2017.pdf"),
    (2017, "Voranschlagsquerschnitt", LVA + "LVA_2017/Voranschlagsquerschnitt.pdf"),
    (2017, "Schuldenstand", LVA + "LVA_2017/Nachweis_ueber_den_voraussichtlichen_Schuldenstand_und_Schuldendienst.pdf"),
    (2017, "Beschluss_Landtag", LVA + "LVA_2017/Beschluss_des_Burgenlaendischen_Landtages.pdf"),

    (2016, "Landesvoranschlag", LVA + "LVA_2016/Ordentlicher__Ausserordentlicher_und_Sondervoranschlag.pdf"),
    (2016, "Nachtragsvoranschlag", LVA + "LVA_2016/NVA_2016.pdf"),
    (2016, "Voranschlagsquerschnitt", LVA + "LVA_2016/Voranschlagsquerschnitt.pdf"),
    (2016, "Schuldenstand", LVA + "LVA_2016/Nachweis_ueber_den_voraussichtlichen_Schuldenstand_und_Schuldendienst.pdf"),
    (2016, "Beschluss_Landtag", LVA + "LVA_2016/Beschluss_des_Burgenlaendischen_Landtages.pdf"),
    (2016, "Erlaeuterungen", LVA + "LVA_2016/Erlaeuterungen_zum_Gender-Budgeting.pdf"),
]

RA_FILES = [
    (2025, "Rechnungsabschluss", RA + "RA_2025/RA_2025.pdf"),
    (2025, "Vermoegensrechnung", RA + "RA_2025/Vermoegensrechnung_2025.xlsx"),
    (2025, "Voranschlagsvergleichsrechnung", RA + "RA_2025/Voranschlagsvergleichsrechnung_2025.xlsx"),

    (2024, "Rechnungsabschluss", RA + "RA_2024/Rechnungsabschluss_2024.pdf"),
    (2024, "Vermoegensrechnung", RA + "RA_2024/Vermoegensrechnung_2024.xlsx"),
    (2024, "Voranschlagsvergleichsrechnung", RA + "RA_2024/Voranschlagsvergleichsrechnung_2024.xlsx"),

    (2023, "Rechnungsabschluss", RA + "RA_2023/Rechnungsabschluss_2023.pdf"),
    (2023, "Vermoegensrechnung", RA + "RA_2023/Vermoegensrechnung.xlsx"),
    (2023, "Voranschlagsvergleichsrechnung", RA + "RA_2023/Voranschlagsvergleichsrechnung.xlsx"),

    (2022, "Rechnungsabschluss", RA + "RA_2022/Rechnungsabschluss_2022.pdf"),
    (2022, "Vermoegensrechnung", RA + "RA_2022/Vermoegensrechnung.xlsx"),
    (2022, "Voranschlagsvergleichsrechnung", RA + "RA_2022/Voranschlagsvergleichsrechnung.xlsx"),

    (2021, "Rechnungsabschluss", RA + "RA_2021/Rechnungsabschluss_2021_FINAL_digital.pdf"),
    (2021, "Vermoegensrechnung", RA + "RA_2021/Vermoegensrechnung_Veroeffentlichung.xlsx"),
    (2021, "Voranschlagsvergleichsrechnung_EH", RA + "RA_2021/Voranschlagsvergleichsrechnung_EH_2021_Veroeffentlichung.xlsx"),
    (2021, "Voranschlagsvergleichsrechnung_FH", RA + "RA_2021/Voranschlagsvergleichsrechnung_FH_Veroeffentlichung.xlsx"),

    (2020, "Rechnungsabschluss", RA + "RA_2020/Rechnungsabschluss_2020_V20211108.pdf"),
    (2020, "Vermoegensrechnung", RA + "RA_2020/Vermoegensrechnung_Veroeffentlichung.xlsx"),
    (2020, "Voranschlagsvergleichsrechnung_EH", RA + "RA_2020/Voranschlagsvergleichsrechnung_EH_Veroeffentlichung.xlsx"),
    (2020, "Voranschlagsvergleichsrechnung_FH", RA + "RA_2020/Voranschlagsvergleichsrechnung_FH_Veroeffentlichung.xlsx"),

    (2019, "Rechnungsabschluss", RA + "RA_2019/RA_2019.pdf"),
    (2019, "Beilagen", RA + "RA_2019/RA_2019_Beilagen.pdf"),
    (2019, "Erlaeuterungen", RA + "RA_2019/RA-2019_Erlaeuterungen.pdf"),
    (2019, "Aufstellung", RA + "RA_2019/Aufstellung_zum_RA_2019.xlsx"),

    (2018, "Rechnungsabschluss", RA + "RA_2018/RA_2018.pdf"),
    (2018, "Beilagen", RA + "RA_2018/RA_2018_Beilagen.pdf"),
    (2018, "Erlaeuterungen", RA + "RA_2018/RA_2018_Erlaeuterungen.pdf"),
    (2018, "Veroeffentlichung", RA + "RA_2018/RA_2018_Veroeffentlichung.xlsx"),

    (2017, "Rechnungsabschluss", RA + "RA_2017/RA_2017.pdf"),
    (2017, "Beilagen", RA + "RA_2017/RA_2017_Beilagen.pdf"),

    (2016, "Rechnungsabschluss", RA + "RA_2016/RA_2016.pdf"),
    (2016, "Beilagen", RA + "RA_2016/RA_2016_Beilagen.pdf"),
]


def safe_name(role: str, url: str) -> str:
    base = url.rsplit("/", 1)[-1]
    return f"{role}__{base}"


def fetch(url: str, dest: str, retries: int = 4):
    if os.path.exists(dest) and os.path.getsize(dest) > 1024:
        return "cached", os.path.getsize(dest)
    ctx = ssl.create_default_context()
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=180, context=ctx) as resp:
                data = resp.read()
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status}")
            tmp = dest + ".part"
            with open(tmp, "wb") as fh:
                fh.write(data)
            os.replace(tmp, dest)
            return "ok", len(data)
        except Exception as exc:  # noqa: BLE001
            last = exc
            print(f"  retry {attempt + 1}/{retries}: {url} -> {exc}", flush=True)
            time.sleep(2 * (attempt + 1))
    return f"FAILED: {last}", 0


def main():
    plan = [("LVA", y, r, u) for (y, r, u) in LVA_FILES] + \
           [("RA", y, r, u) for (y, r, u) in RA_FILES]
    manifest = []
    for typ, jahr, rolle, rel in plan:
        url = BASE + rel
        folder = os.path.join(RAW, typ, str(jahr))
        os.makedirs(folder, exist_ok=True)
        dest = os.path.join(folder, safe_name(rolle, url))
        status, size = fetch(url, dest)
        manifest.append({
            "typ": typ, "jahr": jahr, "rolle": rolle, "url": url,
            "datei": os.path.relpath(dest, ROOT).replace("\\", "/"),
            "bytes": size, "status": status,
        })
        print(f"{typ} {jahr} {rolle:<32} {status:<12} {size/1e6:8.2f} MB", flush=True)

    with open(os.path.join(RAW, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)

    fails = [m for m in manifest if not m["status"].startswith(("ok", "cached"))]
    print(f"\nFertig: {len(manifest) - len(fails)}/{len(manifest)} OK")
    for f in fails:
        print("FEHLT:", f["url"], f["status"])


if __name__ == "__main__":
    main()
