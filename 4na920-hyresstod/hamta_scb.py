"""Hämtar SCB-data till 4NA920 (investeringsstöd och hyresbyggande) via PxWeb API v1.

Kör: python3 hamta_scb.py  -> skriver CSV:er i data/raw/
"""
import csv, json, pathlib, time, urllib.request

BAS = "https://api.scb.se/OV0104/v1/doris/sv/ssd/"
UT = pathlib.Path(__file__).parent / "data" / "raw"
UT.mkdir(parents=True, exist_ok=True)


def meta(tabell):
    with urllib.request.urlopen(BAS + tabell, timeout=60) as r:
        return json.load(r)


def kommuner(m):
    reg = next(v for v in m["variables"] if v["code"] == "Region")
    return [k for k in reg["values"] if len(k) == 4]


def hamta(tabell, urval, fil):
    body = json.dumps({"query": [{"code": k, "selection": {"filter": "item", "values": v}}
                                 for k, v in urval.items()],
                       "response": {"format": "csv"}}).encode()
    req = urllib.request.Request(BAS + tabell, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read()
    try:
        rad = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        rad = raw.decode("latin-1")
    (UT / fil).write_text(rad, encoding="utf-8")
    print(f"{fil}: {rad.count(chr(10))} rader")
    time.sleep(1)


# 1. Färdigställda lägenheter efter hustyp och upplåtelseform, kommun, år 1991-
t = "BO/BO0101/BO0101A/LghReHtypUfAr"
m = meta(t)
ar = next(v for v in m["variables"] if v["code"] == "Tid")["values"]
hamta(t, {"Region": kommuner(m), "Hustyp": ["FLERBO", "SMÅHUS"], "Upplatelseform": ["1", "2", "3"],
          "ContentsCode": ["0000005O"], "Tid": ar}, "fardigstallda_upplatelseform_ar.csv")

# 2. Påbörjade och färdigställda lägenheter, kommun, kvartal 2005K1-
t = "BO/BO0101/BO0101C/LagenhetNyKv16"
m = meta(t)
kv = [k for k in next(v for v in m["variables"] if v["code"] == "Tid")["values"] if k >= "2005"]
hamta(t, {"Region": kommuner(m), "Hustyp": ["FLERBO", "SMÅHUS"],
          "ContentsCode": ["BO0101A4", "BO0101A3"], "Tid": kv}, "paborjade_fardigstallda_kvartal.csv")

# 3. Folkmängd 31 dec, kommun, 1968-2024
t = "BE/BE0101/BE0101A/BefolkningNy"
m = meta(t)
ar = next(v for v in m["variables"] if v["code"] == "Tid")["values"]
hamta(t, {"Region": kommuner(m), "ContentsCode": ["BE0101N1"], "Tid": ar}, "folkmangd_ar.csv")
