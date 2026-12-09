"""Figurer på engelska i presentationens stil (kör efter analys.py)."""
import pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
R = pathlib.Path(__file__).parent; UT = R / "output"
ACC, INK, MUT, BAND = "#2F5D8A", "#1F2328", "#5A6270", "#E8EEF4"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.edgecolor": "#C5CCD4",
                     "axes.spines.top": False, "axes.spines.right": False, "text.color": INK,
                     "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})
C = pd.read_csv(UT / "tvarsnitt_spec2.csv", dtype={"kommunkod": str})
P = pd.read_csv(R / "data/panel_kommun_ar.csv", dtype={"kommunkod": str}).set_index(["kommunkod", "ar"])

def jump(y, x, h=4):
    d = pd.DataFrame({"y": y, "x": x}).dropna(); d = d[d.x.abs() <= h]; d["A"] = (d.x >= 0).astype(int)
    r = smf.ols("y ~ A + x + A:x", d).fit(cov_type="HC1"); return r.params["A"], r.bse["A"]

# 1. RD before / during / difference
fig, axs = plt.subplots(1, 3, figsize=(12, 3.9))
for ax, v, t in zip(axs, ("y_pre", "y_post", "dy"), ("Before: 2009–2016", "During: 2018–2025", "Difference")):
    d = C[C.M.abs() <= 6].copy(); d["bin"] = pd.cut(d.M, np.arange(-6, 6.01, 1), include_lowest=True)
    m = d.groupby("bin", observed=True).agg(x=("M", "mean"), y=(v, "mean"))
    ax.scatter(m.x, m.y, color=MUT, s=30, zorder=3)
    for side in (d.M < 0, d.M >= 0):
        z = d[side & (d.M.abs() <= 4)]; k = np.polyfit(z.M, z[v], 1); xs = np.linspace(z.M.min(), z.M.max(), 20)
        ax.plot(xs, np.polyval(k, xs), color=ACC, lw=2.5)
    b, s = jump(C[v], C.M)
    ax.axvline(0, color="#9AA3AD", ls="--", lw=1); ax.set_title(t, loc="left", fontsize=13, fontweight="bold")
    ax.text(0.03, 0.95, f"jump {b:+.2f} (s.e. {s:.2f})", transform=ax.transAxes, va="top", color=ACC, fontsize=11)
    ax.set_xlabel("max 5-year growth 2015–18 minus 5, pp"); ax.set_xticks(range(-6, 7, 2))
axs[0].set_ylabel("rental flats per 1,000 inh. per year")
fig.tight_layout(); fig.savefig(UT / "slide_rd.png", dpi=150)

# 2. year-by-year jumps by tenure
pop = P.folkmangd.unstack()
tab = {"Rental": P.fard_hyr_tot.unstack(),
       "Tenant-owned and owner-occupied": (P.fard_br_fb + P.fard_br_sm + P.fard_ag_fb + P.fard_ag_sm).unstack()}
urv = C.kommunkod.tolist(); M = C.set_index("kommunkod").M
fig, axs = plt.subplots(1, 2, figsize=(12, 3.9), sharey=True)
for ax, (namn, t) in zip(axs, tab.items()):
    res = [(a, *jump(t.loc[urv, a] / pop.loc[urv, a - 1] * 1000, M)) for a in range(2005, 2026)]
    a_, b_, s_ = zip(*res)
    ax.axvspan(2017.5, 2022.5, color=BAND, zorder=0)
    ax.text(2020, 3.1, "completions from\n2017–21 grants", ha="center", va="top", color=MUT, fontsize=10)
    ax.errorbar(a_, b_, yerr=1.96 * np.array(s_), fmt="o", color=ACC, ecolor="#9FB3C8", capsize=0, ms=5)
    ax.axhline(0, color="#9AA3AD", lw=1); ax.set_xticks(range(2005, 2026, 5))
    ax.set_title(namn, loc="left", fontsize=13, fontweight="bold"); ax.set_ylim(-3.3, 3.3)
axs[0].set_ylabel("jump at cutoff, flats per 1,000 inh.\n(95% CI)")
fig.tight_layout(); fig.savefig(UT / "slide_dynamik.png", dpi=150)
print("ok")
