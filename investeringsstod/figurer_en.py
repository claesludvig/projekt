#!/usr/bin/env python3
"""English figures for the 4NA920 flash talk (run after hamta.py and regel.py)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

import analys as A

DATA = Path(__file__).resolve().parent / "data"
UT = DATA / "en"
BG, INK, MUTED = "#F6F4EF", "#1F2340", "#5A6072"
R1, R2, R3 = "#1F2340", "#C2185B", "#8A93A6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 15, "axes.facecolor": BG,
    "figure.facecolor": BG, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
})


def stil(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E2DED5", lw=0.8)
    ax.set_axisbelow(True)


def utfall_over_tid(panel):
    p = panel[(panel.ar >= 2005) & panel.folkmangd.notna()].copy()
    g = p.groupby(["ar", "region_fore_2021"]).agg(
        lgh=("fardig_hyresratt_flerbo", "sum"), bef=("folkmangd", "sum")).reset_index()
    g["y"] = g.lgh / g.bef * 1000
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=160)
    ax.axvspan(2016.5, 2022.5, color="#ECE8DF", zorder=0)
    ax.text(2016.7, 3.75, "support granted\n2017–2022", fontsize=13, va="top", color=MUTED)
    namn = {1: "Region 1 · 7,100 SEK/m²", 2: "Region 2 · 5,800 SEK/m²",
            3: "Region 3 · 4,800 SEK/m²"}
    for r, farg in [(1, R1), (2, R2), (3, R3)]:
        d = g[g.region_fore_2021 == r]
        ax.plot(d.ar, d.y, color=farg, lw=3)
        ax.text(d.ar.iloc[-1] + 0.25, d.y.iloc[-1], namn[r], color=farg, fontsize=13,
                va="center", fontweight="bold")
    ax.set_xlim(2005, 2029.5)
    ax.set_ylim(0, 3.9)
    ax.set_ylabel("completed rental flats per 1,000 inhabitants")
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5))
    stil(ax)
    fig.tight_layout()
    fig.savefig(UT / "outcome_by_region.png")


def rd_figur(kv, ar, reg):
    b = A.befolkning(ar)
    f = lambda Y: A.utfall_ar(ar, b, Y, "hyresratt")
    stod = A.stapla(kv, b, reg, range(2017, 2022), True, f)
    plac = A.stapla(kv, b, reg[reg.beslutsar == 2017], range(2011, 2015), False, f)
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=160)
    for d, farg, namn in [(plac, R3, "Before support (decision years 2011–2014)"),
                          (stod, R2, "During support (decision years 2017–2021)")]:
        s = d[d.x.abs() <= 6].copy()
        s["bin"] = np.floor(s.x) + 0.5
        g = s.groupby("bin").y.mean()
        ax.plot(g.index, g.values, "o", color=farg, ms=9, label=namn)
        for sida in [s.x < 0, s.x >= 0]:
            t = s[sida & (s.x.abs() <= 4)]
            k = np.polyfit(t.x, t.y, 1)
            xs = np.linspace(t.x.min(), t.x.max(), 20)
            ax.plot(xs, np.polyval(k, xs), color=farg, lw=3)
    ax.axvline(0, color=INK, lw=1.2, ls="--")
    ax.text(-0.2, 0.15, "Region 3 ←", ha="right", fontsize=13, color=MUTED)
    ax.text(0.2, 0.15, "→ Region 2", ha="left", fontsize=13, color=MUTED)
    ax.set_ylim(0, 3.9)
    ax.set_xlabel("5-year population growth minus 5%, percentage points")
    ax.set_ylabel("completed rental flats per 1,000 inh.\nper year, 1–2 years after decision")
    ax.legend(frameon=False, fontsize=13, loc="upper left")
    stil(ax)
    fig.tight_layout()
    fig.savefig(UT / "rd_completions.png")


def main():
    UT.mkdir(exist_ok=True)
    kv, ar, reg = A.las()
    reg = reg[reg.folkmangd.notna()]
    utfall_over_tid(pd.read_csv(DATA / "kommunpanel_ar.csv", dtype={"kommunkod": str}))
    rd_figur(kv, ar, reg)


if __name__ == "__main__":
    main()
