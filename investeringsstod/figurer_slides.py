#!/usr/bin/env python3
"""Charts for the Google Slides deck, in the deck's palette (run after regel.py).

Same data and formulas as the Google Sheet 'Investment support – chart data':
- slide_outcome.png: completed rental flats per 1,000 inhabitants by support region
- slide_cutoff.png: bin means and linear fits within 4 pp on each side of the cutoff
"""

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
BG, INK, MUT = "#FAFAFA", "#1F2328", "#5A6270"
ACC, G1, G2 = "#2F5D8A", "#6B737D", "#B8BFC7"
GRID = "#E3E6EA"

plt.rcParams.update({
    "font.family": "Carlito", "font.size": 13, "axes.facecolor": BG,
    "figure.facecolor": BG, "text.color": INK, "axes.labelcolor": MUT,
    "xtick.color": MUT, "ytick.color": MUT,
})


def stil(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#BFBFBF")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def outcome():
    p = pd.read_csv(DATA / "kommunpanel_ar.csv", dtype={"kommunkod": str})
    p = p[p.ar.between(2005, 2024) & p.folkmangd.notna()]
    g = p.groupby(["ar", "region_fore_2021"]).agg(
        l=("fardig_hyresratt_flerbo", "sum"), f=("folkmangd", "sum")).reset_index()
    g["y"] = g.l / g.f * 1000
    fig, ax = plt.subplots(figsize=(8.43, 3.0), dpi=220)
    namn = {1: "Region 1, 7,100 SEK/m²", 2: "Region 2, 5,800 SEK/m²", 3: "Region 3, 4,800 SEK/m²"}
    for r, farg, lw in [(1, G1, 1.8), (3, G2, 1.8), (2, ACC, 3.0)]:
        d = g[g.region_fore_2021 == r]
        ax.plot(d.ar, d.y, color=farg, lw=lw)
        ax.text(2024.3, d.y.iloc[-1], namn[r], color=farg if r != 3 else MUT,
                fontsize=12, va="center", fontweight="bold" if r == 2 else "normal")
    ax.set_xlim(2005, 2028.6)
    ax.set_ylim(0, 4)
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
    ax.set_xticks(range(2005, 2025, 5))
    stil(ax)
    fig.tight_layout(pad=0.3)
    fig.savefig(UT / "slide_outcome.png")


def cutoff():
    kv, ar, reg = A.las()
    reg = reg[reg.folkmangd.notna()]
    b = A.befolkning(ar)
    f = lambda Y: A.utfall_ar(ar, b, Y, "hyresratt")
    stod = A.stapla(kv, b, reg, range(2017, 2022), True, f)
    plac = A.stapla(kv, b, reg[reg.beslutsar == 2017], range(2011, 2015), False, f)
    fig, ax = plt.subplots(figsize=(9, 2.4), dpi=220)
    ax.axvline(0, color=INK, lw=1, ls=(0, (4, 3)))
    for d, farg in [(plac, G2), (stod, ACC)]:
        s = d[d.x.abs() <= 6].copy()
        s["bin"] = np.floor(s.x) + 0.5
        m = s.groupby("bin").y.mean()
        ax.scatter(m.index, m.values, s=42, color=farg, zorder=3)
        for sida in [(s.x >= -4) & (s.x < 0), (s.x >= 0) & (s.x <= 4)]:
            t = s[sida]
            k = np.polyfit(t.x, t.y, 1)
            xs = np.array([t.x.min(), t.x.max()])
            ax.plot(xs, np.polyval(k, xs), color=farg, lw=2.4, zorder=2)
    ax.set_xlim(-6, 6)
    ax.set_ylim(0, 4)
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
    stil(ax)
    fig.tight_layout(pad=0.3)
    fig.savefig(UT / "slide_cutoff.png")


if __name__ == "__main__":
    UT.mkdir(exist_ok=True)
    outcome()
    cutoff()
