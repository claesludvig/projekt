"""Analys: investeringsstödets nivå (5 800 vs 4 800 kr/m2) och hyresbyggande vid 5 %-gränsen.

Kör: python3 analys.py  -> output/resultat.md, output/*.png

Urval (7 § SFS 2016:881): kommuner utanför Stockholms, Göteborgs och Malmös FA-regioner med högst 75 000
invånare 2015-2020. Där avgör befolkningstillväxten ensam om kommunen hamnar i region 2 eller 3.

Spec 1 (som i seminariebilderna): panel kommun x beslutsår, x = 5-årig tillväxt år d-1 minus 5,
  utfall = färdigställda hyresrätter per 1 000 inv, snitt år d+1..d+2. Före = d 2011-2014, under = d 2017-2021.
  Diff-in-disc med fullt interagerade linjära trender, standardfel klustrade på kommun.
Spec 2 (skarp tilldelning): tvärsnitt. Tilldelningen före maj 2021 var låst (bara uppflyttningar), så
  M = max 5-årig tillväxt 2015-2018 minus 5 avgör region 2 för beslut 2017-2021 (188 av 190 rätt).
  Utfall: ΔY = snitt per år och 1 000 inv 2018-2025 minus samma 2009-2016. RD på ΔY = diff-in-disc.
"""
import pathlib, warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rdrobust import rdrobust
from rddensity import rddensity

warnings.filterwarnings("ignore")
ROT = pathlib.Path(__file__).parent
D, UT = ROT / "data", ROT / "output"
UT.mkdir(exist_ok=True)
rapport = []
def skriv(s=""):
    print(s); rapport.append(s)

# ------------------------------------------------------------------ data
P = pd.read_csv(D / "panel_kommun_ar.csv", dtype={"kommunkod": str})
REG = pd.read_csv(D / "boverket_region_juni2021.csv", dtype={"kommunkod": str})
FLY = pd.read_csv(D / "boverket_flyttade_2021.csv", dtype={"kommunkod": str})
Q = pd.read_csv(D / "kvartal_kommun.csv", dtype={"kommunkod": str})
K = P.drop_duplicates("kommunkod").set_index("kommunkod")[["kommun", "fa15_namn"]]
pop = P.pivot(index="kommunkod", columns="ar", values="folkmangd")
g5 = P.pivot(index="kommunkod", columns="ar", values="tillv_5ar_pct")
hyr = P.pivot(index="kommunkod", columns="ar", values="fard_hyr_tot")
tot = P.assign(t=P[[c for c in P.columns if c.startswith("fard_") and c != "fard_hyr_tot"]].sum(axis=1)) \
       .pivot(index="kommunkod", columns="ar", values="t")
br = P.assign(t=P.fard_br_fb + P.fard_br_sm).pivot(index="kommunkod", columns="ar", values="t")
Q["ar"] = Q.kvartal.str[:4].astype(int)
start = Q.groupby(["kommunkod", "ar"]).paborjade.sum().unstack()

urval = K.index[~K.fa15_namn.isin(["Stockholm", "Göteborg", "Malmö-Lund"])]
urval = [k for k in urval if pop.loc[k, 2015:2020].max() <= 75000]
# region 2 före maj 2021 = lista juni 2021 + de 23 nedflyttade, utan Mjölby (Avesta nedflyttad)
post2 = set(REG[REG.stodregion == 2].kommunkod) - {"0586", "2084"}
pre2 = (post2 | set(FLY[FLY.flytt == "ner 2->3"].kommunkod) | {"2084"}) - {"0586"}

skriv("# Investeringsstödet och hyresbyggande vid 5 %-gränsen: resultat")
skriv(f"\nKört {pd.Timestamp.now():%Y-%m-%d %H:%M}. Urval: {len(urval)} kommuner (7 § SFS 2016:881).")

# ------------------------------------------------------------------ hjälpfunktioner
def rd_ols(df, y, x="x", h=4, poly=1, kern="uni", cluster=None, extra=""):
    d = df[(df[x].abs() <= h) & df[y].notna()].copy()
    d["A"] = (d[x] >= 0).astype(int)
    w = np.ones(len(d)) if kern == "uni" else np.clip(1 - d[x].abs() / h, 0, None)
    terms = " + ".join([f"I({x}**{p}) + A:I({x}**{p})" for p in range(1, poly + 1)])
    f = f"{y} ~ A + {terms}{extra}"
    m = smf.wls(f, d, weights=w)
    r = m.fit(cov_type="cluster", cov_kwds={"groups": d[cluster]}) if cluster else m.fit(cov_type="HC1")
    return r.params["A"], r.bse["A"], int(len(d)), r

def fmt(b, s, n=None):
    stj = "***" if abs(b / s) > 2.58 else "**" if abs(b / s) > 1.96 else "*" if abs(b / s) > 1.645 else ""
    return f"{b:+.2f}{stj} ({s:.2f})" + (f", n={n}" if n is not None else "")

# ================================================================== SPEC 1
skriv("\n## Spec 1: panel per beslutsår (seminariebildernas specifikation, rättat urval)")
rows = []
for d in list(range(2011, 2015)) + list(range(2017, 2022)):
    for k in urval:
        p0 = pop.loc[k, d - 1]
        y = hyr.loc[k, [d + 1, d + 2]].mean() / p0 * 1000
        rows.append(dict(kommunkod=k, d=d, x=g5.loc[k, d - 1] - 5, y=y, post=int(d >= 2017),
                         region2=int(k in pre2) if d >= 2017 else np.nan))
S1 = pd.DataFrame(rows)
S1["A"] = (S1.x >= 0).astype(int)
for h in (2, 4, 6):
    d = S1[S1.x.abs() <= h]
    r = smf.ols("y ~ A*x*post + C(d)", d).fit(cov_type="cluster", cov_kwds={"groups": d.kommunkod})
    pre = r.params["A"]; dur = r.params["A"] + r.params["A:post"]
    V = r.cov_params(); se_dur = np.sqrt(V.loc["A", "A"] + V.loc["A:post", "A:post"] + 2 * V.loc["A", "A:post"])
    skriv(f"- ±{h} pp: hopp före {fmt(pre, r.bse['A'])}, under {fmt(dur, se_dur)}, "
          f"**skillnad {fmt(r.params['A:post'], r.bse['A:post'])}**, n={len(d)} kommun-år")
skriv("\nFörsta steget under stödet (andel i region 2 enligt faktisk lista, ±4 pp):")
d = S1[(S1.post == 1) & (S1.x.abs() <= 4)]
fs = smf.ols("region2 ~ A*x + C(d)", d).fit(cov_type="cluster", cov_kwds={"groups": d.kommunkod})
skriv(f"- hopp i sannolikheten att ligga i region 2: {fmt(fs.params['A'], fs.bse['A'])}. "
      "Låsningen gör årsvis tillväxt till en svag och flummig tilldelningsvariabel; därav spec 2.")

skriv("\nÅr för år (hopp vid gränsen, ±4 pp, linjärt, robusta s.e.):")
arvis1 = []
for dd in sorted(S1.d.unique()):
    b, s, n, _ = rd_ols(S1[S1.d == dd], "y", h=4)
    arvis1.append((dd, b, s)); skriv(f"- {dd}: {fmt(b, s, n)}")

# ================================================================== SPEC 2
skriv("\n## Spec 2: skarp tilldelning (låst regel), tvärsnitt, diff-in-disc via ΔY")
def snitt(tab, a0, a1, pa):
    return tab.loc[urval, a0:a1].mean(axis=1) / pop.loc[urval, pa] * 1000
C = pd.DataFrame(index=urval)
C["kommun"] = K.kommun
C["M"] = g5.loc[urval, 2015:2018].max(axis=1) - 5
C["M_alt"] = g5.loc[urval, 2016:2018].max(axis=1) - 5
C["region2"] = [int(k in pre2) for k in urval]
C["y_pre"], C["y_post"] = snitt(hyr, 2009, 2016, 2008), snitt(hyr, 2018, 2025, 2017)
C["dy"] = C.y_post - C.y_pre
C["dy_tot"] = snitt(tot, 2018, 2025, 2017) - snitt(tot, 2009, 2016, 2008)
C["dy_br"] = snitt(br, 2018, 2025, 2017) - snitt(br, 2009, 2016, 2008)
C["dy_start"] = snitt(start, 2017, 2022, 2016) - snitt(start, 2009, 2014, 2008)
C["dy_snav"] = snitt(hyr, 2018, 2022, 2017) - snitt(hyr, 2009, 2016, 2008)
# förbestämda kovariater
C["log_pop2014"] = np.log(pop.loc[urval, 2014])
C["hyr_0508"] = snitt(hyr, 2005, 2008, 2004)
C["tot_0508"] = snitt(tot, 2005, 2008, 2004)
C["tillv_0510"] = (pop.loc[urval, 2010] / pop.loc[urval, 2005] - 1) * 100
C["A"] = (C.M >= 0).astype(int)
skriv(f"Tilldelning: M ≥ 0 förutsäger region 2 för {(C.A == C.region2).sum()} av {len(C)} kommuner "
      f"(avvikare: {', '.join(C.kommun[C.A != C.region2])}).")
skriv(f"Kommuner inom ±2/±4/±6 pp: {(C.M.abs()<=2).sum()} / {(C.M.abs()<=4).sum()} / {(C.M.abs()<=6).sum()}.")
skriv(f"Medel ΔY (hyresrätter/1 000 inv/år) inom ±4 pp: {C.loc[C.M.abs()<=4, 'dy'].mean():.2f}; "
      f"y_pre {C.loc[C.M.abs()<=4, 'y_pre'].mean():.2f}, y_post {C.loc[C.M.abs()<=4, 'y_post'].mean():.2f}.")

skriv("\n### Huvudresultat och känslighet (ITT, hopp i ΔY vid M = 0, robusta s.e.)")
skriv("| Specifikation | Hopp i ΔY | Hopp i y_post | Hopp i y_pre |")
skriv("|---|---|---|---|")
huvud = {}
for h in (2, 4, 6, 8):
    for poly in (1, 2):
        for kern in ("uni", "tri"):
            if poly == 2 and h < 4: continue
            res = [rd_ols(C, v, x="M", h=h, poly=poly, kern=kern) for v in ("dy", "y_post", "y_pre")]
            huvud[(h, poly, kern)] = res[0]
            skriv(f"| ±{h} pp, grad {poly}, {'likformig' if kern=='uni' else 'triangulär'} | "
                  + " | ".join(fmt(b, s, n if i == 0 else None) for i, (b, s, n, _) in enumerate(res)) + " |")
rr = rdrobust(C.dy.values, C.M.values, c=0)
b_c, se_c = rr.coef.iloc[0, 0], rr.se.iloc[0, 0]
b_rb, se_rb, p_rb = rr.coef.iloc[1, 0], rr.se.iloc[2, 0], rr.pv.iloc[2, 0]
skriv(f"\nrdrobust (CCT, MSE-optimal bandbredd h={rr.bws.iloc[0,0]:.2f} pp, triangulär): "
      f"konventionell {fmt(b_c, se_c)}, robust bias-korrigerad {b_rb:+.2f} (s.e. {se_rb:.2f}, p={p_rb:.2f}), "
      f"n={int(rr.N_h[0])}+{int(rr.N_h[1])}.")
b4, s4, n4, _ = huvud[(4, 1, "uni")]
mde = 2.8 * s4
skriv(f"Minsta upptäckbara effekt (80 % styrka, 5 % nivå) i huvudspecifikationen: {mde:.2f} "
      f"= {mde / C.loc[C.M.abs()<=4, 'y_post'].mean():.0%} av y_post. 95 %-intervall: "
      f"[{b4 - 1.96*s4:+.2f}, {b4 + 1.96*s4:+.2f}].")

skriv("\n### Andra utfall (±4 pp, linjärt, likformig kärna)")
for v, t in [("dy_tot", "alla färdigställda (undanträngning?)"), ("dy_br", "bostadsrätter (undanträngning?)"),
             ("dy_start", "påbörjade, alla upplåtelseformer, 2017-22 vs 2009-14"),
             ("dy_snav", "hyresrätter, smalare fönster 2018-22 (före nya regionlistan)")]:
    b, s, n, _ = rd_ols(C, v, x="M", h=4); skriv(f"- {t}: {fmt(b, s, n)}")
b, s, n, _ = rd_ols(C.assign(M=C.M_alt), "dy", x="M", h=4)
skriv(f"- tilldelningsvariabel max 2016-2018 i stället för 2015-2018: {fmt(b, s, n)}")
b, s, n, _ = rd_ols(C[~C.kommun.isin(["Essunga", "Mellerud", "Mjölby", "Avesta"])], "dy", x="M", h=4)
skriv(f"- utan Essunga, Mellerud, Mjölby, Avesta: {fmt(b, s, n)}")
# fuzzy: skala med första steget
fs_b, fs_s, _, _ = rd_ols(C, "region2", x="M", h=4)
skriv(f"- första steget (region 2): {fmt(fs_b, fs_s)}; fuzzy-skattning ≈ ITT / {fs_b:.2f} = {b4/fs_b:+.2f}")

skriv("\n### Placebogränser (ΔY, ±2 pp på samma sida om den riktiga gränsen, linjärt)")
for c in (-3, -2, 2, 3):
    sub = C[(C.M < 0) if c < 0 else (C.M >= 0)].assign(M=lambda z: z.M - c)
    b, s, n, _ = rd_ols(sub, "dy", x="M", h=2)
    skriv(f"- gräns vid {5 + c} %: {fmt(b, s, n)}")

skriv("\n### Kovariatbalans (förbestämda, ±4 pp, linjärt)")
for v, t in [("log_pop2014", "log folkmängd 2014"), ("hyr_0508", "hyresrätter/1 000 inv 2005-08"),
             ("tot_0508", "alla färdigställda/1 000 inv 2005-08"), ("tillv_0510", "befolkningstillväxt 2005-10, %"),
             ("y_pre", "hyresrätter/1 000 inv 2009-16 (= hoppet före)")]:
    b, s, n, _ = rd_ols(C, v, x="M", h=4); skriv(f"- {t}: {fmt(b, s, n)}")

skriv("\n### Täthet i tilldelningsvariabeln")
try:
    dens = rddensity(X=C.M.values, c=0)
    skriv(f"- rddensity (Cattaneo, Jansson & Ma), jackknife: t = {dens.test['t_jk']:.2f}, p = {dens.test['p_jk']:.2f}")
except Exception as e:
    skriv(f"- rddensity misslyckades ({e})")
skriv(f"- antal inom ±1 pp: {((C.M>=-1)&(C.M<0)).sum()} under, {((C.M>=0)&(C.M<=1)).sum()} över")

skriv("\n### Hoppet år för år med fast tilldelningsvariabel (hyresrätter/1 000 inv, ±4 pp)")
arvis2 = []
for a in range(2005, 2026):
    C["_y"] = hyr.loc[urval, a] / pop.loc[urval, a - 1] * 1000
    b, s, n, _ = rd_ols(C, "_y", x="M", h=4); arvis2.append((a, b, s))
skriv("| År | Hopp | s.e. |\n|---|---|---|\n" + "\n".join(f"| {a} | {b:+.2f} | {s:.2f} |" for a, b, s in arvis2))
pre_hopp = [b for a, b, s in arvis2 if 2009 <= a <= 2016]
skriv(f"\nSpridning i hoppet 2009-2016: min {min(pre_hopp):+.2f}, max {max(pre_hopp):+.2f}. "
      "Diff-in-disc förutsätter att hoppet före stödet är konstant.")

# ------------------------------------------------------------------ figurer
fig, ax = plt.subplots(figsize=(8, 4.5))
a_, b_, s_ = zip(*arvis2)
ax.axvspan(2017.5, 2025.5, color="#e8e4f0", zorder=0, label="färdigställanden från stödåren")
ax.errorbar(a_, b_, yerr=1.96 * np.array(s_), fmt="o", color="#3b2a6b", capsize=3)
ax.axhline(0, color="grey", lw=0.8)
ax.set_title("Hopp vid 5 %-gränsen i färdigställda hyresrätter per 1 000 inv, år för år")
ax.set_ylabel("hopp (95 % KI)"); ax.legend(loc="upper left", frameon=False)
fig.tight_layout(); fig.savefig(UT / "hopp_ar_for_ar.png", dpi=200)

fig, axs = plt.subplots(1, 3, figsize=(13, 4), sharex=True)
for ax, v, t in zip(axs, ("y_pre", "y_post", "dy"), ("Före: 2009-2016", "Under: 2018-2025", "Skillnad (ΔY)")):
    d = C[C.M.abs() <= 6]
    bins = np.arange(-6, 6.01, 1)
    d = d.assign(bin=pd.cut(d.M, bins, include_lowest=True))
    m = d.groupby("bin", observed=True).agg(x=("M", "mean"), y=(v, "mean"))
    ax.scatter(m.x, m.y, color="#3b2a6b")
    for sida in (d.M < 0, d.M >= 0):
        z = d[sida & (d.M.abs() <= 4)]
        k = np.polyfit(z.M, z[v], 1); xs = np.linspace(z.M.min(), z.M.max(), 20)
        ax.plot(xs, np.polyval(k, xs), color="#c2185b")
    ax.axvline(0, color="grey", ls="--"); ax.set_title(t); ax.set_xlabel("max 5-årig tillväxt 2015-18 minus 5, pp")
axs[0].set_ylabel("hyresrätter per 1 000 inv och år")
fig.tight_layout(); fig.savefig(UT / "rd_fore_under.png", dpi=200)

fig, ax = plt.subplots(figsize=(6, 3.5))
ax.hist(C.M, bins=np.arange(np.floor(C.M.min()), np.ceil(C.M.max()) + 1, 1), color="#3b2a6b")
ax.axvline(0, color="#c2185b"); ax.set_title("Fördelning av tilldelningsvariabeln"); ax.set_xlabel("pp")
fig.tight_layout(); fig.savefig(UT / "tathet.png", dpi=200)

(UT / "resultat.md").write_text("\n".join(rapport) + "\n\n![](hopp_ar_for_ar.png)\n![](rd_fore_under.png)\n"
                                "![](tathet.png)\n", encoding="utf-8")
C.drop(columns="_y").to_csv(UT / "tvarsnitt_spec2.csv", index_label="kommunkod")
S1.to_csv(UT / "panel_spec1.csv", index=False)

# ================================================================== DYNAMIK OCH UNDANTRÄNGNING
skriv("\n## Dynamik och undanträngning (spec 2, fast tilldelningsvariabel, ±4 pp, linjärt)")
ag = P.assign(t=P.fard_ag_fb + P.fard_ag_sm).pivot(index="kommunkod", columns="ar", values="t")
ovr = br.add(ag)  # bostadsrätt + äganderätt
serier = {"hyresrätter": hyr, "bostadsrätter och äganderätter": ovr, "alla färdigställda": tot}
dyn = {}
for namn, tab in serier.items():
    rad = []
    for a in range(2005, 2026):
        C["_y"] = tab.loc[urval, a] / pop.loc[urval, a - 1] * 1000
        b, s, n, _ = rd_ols(C, "_y", x="M", h=4); rad.append((a, b, s))
    dyn[namn] = rad
# påbörjade (alla upplåtelseformer) år för år
rad = []
for a in range(2006, 2026):
    C["_y"] = start.loc[urval, a] / pop.loc[urval, a - 1] * 1000
    b, s, n, _ = rd_ols(C, "_y", x="M", h=4); rad.append((a, b, s))
dyn["påbörjade, alla"] = rad
skriv("| År | Hyresrätter | Bostadsrätter + äganderätter | Alla färdigställda | Påbörjade, alla |\n|---|---|---|---|---|")
pab = {a: (b, s) for a, b, s in dyn["påbörjade, alla"]}
for i, a in enumerate(range(2005, 2026)):
    cells = [f"{dyn[k][i][1]:+.2f} ({dyn[k][i][2]:.2f})" for k in serier]
    p_ = f"{pab[a][0]:+.2f} ({pab[a][1]:.2f})" if a in pab else ""
    skriv(f"| {a} | " + " | ".join(cells) + f" | {p_} |")

# Perioder: före, under stödet, efter (färdigställanden 2023-25 = sista stödprojekten + tid efter)
skriv("\nPeriodsnitt (hopp i snitt per år, ΔY mot 2009-2016):")
for namn, tab in serier.items():
    for (a0, a1, t) in [(2018, 2022, "2018-22"), (2023, 2025, "2023-25")]:
        C["_y"] = snitt(tab, a0, a1, a0 - 1) - snitt(tab, 2009, 2016, 2008)
        b, s, n, _ = rd_ols(C, "_y", x="M", h=4)
        skriv(f"- {namn}, {t}: {fmt(b, s)}")
# kumulativt tillskott 2018-2025 per 1 000 inv
for namn, tab in serier.items():
    C["_y"] = (tab.loc[urval, 2018:2025].sum(axis=1) / pop.loc[urval, 2017]
               - tab.loc[urval, 2009:2016].sum(axis=1) / pop.loc[urval, 2008]) * 1000
    b, s, n, _ = rd_ols(C, "_y", x="M", h=4)
    skriv(f"- kumulativt 2018-25 minus 2009-16, {namn}: {fmt(b, s)} bostäder per 1 000 inv")

fig, axs = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
for ax, (namn, rad) in zip(axs, list(dyn.items())[:3]):
    a_, b_, s_ = zip(*rad)
    ax.axvspan(2017.5, 2022.5, color="#e8e4f0", zorder=0)
    ax.errorbar(a_, b_, yerr=1.96 * np.array(s_), fmt="o", color="#3b2a6b", capsize=2, ms=4)
    ax.axhline(0, color="grey", lw=0.8); ax.set_title(namn); ax.set_xticks(range(2005, 2026, 5))
axs[0].set_ylabel("hopp vid gränsen, bostäder per 1 000 inv (95 % KI)")
fig.suptitle("Färdigställda bostäder: hopp vid 5 %-gränsen år för år (skuggat: färdigställanden från stödbeslut 2017-21)")
fig.tight_layout(); fig.savefig(UT / "dynamik_upplatelseform.png", dpi=200)
(UT / "resultat.md").write_text("\n".join(rapport) + "\n\n![](hopp_ar_for_ar.png)\n![](rd_fore_under.png)\n"
                                "![](tathet.png)\n![](dynamik_upplatelseform.png)\n", encoding="utf-8")
