#!/usr/bin/env python3
"""Investeringsstödet till hyresbostäder: öppen kommunpanel för 4NA920.

Hämtar allt från öppna källor:
- SCB (PxWeb-API): färdigställda lägenheter per kommun, hustyp och
  upplåtelseform (år), påbörjade och färdigställda lägenheter per kommun och
  hustyp (kvartal), samt folkmängd per kommun (31 dec).
- Boverket: regionindelningen för stödet (juni 2021, PDF) och beslutet
  2021-05-24 (dnr 2030/2021) om vilka kommuner som flyttades mellan region 2
  och region 3.

Skriver till data/:
- regioner.csv          kommun, region före och efter beslutet 2021
- kommunpanel_ar.csv    kommun x år: hyresrätter, folkmängd, region
- kommunpanel_kvartal.csv  kommun x kvartal: påbörjade/färdigställda
- loparvariabel_2020.csv   befolkningstillväxt 3 och 5 år till 2020-12-31
- figur_hyresratter_per_region.png

Kräver pdftotext (poppler-utils) för Boverket-PDF:en."""

import io
import re
import subprocess
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SCB = "https://api.scb.se/OV0104/v1/doris/sv/ssd"
BOVERKET_REGION_PDF = (
    "https://www.boverket.se/contentassets/6dde4b62144447dd871947f98f0855aa/"
    "2021-05-regionindelning---stod_tillganglig.pdf"
)

# Boverkets beslut 2021-05-24, dnr 2030/2021. Verkställt 2021-09-01, men enligt
# ändringsbeslut 2021-08-26 (dnr 3973/2021) gäller gamla indelningen för
# ansökningar inkomna före 2021-05-24.
UPP_TILL_REGION_2 = ["Mjölby"]
NER_TILL_REGION_3 = [
    "Alvesta", "Aneby", "Avesta", "Borlänge", "Essunga", "Fagersta", "Hultsfred",
    "Hylte", "Högsby", "Kungsör", "Köping", "Lessebo", "Ludvika", "Mönsterås",
    "Nässjö", "Oxelösund", "Ronneby", "Sandviken", "Strömstad", "Sävsjö",
    "Uddevalla", "Vänersborg", "Östersund",
]
STODNIVA_KR_M2 = {1: 7100, 2: 5800, 3: 4800}

# Stavningar i Boverkets PDF som skiljer sig från SCB:s kommunnamn
NAMNFIX = {
    "Stafanstorp": "Staffanstorp",
    "Säfe": "Säffle",
    "Upplands-Väsby": "Upplands Väsby",
    "Bengtfors": "Bengtsfors",
    "Robertfors": "Robertsfors",
}


def scb(tabell: str, query: list[dict]) -> pd.DataFrame:
    """POST mot SCB:s PxWeb v1 och returnera en lång tabell med koder."""
    r = requests.post(
        f"{SCB}/{tabell}",
        json={"query": query, "response": {"format": "json"}},
        timeout=120,
    )
    r.raise_for_status()
    d = r.json()
    nycklar = [c["code"] for c in d["columns"] if c["type"] != "c"]
    innehall = [c["code"] for c in d["columns"] if c["type"] == "c"]
    rader = []
    for rad in d["data"]:
        for kod, varde in zip(innehall, rad["values"]):
            post = dict(zip(nycklar, rad["key"]))
            post["ContentsCode"] = kod
            post["varde"] = None if varde in ("..", "-", "") else float(varde)
            rader.append(post)
    return pd.DataFrame(rader)


def kommunkoder() -> pd.DataFrame:
    meta = requests.get(f"{SCB}/BO/BO0101/BO0101A/LghReHtypUfAr", timeout=60).json()
    reg = next(v for v in meta["variables"] if v["code"] == "Region")
    df = pd.DataFrame({"kommunkod": reg["values"], "kommun": reg["valueTexts"]})
    return df[df.kommunkod.str.len() == 4].reset_index(drop=True)


def alla(tabell: str, kod: str) -> list[str]:
    meta = requests.get(f"{SCB}/{tabell}", timeout=60).json()
    return next(v for v in meta["variables"] if v["code"] == kod)["values"]


def hamta_arspanel(koder: list[str]) -> pd.DataFrame:
    tab = "BO/BO0101/BO0101A/LghReHtypUfAr"
    df = scb(tab, [
        {"code": "Region", "selection": {"filter": "item", "values": koder}},
        {"code": "Hustyp", "selection": {"filter": "item", "values": ["FLERBO", "SMÅHUS"]}},
        {"code": "Upplatelseform", "selection": {"filter": "item", "values": ["1", "2"]}},
        {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
    ])
    form = {"1": "hyresratt", "2": "bostadsratt"}
    hus = {"FLERBO": "flerbo", "SMÅHUS": "smahus"}
    df["serie"] = "fardig_" + df.Upplatelseform.map(form) + "_" + df.Hustyp.map(hus)
    df = df.pivot_table(index=["Region", "Tid"], columns="serie", values="varde",
                        aggfunc="sum").reset_index()
    df.columns.name = None
    return df.rename(columns={"Region": "kommunkod", "Tid": "ar"})


def hamta_folkmangd(koder: list[str]) -> pd.DataFrame:
    # Civilstånd, ålder och kön utelämnas: SCB summerar över dem (elimination)
    df = scb("BE/BE0101/BE0101A/BefolkningNy", [
        {"code": "Region", "selection": {"filter": "item", "values": koder}},
        {"code": "ContentsCode", "selection": {"filter": "item", "values": ["BE0101N1"]}},
        {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
    ])
    return df.rename(columns={"Region": "kommunkod", "Tid": "ar", "varde": "folkmangd"})[
        ["kommunkod", "ar", "folkmangd"]]


def hamta_kvartal(koder: list[str]) -> pd.DataFrame:
    tab = "BO/BO0101/BO0101C/LagenhetNyKv16"
    tider = [t for t in alla(tab, "Tid") if t >= "2010K1"]
    df = scb(tab, [
        {"code": "Region", "selection": {"filter": "item", "values": koder}},
        {"code": "Hustyp", "selection": {"filter": "item", "values": ["FLERBO", "SMÅHUS"]}},
        {"code": "ContentsCode", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "Tid", "selection": {"filter": "item", "values": tider}},
    ])
    df["serie"] = df.ContentsCode.map({"BO0101A4": "paborjade", "BO0101A3": "fardig"}) \
        + "_" + df.Hustyp.str.lower()
    df = df.pivot_table(index=["Region", "Tid"], columns="serie", values="varde",
                        aggfunc="sum").reset_index()
    df.columns.name = None
    return df.rename(columns={"Region": "kommunkod", "Tid": "kvartal"})


def las_regionindelning() -> pd.DataFrame:
    """Läs avsnitt 1-3 (hyresbostäder) ur Boverkets PDF, juni 2021."""
    pdf = requests.get(BOVERKET_REGION_PDF, timeout=60).content
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "reg.pdf"
        p.write_bytes(pdf)
        text = subprocess.run(["pdftotext", "-layout", str(p), "-"],
                              capture_output=True, text=True, check=True).stdout
    text = text.split("Studentbostäder")[0]
    rader, region = [], None
    for rad in text.splitlines():
        m = re.match(r"\s*([123])\.\s", rad)
        if m:
            region = int(m.group(1))
            continue
        if region is None or "Boverket" in rad:
            continue
        for namn in re.split(r"\s{2,}", rad.strip()):
            if namn:
                rader.append({"kommun": NAMNFIX.get(namn, namn), "region_pdf": region})
    return pd.DataFrame(rader)


def bygg_regioner(kommuner: pd.DataFrame) -> pd.DataFrame:
    pdf = las_regionindelning()
    # PDF:en har några kommuner i både region 2 och 3; beslutet avgör
    dubbla = sorted(pdf[pdf.duplicated("kommun", keep=False)].kommun.unique())
    pdf = pdf.sort_values("region_pdf").drop_duplicates("kommun", keep="last")
    reg = kommuner.merge(pdf, on="kommun", how="left")
    saknas = reg[reg.region_pdf.isna()].kommun.tolist()
    if saknas:
        raise SystemExit(f"Kommuner utan region i PDF:en: {saknas}")
    reg["region_efter_2021"] = reg.region_pdf.astype(int)
    reg.loc[reg.kommun.isin(UPP_TILL_REGION_2), "region_efter_2021"] = 2
    reg.loc[reg.kommun.isin(NER_TILL_REGION_3), "region_efter_2021"] = 3
    reg["region_fore_2021"] = reg.region_efter_2021
    reg.loc[reg.kommun.isin(UPP_TILL_REGION_2), "region_fore_2021"] = 3
    reg.loc[reg.kommun.isin(NER_TILL_REGION_3), "region_fore_2021"] = 2
    reg["bytte_2021"] = reg.region_fore_2021 != reg.region_efter_2021
    reg["stod_kr_m2_fore_2021"] = reg.region_fore_2021.map(STODNIVA_KR_M2)
    reg["stod_kr_m2_efter_2021"] = reg.region_efter_2021.map(STODNIVA_KR_M2)
    print(f"Dubbelt listade i PDF:en (löst via beslutet): {dubbla}")
    return reg.drop(columns="region_pdf")


def figur(panel: pd.DataFrame, sokvag: Path) -> None:
    p = panel[(panel.ar >= 2005)].copy()
    p["grupp"] = p.region_fore_2021.map({1: "Region 1 (7 100 kr/m²)",
                                         2: "Region 2 (5 800 kr/m²)",
                                         3: "Region 3 (4 800 kr/m²)"})
    g = p.groupby(["ar", "grupp"]).agg(lgh=("fardig_hyresratt_flerbo", "sum"),
                                       bef=("folkmangd", "sum")).reset_index()
    g["per_1000"] = g.lgh / g.bef * 1000
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    for (namn, d), farg in zip(g.groupby("grupp"), ["#3b1f5c", "#c2185b", "#7a869a"]):
        ax.plot(d.ar.astype(int), d.per_1000, label=namn, color=farg, lw=2)
    ax.axvspan(2016.5, 2022.5, color="#eee", zorder=0)
    ax.text(2016.7, ax.get_ylim()[1] * 0.95, "stöd beviljas\n2017–2022", fontsize=8,
            va="top", color="#555")
    ax.set_title("Färdigställda hyresrätter i flerbostadshus per 1 000 invånare\n"
                 "efter stödregion (indelning före maj 2021)", fontsize=11, loc="left")
    ax.set_ylabel("lägenheter per 1 000 inv.")
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=9)
    fig.text(0.01, 0.01, "Källa: SCB (BO0101, BE0101), Boverket regionindelning 2021. "
             "Färdigställda släpar 1–2 år efter byggstart.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(sokvag)


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    kommuner = kommunkoder()
    koder = kommuner.kommunkod.tolist()

    regioner = bygg_regioner(kommuner)
    regioner.to_csv(DATA_DIR / "regioner.csv", index=False)

    ar = hamta_arspanel(koder)
    bef = hamta_folkmangd(koder)
    panel = (ar.merge(bef, on=["kommunkod", "ar"], how="left")
               .merge(regioner, on="kommunkod", how="left"))
    panel["ar"] = panel.ar.astype(int)
    panel.to_csv(DATA_DIR / "kommunpanel_ar.csv", index=False)

    kv = hamta_kvartal(koder).merge(regioner, on="kommunkod", how="left")
    kv.to_csv(DATA_DIR / "kommunpanel_kvartal.csv", index=False)

    # Löpvariabeln bakom region 2/3: befolkningsökning de senaste 3-5 åren
    b = bef.assign(ar=bef.ar.astype(int)).pivot(index="kommunkod", columns="ar",
                                                 values="folkmangd")
    lop = pd.DataFrame({
        "tillvaxt_3ar": b[2020] / b[2017] - 1,
        "tillvaxt_5ar": b[2020] / b[2015] - 1,
        "folkmangd_2020": b[2020],
    }).reset_index().merge(regioner, on="kommunkod")
    lop.to_csv(DATA_DIR / "loparvariabel_2020.csv", index=False)

    figur(panel, DATA_DIR / "figur_hyresratter_per_region.png")
    print(f"{len(regioner)} kommuner, {panel.ar.min()}–{panel.ar.max()} (år), "
          f"{kv.kvartal.min()}–{kv.kvartal.max()} (kvartal)")
    print(regioner.groupby(["region_fore_2021", "region_efter_2021"]).size())


if __name__ == "__main__":
    main()
