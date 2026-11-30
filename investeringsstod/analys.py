#!/usr/bin/env python3
"""Första kausala skattningar: staplad RD vid 5-procentsgränsen och event study.

Kör hamta.py och regel.py först. Utfall: påbörjade lägenheter i flerbostadshus
per 1 000 invånare (SCB, kvartal). Påbörjade finns inte per upplåtelseform per
kommun, så bostadsrätter ingår och späder ut effekten.

1. Staplad RD: varje beslutsår Y = 2017-2021 är en egen stapel. Löpvariabel =
   befolkningstillväxt 5 år till 31 dec Y-1 minus 5 %. Utfall = påbörjade under
   de fyra kvartalen Y K3 - Y+1 K2 (beslut mitt i året, byggstart inom ett år).
   Skarp RD på regelns tilldelning (intention to treat) och fuzzy RD där
   faktisk region (spärrmodellen) instrumenteras med regeln.
   Placebo: samma konstruktion för Y = 2011-2015, före stödet.
2. Event study: kommuner som flyttades upp till region 2 2018 jämfört med
   kommuner som aldrig var i region 2, kommun x år, kommun- och årsfixa effekter.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from linearmodels.iv import IV2SLS

DATA = Path(__file__).resolve().parent / "data"
GRANS = 0.05
STOR = 75_000


def las():
    kv = pd.read_csv(DATA / "kommunpanel_kvartal.csv", dtype={"kommunkod": str})
    ar = pd.read_csv(DATA / "kommunpanel_ar.csv", dtype={"kommunkod": str})
    reg = pd.read_csv(DATA / "region_rakna_fram.csv", dtype={"kommunkod": str})
    return kv, ar, reg


def befolkning(ar: pd.DataFrame) -> pd.DataFrame:
    return ar.pivot(index="kommunkod", columns="ar", values="folkmangd")


def utfall_fonster(kv: pd.DataFrame, b: pd.DataFrame, Y: int) -> pd.Series:
    """Påbörjade flerbostadshus per 1 000 inv. under Y K3 - Y+1 K2."""
    fonster = [f"{Y}K3", f"{Y}K4", f"{Y + 1}K1", f"{Y + 1}K2"]
    s = kv[kv.kvartal.isin(fonster)].groupby("kommunkod").paborjade_flerbo.sum()
    return (s / b[Y - 1] * 1000).rename("y")


def utfall_ar(ar: pd.DataFrame, b: pd.DataFrame, Y: int, form: str) -> pd.Series:
    """Färdigställda (flerbostadshus + småhus) per 1 000 inv. och år, Y+1 till Y+2.

    Byggstart inom ett år från beslut och färdigställande inom två år från start
    (8 § förordningen), så stödda projekt blir klara ungefär Y+1 till Y+3."""
    q = ar[ar.ar.between(Y + 1, Y + 2)]
    s = q.groupby("kommunkod")[[f"fardig_{form}_flerbo", f"fardig_{form}_smahus"]] \
        .sum().sum(axis=1)
    return (s / b[Y - 1] * 1000 / 2).rename("y")


def stapla(kv, b, reg, ar_lista, med_region: bool, utfall=None) -> pd.DataFrame:
    kommuner = reg.kommunkod.unique()
    rader = []
    for Y in ar_lista:
        t = Y - 1
        d = pd.DataFrame({
            "kommunkod": kommuner,
            "tillv_5": (b[t] / b[t - 5] - 1).reindex(kommuner).values,
            "folkmangd": b[t].reindex(kommuner).values,
        })
        y = utfall(Y) if utfall else utfall_fonster(kv, b, Y)
        d = d.merge(y, left_on="kommunkod", right_index=True)
        d["Y"] = Y
        if med_region:
            r = reg[reg.beslutsar == Y][["kommunkod", "region"]]
            d = d.merge(r, on="kommunkod")
            d["region2"] = (d.region == 2).astype(int)
        rader.append(d)
    d = pd.concat(rader)
    d = d[d.folkmangd <= STOR].copy()
    d["x"] = (d.tillv_5 - GRANS) * 100
    d["D"] = (d.x >= 0).astype(int)
    return d


def rd(d: pd.DataFrame, h: float, fuzzy: bool = False):
    s = d[d.x.abs() <= h].copy()
    s["Dx"] = s.D * s.x
    ar_dummy = pd.get_dummies(s.Y, prefix="ar", drop_first=True, dtype=float)
    s = pd.concat([s, ar_dummy], axis=1)
    kontroller = " + ".join(["x", "Dx"] + list(ar_dummy.columns))
    grupper = s.kommunkod
    if not fuzzy:
        m = smf.ols(f"y ~ D + {kontroller}", s).fit(
            cov_type="cluster", cov_kwds={"groups": grupper})
        return m.params["D"], m.bse["D"], len(s), s.kommunkod.nunique(), None
    # Fuzzy: faktisk region (spärrmodellen) instrumenteras med regeln
    s["x_reg2"] = s.region2 * s.x
    m = IV2SLS.from_formula(
        f"y ~ 1 + {kontroller} + [region2 ~ D]", s).fit(
        cov_type="clustered", clusters=grupper)
    forsta = smf.ols(f"region2 ~ D + {kontroller}", s).fit(
        cov_type="cluster", cov_kwds={"groups": grupper})
    return (m.params["region2"], m.std_errors["region2"], len(s),
            s.kommunkod.nunique(), (forsta.params["D"], forsta.tvalues["D"] ** 2))


def event_study(kv, ar, reg):
    """Upp till region 2 vid beslut 2018 mot aldrig region 2. Kommun x år."""
    b = befolkning(ar)
    w = reg.pivot(index="kommunkod", columns="beslutsar", values="region")
    pop = reg[reg.beslutsar == 2017].set_index("kommunkod").folkmangd
    smaa = pop[pop <= STOR].index
    behandlade = w[(w[2017] == 3) & (w[2018] == 2)].index.intersection(smaa)
    kontroll = w[(w == 3).all(axis=1)].index.intersection(smaa)
    kv = kv.assign(ar=kv.kvartal.str[:4].astype(int))
    y = kv.groupby(["kommunkod", "ar"]).paborjade_flerbo.sum().reset_index()
    y = y[y.kommunkod.isin(behandlade.union(kontroll)) & y.ar.between(2011, 2022)]
    y["bef"] = [b.loc[k, a - 1] for k, a in zip(y.kommunkod, y.ar)]
    y["y"] = y.paborjade_flerbo / y.bef * 1000
    y["T"] = y.kommunkod.isin(behandlade).astype(int)
    # Beslut mitt i 2018: händelseår 0 = 2018, referens = 2017
    for a in range(2011, 2023):
        if a != 2017:
            y[f"e{a}"] = ((y.ar == a) & (y["T"] == 1)).astype(int)
    termer = " + ".join(f"e{a}" for a in range(2011, 2023) if a != 2017)
    m = smf.ols(f"y ~ {termer} + C(kommunkod) + C(ar)", y).fit(
        cov_type="cluster", cov_kwds={"groups": y.kommunkod})
    est = pd.DataFrame({
        "ar": [a for a in range(2011, 2023)],
        "b": [0.0 if a == 2017 else m.params[f"e{a}"] for a in range(2011, 2023)],
        "se": [0.0 if a == 2017 else m.bse[f"e{a}"] for a in range(2011, 2023)],
    })
    # Sammanfattande DiD: 2018-2022 mot 2011-2017
    y["post"] = (y.ar >= 2018).astype(int)
    did = smf.ols("y ~ T:post + C(kommunkod) + C(ar)", y).fit(
        cov_type="cluster", cov_kwds={"groups": y.kommunkod})
    return est, did.params["T:post"], did.bse["T:post"], len(behandlade), len(kontroll)


def figur(stod, plac, est, sokvag):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.3), dpi=150)
    for d, farg, namn in [(plac, "#7a869a", "placebo 2011–2015"),
                          (stod, "#c2185b", "under stödet 2017–2021")]:
        s = d[d.x.abs() <= 6].copy()
        s["bin"] = np.floor(s.x) + 0.5
        g = s.groupby("bin").agg(y=("y", "mean"), n=("y", "size"))
        axs[0].plot(g.index, g.y, "o", color=farg, label=namn, ms=5)
        for sida in [s.x < 0, s.x >= 0]:
            t = s[sida & (s.x.abs() <= 4)]
            k = np.polyfit(t.x, t.y, 1)
            xs = np.linspace(t.x.min(), t.x.max(), 20)
            axs[0].plot(xs, np.polyval(k, xs), color=farg, lw=2)
    axs[0].axvline(0, color="#333", lw=0.8, ls="--")
    axs[0].set_xlabel("befolkningstillväxt 5 år minus 5 %, procentenheter")
    axs[0].set_ylabel("påbörjade lgh i flerbostadshus\nper 1 000 inv., 12 mån efter beslut")
    axs[0].set_title("Staplad RD: alla beslutsår", fontsize=10, loc="left")
    axs[0].legend(frameon=False, fontsize=8)

    ax = axs[1]
    ax.axhline(0, color="#333", lw=0.8)
    ax.axvline(2017.5, color="#333", lw=0.8, ls="--")
    ax.errorbar(est.ar, est.b, yerr=1.96 * est.se, fmt="o", color="#3b1f5c",
                capsize=3, ms=5)
    ax.set_title("Event study: upp till region 2 vid beslut 2018", fontsize=10, loc="left")
    ax.set_ylabel("skillnad mot aldrig region 2\n(per 1 000 inv., referens 2017)")
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    for a in axs:
        a.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Källa: SCB (BO0101C, BE0101), förordning 2016:881 7 §, egna "
             "beräkningar. Kommuner utanför storstads-FA med < 75 000 inv. "
             "95 %-intervall, klustrade på kommun.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(sokvag)


def binnad_rd(ax, d, farg, namn):
    s = d[d.x.abs() <= 6].copy()
    s["bin"] = np.floor(s.x) + 0.5
    g = s.groupby("bin").y.mean()
    ax.plot(g.index, g.values, "o", color=farg, label=namn, ms=5)
    for sida in [s.x < 0, s.x >= 0]:
        t = s[sida & (s.x.abs() <= 4)]
        k = np.polyfit(t.x, t.y, 1)
        xs = np.linspace(t.x.min(), t.x.max(), 20)
        ax.plot(xs, np.polyval(k, xs), color=farg, lw=2)


def figur_ar(hyr, hyr_p, br, br_p, sokvag):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.3), dpi=150, sharey=True)
    for ax, (s, p), titel in [(axs[0], (hyr, hyr_p), "Hyresrätter"),
                              (axs[1], (br, br_p), "Bostadsrätter (undanträngning?)")]:
        binnad_rd(ax, p, "#7a869a", "placebo, beslutsår 2011–2014")
        binnad_rd(ax, s, "#c2185b", "under stödet, beslutsår 2017–2021")
        ax.axvline(0, color="#333", lw=0.8, ls="--")
        ax.set_title(titel, fontsize=10, loc="left")
        ax.set_xlabel("befolkningstillväxt 5 år minus 5 %, procentenheter")
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("färdigställda lgh per 1 000 inv. och år,\n1–2 år efter beslut")
    axs[0].legend(frameon=False, fontsize=8)
    fig.text(0.01, 0.01, "Källa: SCB (BO0101A, BE0101), förordning 2016:881 7 §, egna "
             "beräkningar. Flerbostadshus och småhus. Kommuner utanför storstads-FA "
             "med < 75 000 inv. Punkter: medel per 1-procentsintervall.",
             fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(sokvag)


def main():
    kv, ar, reg = las()
    b = befolkning(ar)
    reg = reg[reg.folkmangd.notna()]
    stod = stapla(kv, b, reg, range(2017, 2022), med_region=True)
    plac = stapla(kv, b, reg[reg.beslutsar == 2017], range(2011, 2016), med_region=False)

    print("STAPLAD RD (påbörjade flerbostadshus per 1 000 inv., 12 mån efter beslut)")
    print(f"Medelvärde i region 3 nära gränsen (-2..0): "
          f"{stod[stod.x.between(-2, 0)].y.mean():.2f}")
    print(f"{'':28s}{'h':>4s}{'skattning':>11s}{'se':>7s}{'obs':>6s}{'kommuner':>10s}")
    for h in [2, 3, 4, 6]:
        for namn, d, fz in [("ITT under stödet", stod, False),
                            ("Placebo 2011-2015", plac, False),
                            ("Fuzzy (faktisk region)", stod, True)]:
            est, se, n, k, fs = rd(d, h, fz)
            extra = f"   första steg {fs[0]:.2f} (F={fs[1]:.0f})" if fs else ""
            print(f"{namn:28s}{h:4d}{est:11.2f}{se:7.2f}{n:6d}{k:10d}{extra}")

    # Färdigställda per år och upplåtelseform. Placebo Y = 2011-2014 så att
    # utfallsåren (t.o.m. 2016) ligger före de första stödda färdigställandena.
    ars = {}
    for form in ["hyresratt", "bostadsratt"]:
        f = lambda Y, form=form: utfall_ar(ar, b, Y, form)
        ars[form] = (stapla(kv, b, reg, range(2017, 2022), True, f),
                     stapla(kv, b, reg[reg.beslutsar == 2017], range(2011, 2015), False, f))
    print("\nSTAPLAD RD (färdigställda per 1 000 inv. och år, år Y+1 till Y+2)")
    for form, (s, p) in ars.items():
        print(f"{form}: medel i region 3 nära gränsen (-2..0): "
              f"{s[s.x.between(-2, 0)].y.mean():.2f}")
        print(f"{'':28s}{'h':>4s}{'skattning':>11s}{'se':>7s}{'obs':>6s}{'kommuner':>10s}")
        for h in [2, 3, 4, 6]:
            for namn, d, fz in [("ITT under stödet", s, False),
                                ("Placebo 2011-2014", p, False),
                                ("Fuzzy (faktisk region)", s, True)]:
                est, se, n, k, _ = rd(d, h, fz)
                print(f"{namn:28s}{h:4d}{est:11.2f}{se:7.2f}{n:6d}{k:10d}")
    # Difference-in-discontinuities (Grembi m.fl. 2016): hoppet under stödet
    # minus hoppet före. Tar bort en diskontinuitet som fanns oavsett stödet.
    print("\nDIFFERENCE-IN-DISCONTINUITIES (färdigställda, under stödet minus placebo)")
    for form, (s, p) in ars.items():
        d = pd.concat([s.assign(P=1), p.assign(P=0)])
        for h in [3, 4, 6]:
            q = d[d.x.abs() <= h]
            m = smf.ols("y ~ D*x*P + C(Y)", q).fit(
                cov_type="cluster", cov_kwds={"groups": q.kommunkod})
            print(f"{form:12s} h={h}  {m.params['D:P']:6.2f} (se {m.bse['D:P']:.2f})  "
                  f"obs {len(q)}")
    figur_ar(*ars["hyresratt"], *ars["bostadsratt"], DATA / "figur_rd_fardigstallda.png")

    est, did, did_se, nb, nk = event_study(kv, ar, reg)
    print(f"\nEVENT STUDY: {nb} kommuner upp 2018, {nk} aldrig region 2")
    print(est.round(2).to_string(index=False))
    print(f"DiD 2018–2022 mot 2011–2017: {did:.2f} (se {did_se:.2f})")

    figur(stod, plac, est, DATA / "figur_kausal.png")


if __name__ == "__main__":
    main()
