#!/usr/bin/env python3
"""Räkna fram stödregion 2/3 per år ur regeln i 7 § förordningen (2016:881).

Kommuner utanför Stockholms, Göteborgs och Malmös FA-regioner hamnar i region 2
om de (p. 5) "årligen ökat befolkningsmässigt under de senaste tre till fem
åren med sammantaget minst fem procent" eller (p. 6) har fler än 75 000
invånare. Boverket beslutar en gång om året på SCB:s folkmängd per 31 december.

Regeln är tvetydig, så flera tolkningar testas mot de två indelningar som är
kända: före beslutet 2021 (folkmängd 2019) och efter (folkmängd 2020).

Kör hamta.py först. Skriver:
- data/fa15.csv                 kommun -> FA-region (Tillväxtanalys PM 2015:22)
- data/region_rakna_fram.csv    kommun x beslutsår 2017-2021, löpvariabel, region
- data/figur_rd_5procent.png    utfall mot befolkningstillväxt runt 5 %
"""

import re
import subprocess
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

DATA = Path(__file__).resolve().parent / "data"
FA_PDF = ("https://tillvaxtverket.se/download/18.8fc3d8b1855c7f9043218/"
          "1672314724306/pm_2015_22_FA-regioner.pdf")
STORSTAD_FA = {"Stockholm", "Göteborg", "Malmö-Lund"}
GRANS = 0.05
STOR = 75_000


def las_fa15() -> pd.DataFrame:
    pdf = requests.get(FA_PDF, timeout=60).content
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "fa.pdf"
        p.write_bytes(pdf)
        text = subprocess.run(["pdftotext", "-layout", str(p), "-"],
                              capture_output=True, text=True, check=True).stdout
    text = text.split("Bilaga 1")[-1]
    rader, fa = [], None
    for rad in text.splitlines():
        m = re.match(r"\s*(\d{2})\s{2,}(\S.*?)\s{2,}(\d{4})\s+(\S.*)$", rad)
        if m:
            fa = m.group(2).strip()
            rader.append((m.group(3), m.group(4).strip(), fa))
            continue
        m = re.match(r"\s{20,}(\d{4})\s+(\S.*)$", rad)
        if m and fa:
            rader.append((m.group(1), m.group(2).strip(), fa))
    df = pd.DataFrame(rader, columns=["kommunkod", "kommun_fa", "fa15"])
    df["kommunkod"] = df.kommunkod.replace({"0751": "0781"})  # Ljungby, fel kod i PM:et
    return df.drop_duplicates("kommunkod")


def tolkningar(b: pd.DataFrame, t: int) -> pd.DataFrame:
    """Löpvariabler med folkmängd per 31 dec år t (beslut år t+1)."""
    g = lambda k: b[t] / b[t - k] - 1
    arlig = pd.concat([b[t - i] / b[t - i - 1] - 1 for i in range(3)], axis=1)
    return pd.DataFrame({
        "tillv_3": g(3), "tillv_4": g(4), "tillv_5": g(5),
        "alla_3_ar_positiva": (arlig > 0).all(axis=1),
        "folkmangd": b[t],
    })


REGLER = {
    "5 år >= 5 %": lambda d: d.tillv_5 >= GRANS,
    "3 år >= 5 %": lambda d: d.tillv_3 >= GRANS,
    "3, 4 eller 5 år >= 5 %": lambda d: d[["tillv_3", "tillv_4", "tillv_5"]].max(axis=1) >= GRANS,
    "5 år >= 5 % och växt varje år (3 år)": lambda d: (d.tillv_5 >= GRANS) & d.alla_3_ar_positiva,
}


def main() -> None:
    reg = pd.read_csv(DATA / "regioner.csv", dtype={"kommunkod": str})
    panel = pd.read_csv(DATA / "kommunpanel_ar.csv", dtype={"kommunkod": str})
    fa = las_fa15()
    fa.to_csv(DATA / "fa15.csv", index=False)
    reg = reg.merge(fa[["kommunkod", "fa15"]], on="kommunkod", how="left")
    saknas = reg[reg.fa15.isna()].kommun.tolist()
    print(f"FA15 saknas för: {saknas}")
    reg["storstad"] = reg.fa15.isin(STORSTAD_FA)

    b = panel.pivot(index="kommunkod", columns="ar", values="folkmangd")

    # Validering: utanför storstäderna, region 2 eller 3
    kontroll = reg[~reg.storstad].set_index("kommunkod")
    print(f"\nKommuner där regeln avgör: {len(kontroll)}")
    print("Träffsäkerhet mot kända indelningar (antal fel av", len(kontroll), "):")
    for namn, regel in REGLER.items():
        fel = []
        for t, kol in [(2019, "region_fore_2021"), (2020, "region_efter_2021")]:
            d = tolkningar(b, t).loc[kontroll.index]
            pred = np.where(regel(d) | (d.folkmangd > STOR), 2, 3)
            fel.append(int((pred != kontroll[kol]).sum()))
        print(f"  {namn:42s} före 2021: {fel[0]:3d}   efter 2021: {fel[1]:3d}")

    # Räkna fram 2017-2021 med huvudtolkningen
    regel = REGLER["5 år >= 5 %"]
    ut = []
    for beslutsar in range(2017, 2022):
        d = tolkningar(b, beslutsar - 1).loc[kontroll.index]
        d["region_2"] = regel(d) | (d.folkmangd > STOR)
        d["beslutsar"] = beslutsar
        ut.append(d.reset_index())
    ut = pd.concat(ut).merge(reg[["kommunkod", "kommun", "fa15"]], on="kommunkod")
    ut["region_regel"] = np.where(ut.region_2, 2, 3)
    # Före 2021 tycks Boverket bara ha flyttat kommuner uppåt; 2021 var den
    # första översynen nedåt (beslut dnr 2030/2021). Spärrmodell: en kommun som
    # kvalificerat sig för region 2 2017-2020 ligger kvar där till 2021.
    ut = ut.sort_values(["kommunkod", "beslutsar"])
    sparr = ut[ut.beslutsar <= 2020].groupby("kommunkod").region_2.cummax()
    ut["region"] = ut.region_regel
    ut.loc[sparr.index, "region"] = np.where(sparr, 2, 3)
    fore = ut[ut.beslutsar == 2020].set_index("kommunkod").region
    avvik = kontroll.loc[fore.index][fore != kontroll.loc[fore.index, "region_fore_2021"]]
    print(f"\nSpärrmodellen mot indelningen före 2021: {len(avvik)} fel: "
          f"{avvik.kommun.tolist()}")
    ut.to_csv(DATA / "region_rakna_fram.csv", index=False)
    bred = ut.pivot(index="kommun", columns="beslutsar", values="region")
    byten = bred[bred.nunique(axis=1) > 1]
    print(f"\nKommuner som byter region någon gång 2017–2021: {len(byten)}")
    print(byten.to_string())

    figur_rd(panel, ut)


def figur_rd(panel: pd.DataFrame, ut: pd.DataFrame) -> None:
    """Utfall mot löpvariabeln vid första beslutet (2017, folkmängd 2011-2016)."""
    lop = ut[(ut.beslutsar == 2017) & (ut.folkmangd <= STOR)][["kommunkod", "tillv_5"]]
    p = panel[panel.kommunkod.isin(lop.kommunkod)]

    def per1000(ar_fran, ar_till):
        q = p[p.ar.between(ar_fran, ar_till)].groupby("kommunkod").agg(
            lgh=("fardig_hyresratt_flerbo", "sum"), bef=("folkmangd", "mean"))
        return (q.lgh / q.bef * 1000 / (ar_till - ar_fran + 1)).rename("y")

    paneler = [
        ("Under stödet: färdigställda 2018–2023", per1000(2018, 2023)),
        ("Placebo före stödet: färdigställda 2010–2015", per1000(2010, 2015)),
    ]
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), dpi=150, sharey=True)
    for ax, (titel, y) in zip(axs, paneler):
        d = lop.merge(y, left_on="kommunkod", right_index=True)
        d["x"] = (d.tillv_5 - GRANS) * 100
        d = d[d.x.between(-8, 8)]
        ax.scatter(d.x, d.y, s=8, color="#bbb", zorder=1)
        d["bin"] = (d.x // 1) + 0.5
        bins = d.groupby("bin").y.mean()
        ax.scatter(bins.index, bins.values, s=30, color="#3b1f5c", zorder=3)
        for sida, farg in [(d.x < 0, "#7a869a"), (d.x >= 0, "#c2185b")]:
            s = d[sida & d.x.between(-4, 4)]
            k = np.polyfit(s.x, s.y, 1)
            xs = np.linspace(s.x.min(), s.x.max(), 20)
            ax.plot(xs, np.polyval(k, xs), color=farg, lw=2, zorder=2)
        ax.axvline(0, color="#333", lw=0.8, ls="--")
        ax.set_title(titel, fontsize=10, loc="left")
        ax.set_xlabel("befolkningstillväxt 2011–2016 minus 5 %, procentenheter")
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_ylim(0, 6)
    axs[0].set_ylabel("hyresrätter i flerbostadshus\nper 1 000 inv. och år")
    fig.suptitle("Region 2 (5 800 kr/m²) till höger om gränsen, region 3 (4 800 kr/m²) "
                 "till vänster. Kommuner utanför storstads-FA, < 75 000 inv.",
                 fontsize=9, x=0.01, ha="left")
    fig.text(0.01, 0.01, "Källa: SCB (BO0101, BE0101), förordning 2016:881 7 §, "
             "Tillväxtanalys FA15. Lila punkter: medel per 1-procentsintervall; "
             "linjer: linjär anpassning inom ±4 procentenheter. Y-axeln kapad vid 6.",
             fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(DATA / "figur_rd_5procent.png")


if __name__ == "__main__":
    main()
