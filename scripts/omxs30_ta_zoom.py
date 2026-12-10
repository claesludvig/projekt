"""Kortsiktig teknisk graf för OMXS30: de senaste veckorna med nivåer inför nästa vecka.

Användning: python3 scripts/omxs30_ta_zoom.py data/omxs30_daily.csv ut.html
Renderas till PNG med scripts/render_png.js.
"""
import csv
import math
import statistics as st
import sys

src, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src)))
for r in rows:
    for k in ("Open", "High", "Low", "Close"):
        r[k] = float(r[k])
    r["V"] = float(r["Volume"].rstrip("M"))
c = [r["Close"] for r in rows]


def sma(n):
    return [None if i < n - 1 else sum(c[i - n + 1:i + 1]) / n for i in range(len(c))]


ma20, ma50 = sma(20), sma(50)
vavg20 = st.mean(r["V"] for r in rows[-21:-1])
rets = [c[i] / c[i - 1] - 1 for i in range(len(c) - 63, len(c))]
wsd = st.pstdev(rets) * math.sqrt(5)
last = c[-1]
band_lo, band_hi = last * (1 - wsd), last * (1 + wsd)

START = "2026-11-18"
idx = [i for i, r in enumerate(rows) if r["Date"] >= START]
N = len(idx)
FUT = 8  # tomma platser för nästa vecka

W, H = 960, 600
L, R = 16, 78
PT, PH = 84, 370
VT, VH = PT + PH + 34, 64
pw = W - L - R
step = pw / (N + FUT)
PMIN, PMAX = 3150, 3420

x = lambda k: L + step * (k + 0.5)
yp = lambda v: PT + PH * (1 - (v - PMIN) / (PMAX - PMIN))
VMAX = 120
yv = lambda v: VT + VH * (1 - min(v, VMAX) / VMAX)

C = dict(text="#191919", text2="#666666", grid="#e9e9e9", up="#00a07f", down="#e03b3c",
         ma20="#6a4ce2", ma50="#257de0", res="#ec4647", sup="#00b894", gap="#f2a600", band="#9c9c9c")
s = []
a = s.append
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{L}" y="28" font-size="19" font-weight="600" fill="{C["text"]}">OMXS30 – dagsljus 18 nov–10 dec 2026 och nivåer inför v. 51</text>')
chg = (c[-1] / c[-2] - 1) * 100
a(f'<text x="{L}" y="50" font-size="13" fill="{C["text2"]}">Senast {last:,.2f} ({chg:+.2f} %) · MA20 {ma20[-1]:,.0f} · MA50 {ma50[-1]:,.0f} · normalt veckospann ±{wsd*100:.1f} % ({band_lo:,.0f}–{band_hi:,.0f})</text>'.replace(",", " "))

lx = L
for lab, col, kind in (("MA20", C["ma20"], "line"), ("MA50", C["ma50"], "line"), ("Motstånd", C["res"], "band"),
                       ("Kortsiktigt stöd", C["sup"], "band"), ("Öppet gap", C["gap"], "band"), ("±1 std.avv. nästa vecka", C["band"], "bracket")):
    if kind == "band":
        a(f'<rect x="{lx}" y="62" width="16" height="9" fill="{col}" opacity="0.25"/>')
    elif kind == "bracket":
        a(f'<line x1="{lx}" x2="{lx+16}" y1="67" y2="67" stroke="{col}" stroke-width="2" stroke-dasharray="2 2"/>')
    else:
        a(f'<line x1="{lx}" x2="{lx+16}" y1="67" y2="67" stroke="{col}" stroke-width="2.5"/>')
    a(f'<text x="{lx+21}" y="71" font-size="12" fill="{C["text2"]}">{lab}</text>')
    lx += 21 + 7.0 * len(lab) + 18

for v in range(3150, 3421, 50):
    a(f'<line x1="{L}" x2="{L+pw}" y1="{yp(v):.1f}" y2="{yp(v):.1f}" stroke="{C["grid"]}"/>')
    a(f'<text x="{L+pw+6}" y="{yp(v)+4:.1f}" font-size="11" fill="{C["text2"]}">{v:,}</text>'.replace(",", " "))

# nästa vecka-område
fx = x(N) - step / 2
a(f'<rect x="{fx:.1f}" y="{PT}" width="{L+pw-fx:.1f}" height="{PH}" fill="#f7f7f7"/>')
a(f'<text x="{fx+6:.1f}" y="{PT+16}" font-size="11.5" font-weight="600" fill="{C["text2"]}">Nästa vecka</text>')
bx = L + pw - 52
a(f'<line x1="{bx:.1f}" x2="{bx:.1f}" y1="{yp(band_hi):.1f}" y2="{yp(band_lo):.1f}" stroke="{C["band"]}" stroke-width="2" stroke-dasharray="2 2"/>')
for v in (band_lo, band_hi):
    a(f'<line x1="{bx-10:.1f}" x2="{bx+10:.1f}" y1="{yp(v):.1f}" y2="{yp(v):.1f}" stroke="{C["band"]}" stroke-width="2"/>')
    a(f'<text x="{bx+14:.1f}" y="{yp(v)+4:.1f}" font-size="11" fill="{C["text2"]}">{v:,.0f}</text>'.replace(",", " "))

zones = ((3374, 3383, C["res"], "Motstånd 3 374–3 383"),
         (3299, 3316, C["sup"], "Stöd 3 299–3 316"),
         (3262, 3281, C["gap"], "Gap 3 262–3 281 + MA50"),
         (3157, 3175, C["sup"], "Huvudstöd 3 157–3 175"))
for lo, hi, col, lab in zones:
    a(f'<rect x="{L}" y="{yp(hi):.1f}" width="{pw:.1f}" height="{yp(lo)-yp(hi):.1f}" fill="{col}" opacity="0.2"/>')
    a(f'<text x="{fx+6:.1f}" y="{(yp(lo)+yp(hi))/2+4:.1f}" font-size="11.5" fill="{C["text"]}" stroke="#fff" stroke-width="3" paint-order="stroke">{lab}</text>')

mon = {"11": "nov", "12": "dec"}
for k, i in enumerate(idx):
    d = rows[i]["Date"]
    if k % 2 == 0 or k == N - 1:
        a(f'<text x="{x(k):.1f}" y="{VT+VH+15}" font-size="10.5" text-anchor="middle" fill="{C["text2"]}">{int(d[8:])}/{int(d[5:7])}</text>')

bw = step * 0.6
for k, i in enumerate(idx):
    r = rows[i]
    col = C["up"] if r["Close"] >= r["Open"] else C["down"]
    a(f'<line x1="{x(k):.1f}" x2="{x(k):.1f}" y1="{yp(r["High"]):.1f}" y2="{yp(r["Low"]):.1f}" stroke="{col}" stroke-width="1.5"/>')
    t, b = yp(max(r["Open"], r["Close"])), yp(min(r["Open"], r["Close"]))
    a(f'<rect x="{x(k)-bw/2:.1f}" y="{t:.1f}" width="{bw:.1f}" height="{max(b-t,1.5):.1f}" rx="1" fill="{col}"/>')
    vh = yv(r["V"])
    a(f'<rect x="{x(k)-bw/2:.1f}" y="{vh:.1f}" width="{bw:.1f}" height="{VT+VH-vh:.1f}" fill="{col}" opacity="0.55"/>')
    if r["V"] > VMAX:
        a(f'<text x="{x(k):.1f}" y="{VT-3}" font-size="10" text-anchor="middle" fill="{C["text2"]}">{r["V"]:.0f} M</text>')


def path(series):
    return "M" + " L".join(f"{x(k):.1f},{yp(series[i]):.1f}" for k, i in enumerate(idx))


a(f'<path d="{path(ma50)}" fill="none" stroke="{C["ma50"]}" stroke-width="2.5"/>')
a(f'<path d="{path(ma20)}" fill="none" stroke="{C["ma20"]}" stroke-width="2.5"/>')

# annoteringar
k8 = [k for k, i in enumerate(idx) if rows[i]["Date"] == "2026-12-08"][0]
a(f'<text x="{x(k8):.1f}" y="{yp(3383)-8:.1f}" font-size="11" text-anchor="middle" fill="{C["text"]}">8/12: 3 383, stängde vid dagslägsta</text>')
yl = yp(last)
a(f'<rect x="{L+pw+2}" y="{yl-9:.1f}" width="{R-4}" height="18" rx="3" fill="{C["text"]}"/>')
a(f'<text x="{L+pw+6}" y="{yl+4:.1f}" font-size="11.5" font-weight="600" fill="#fff">{last:,.0f}</text>'.replace(",", " "))

a(f'<text x="{L}" y="{VT-8}" font-size="12" font-weight="600" fill="{C["text"]}">Volym (miljoner aktier)</text>')
yav = yv(vavg20)
a(f'<line x1="{L}" x2="{fx:.1f}" y1="{yav:.1f}" y2="{yav:.1f}" stroke="{C["text2"]}" stroke-dasharray="3 3"/>')
a(f'<text x="{fx+4:.1f}" y="{yav+4:.1f}" font-size="10.5" fill="{C["text2"]}">snitt 20 d: {vavg20:.0f} M</text>')

a(f'<text x="{L}" y="{H-8}" font-size="11" fill="{C["text2"]}">Data: investing.com. Veckospann: ±1 std.avv. av 3 mån dagsavkastning, 5 dagar (~68 % av utfallen). Huvudnivåer: J. Torssell, DNB Carnegie.</text>')

open(out, "w").write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{margin:0}}svg{{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;display:block}}</style></head><body><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(s)}</svg></body></html>')
print(f"veckoband {band_lo:.0f}-{band_hi:.0f}")
