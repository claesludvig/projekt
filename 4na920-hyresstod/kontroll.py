"""Kontroller inför slutseminariet: håller datan, och går designen att genomföra?

Kör: python3 kontroll.py   (efter hamta_scb.py och bygg_*.py)
Del A = dataintegritet. Del B = genomförbarhet för RD vid 5 %-gränsen.
Del B skattar inga effekter: den kontrollerar bara att underlaget räcker.
"""
import json, pathlib, urllib.request
import numpy as np
import pandas as pd

D = pathlib.Path(__file__).parent / "data"
P = pd.read_csv(D / "panel_kommun_ar.csv", dtype={"kommunkod": str, "fa15_kod": str})
Q = pd.read_csv(D / "kvartal_kommun.csv", dtype={"kommunkod": str})
REG = pd.read_csv(D / "boverket_region_juni2021.csv", dtype={"kommunkod": str})
FLY = pd.read_csv(D / "boverket_flyttade_2021.csv", dtype={"kommunkod": str})
LAN = pd.read_csv(D / "boverket_bidrag_lan.csv")
AR = pd.read_csv(D / "boverket_bidrag_ar.csv")
fel = []


def ok(villkor, text):
    print(("  OK   " if villkor else "  FEL  ") + text)
    if not villkor:
        fel.append(text)


print("\n=== A. DATAINTEGRITET ===")
ok(P.kommunkod.nunique() == 290, f"290 kommuner i panelen ({P.kommunkod.nunique()})")
ok(not P.duplicated(["kommunkod", "ar"]).any(), "inga dubbletter kommun x år")
ok(set(P.kommunkod) == set(REG.kommunkod), "samma kommuner i panel och Boverkets regionlista")

sen = P[P.ar >= 2005]
ok(sen.folkmangd.notna().all() if (sen.ar <= 2024).all() else sen[sen.ar <= 2024].folkmangd.notna().all(),
   "folkmängd finns för alla kommuner 2005-2024")
fk = [c for c in P.columns if c.startswith("fard_") and c != "fard_hyr_tot"]
ok(P.loc[P.ar >= 2000, fk].notna().all().all(), "färdigställda finns för alla kommuner 2000-2025")
ok((P[fk].fillna(0) >= 0).all().all(), "inga negativa färdigställanden")
ok((P.fard_hyr_tot.fillna(0) == P.fard_hyr_fb.fillna(0) + P.fard_hyr_sm.fillna(0)).all(),
   "fard_hyr_tot = flerbostadshus + småhus")

# Tillväxt: hoppar någon kommun orimligt (kommundelning e.d.)?
P = P.sort_values(["kommunkod", "ar"])
P["tillv_1ar"] = P.groupby("kommunkod").folkmangd.pct_change() * 100
hopp = P[(P.ar >= 2005) & (P.tillv_1ar.abs() > 8)]
ok(hopp.empty, f"ingen ettårig befolkningsförändring över 8 % efter 2005 ({len(hopp)} fall)")

# Jämför kommunsummor med rikstotal direkt från SCB
try:
    body = json.dumps({"query": [
        {"code": "Region", "selection": {"filter": "item", "values": ["00"]}},
        {"code": "Upplatelseform", "selection": {"filter": "item", "values": ["1"]}},
        {"code": "ContentsCode", "selection": {"filter": "item", "values": ["0000005O"]}}],
        "response": {"format": "json"}}).encode()
    req = urllib.request.Request("https://api.scb.se/OV0104/v1/doris/sv/ssd/BO/BO0101/BO0101A/LghReHtypUfAr",
                                 data=body, headers={"Content-Type": "application/json"})
    rik = {}
    for r in json.load(urllib.request.urlopen(req, timeout=60))["data"]:
        rik[int(r["key"][-1])] = rik.get(int(r["key"][-1]), 0) + int(r["values"][0])
    summa = P.groupby("ar").fard_hyr_tot.sum()
    avv = {a: int(summa[a] - rik[a]) for a in rik if a in summa and summa[a] != rik[a]}
    ok(not avv, f"kommunsumma hyresrätter = riket varje år 1991-2025 (avvikelser: {avv or 'inga'})")
except Exception as e:
    print(f"  --   rikstotal kunde inte hämtas ({e})")

# Kvartal (preliminära) mot år (slutliga)
Q["ar"] = Q.kvartal.str[:4].astype(int)
qa = Q.groupby(["kommunkod", "ar"]).fardigstallda.sum().rename("kv")
ya = P.set_index(["kommunkod", "ar"])[fk].sum(axis=1).rename("ar_tot")
m = pd.concat([qa, ya], axis=1).dropna().query("2010 <= ar <= 2024")
r = np.corrcoef(m.kv, m.ar_tot)[0, 1]
rel = (m.kv.sum() - m.ar_tot.sum()) / m.ar_tot.sum() * 100
ok(r > 0.95, f"kvartalsdata summerad till år följer årsdatan (korr {r:.3f}, nivåskillnad {rel:+.1f} %)")

# Boverket
ok(LAN.beviljat_kr.sum() // 1000 - AR.beviljat_tkr.sum() in (-1, 0, 1),
   f"länssumma = årssumma beviljat ({LAN.beviljat_kr.sum()/1e9:.2f} mdkr)")
ok(len(FLY) == 24 and (FLY.flytt == "ner 2->3").sum() == 23, "24 kommuner i beslutet maj 2021 (23 ner, 1 upp)")
dubb = REG[REG.duplicated("kommunkod", keep=False)].kommun.unique().tolist()
print(f"  OBS  dubbelregistrerade i Boverkets lista: {dubb}")

print("\n=== B. GENOMFÖRBARHET ===")
# Urval där tillväxtregeln avgör: ej region 1, ej Göteborgs/Malmös FA, <= 75 000 inv
fa_namn = P.drop_duplicates("kommunkod").set_index("kommunkod").fa15_namn
reg1 = set(REG[REG.stodregion == 1].kommunkod)
# 7 § 1-4 SFS 2016:881: hela Stockholms, Göteborgs och Malmös FA-regioner ligger utanför tillväxtregeln
storstad = set(fa_namn[fa_namn.isin(["Stockholm", "Göteborg", "Malmö-Lund"])].index)
pop20 = P[P.ar == 2020].set_index("kommunkod").folkmangd
stor = set(pop20[pop20 > 75000].index)
urval = sorted(set(P.kommunkod) - reg1 - storstad - stor)
print(f"  Urval där tillväxtregeln avgör: {len(urval)} kommuner "
      f"(region 1: {len(reg1)}, övriga i Sthlm/Gbg/Malmö FA: {len(storstad - reg1)}, "
      f">75 000 inv 2020: {len(stor - reg1 - storstad)})")

# B1. Regeln: vilken definition återskapar Boverkets beslut maj 2021 (data 31 dec 2020)?
post = REG.drop_duplicates("kommunkod", keep=False).set_index("kommunkod").stodregion
g = P[P.ar == 2020].set_index("kommunkod")
def regel(df, typ):
    if typ == "5 år": return df.tillv_5ar_pct >= 5
    if typ == "max 3-5 år": return df[["tillv_3ar_pct", "tillv_4ar_pct", "tillv_5ar_pct"]].max(axis=1) >= 5
    if typ == "3 år": return df.tillv_3ar_pct >= 5
print("  B1. Återskapa beslutet maj 2021 (befolkning 31/12 2020), kommuner i urvalet:")
for typ in ("5 år", "3 år", "max 3-5 år"):
    pred = regel(g.loc[urval], typ).map({True: 2, False: 3})
    jf = pd.concat([pred.rename("pred"), post.rename("bov")], axis=1).dropna()
    miss = jf[jf.pred != jf.bov].index
    namn = P.drop_duplicates("kommunkod").set_index("kommunkod").kommun
    print(f"       {typ:11s}: {int((jf.pred == jf.bov).sum())} av {len(jf)} rätt; fel: "
          + ", ".join(f"{namn[k]} ({g.tillv_3ar_pct[k]:.1f}/{g.tillv_4ar_pct[k]:.1f}/{g.tillv_5ar_pct[k]:.1f})"
                      for k in miss))

# B2. Antal kommuner nära gränsen per beslutsår (befolkningsår t-1)
print("  B2. Kommuner i urvalet inom bandbredd runt 5 %, per befolkningsår (5-årig tillväxt):")
U = P[P.kommunkod.isin(urval)].copy()
U["x"] = U.tillv_5ar_pct - 5
for bw in (2, 4, 6):
    rad = {a: int((U[U.ar == a].x.abs() <= bw).sum()) for a in range(2010, 2021)}
    print(f"       ±{bw} pp: " + "  ".join(f"{a}:{n}" for a, n in rad.items()))
tot = {bw: int(((U.ar.between(2016, 2020)) & (U.x.abs() <= bw)).sum()) for bw in (2, 4)}
print(f"       kommun-år 2016-2020 inom ±2 pp: {tot[2]}, inom ±4 pp: {tot[4]}")

# B3. Täthet: klumpar sig kommuner strax ovanför gränsen? (enkel McCrary-liknande räkning)
nara = U[U.ar.between(2015, 2020) & (U.x.abs() <= 1)]
under, over = int((nara.x < 0).sum()), int((nara.x >= 0).sum())
print(f"  B3. Kommun-år inom ±1 pp 2015-2020: {under} under, {over} över gränsen "
      f"(stor obalans vore en varningsflagga; befolkning går dock knappt att manipulera)")

# B4. Utfallets nivå och spridning nära gränsen -> minsta upptäckbara effekt
U["y"] = U.groupby("kommunkod").fard_hyr_tot.transform(lambda s: s.shift(-1).rolling(2).mean().shift(-1)) \
    / U.folkmangd * 1000  # snitt t+1..t+2 per 1 000 inv, som i dina bilder
n4 = U[U.ar.between(2016, 2020) & (U.x.abs() <= 4)].y.dropna()
print(f"  B4. Utfall (hyresrätter/1 000 inv/år, år t+1..t+2) inom ±4 pp 2016-2020: "
      f"medel {n4.mean():.2f}, median {n4.median():.2f}, sd {n4.std():.2f}, andel nollor {(n4 == 0).mean():.0%}")
se = 0.58  # standardfelet för skillnaden i dina bilder
print(f"       Med s.e. {se}: minsta upptäckbara effekt (80 % styrka, 5 %) ≈ {2.8*se:.2f} "
      f"= {2.8*se/n4.mean():.0%} av medelvärdet")

# B5. Andra regler vid samma gräns? 75 000-gränsen och de 23 nedflyttade
print(f"  B5. Nedflyttade 2021 i urvalet: {FLY[FLY.kommunkod.isin(urval) & (FLY.flytt == 'ner 2->3')].shape[0]} av 23; "
      f"Mjölby i urvalet: {'0586' in urval}")

print("\n" + ("Inga fel i del A." if not fel else f"{len(fel)} fel: " + "; ".join(fel)))
