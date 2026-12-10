"""Bygger en teknisk-analysgraf för OMXS30 som HTML/SVG.

Användning: python3 scripts/omxs30_ta_chart.py data/omxs30_daily.csv ut.html
Renderas sedan till PNG med scripts/render_png.js.
"""
import csv
import sys

src, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src)))
for r in rows:
    for k in ("Open", "High", "Low", "Close"):
        r[k] = float(r[k])

closes = [r["Close"] for r in rows]


def sma(n):
    return [None if i < n - 1 else sum(closes[i - n + 1:i + 1]) / n for i in range(len(closes))]


def rsi(n=14):
    out_, gain, loss = [None] * len(closes), 0.0, 0.0
    for i in range(1, len(closes)):
        ch = closes[i] - closes[i - 1]
        g, l = max(ch, 0), max(-ch, 0)
        if i <= n:
            gain += g / n
            loss += l / n
            if i == n:
                out_[i] = 100 - 100 / (1 + gain / loss)
        else:
            gain = (gain * (n - 1) + g) / n
            loss = (loss * (n - 1) + l) / n
            out_[i] = 100 - 100 / (1 + gain / loss)
    return out_


ma50, ma200, rsi14 = sma(50), sma(200), rsi()
START = "2026-06-01"
idx = [i for i, r in enumerate(rows) if r["Date"] >= START]
N = len(idx)

W, H = 960, 600
L, R = 16, 78           # vänster-/högermarginal (y-axel till höger, som i handelsgrafer)
PT, PH = 78, 360        # prispanel topp/höjd
RT, RH = PT + PH + 26, 84  # RSI-panel
pw = W - L - R
step = pw / N
PMIN, PMAX = 3000, 3480


def x(k):
    return L + step * (k + 0.5)


def yp(v):
    return PT + PH * (1 - (v - PMIN) / (PMAX - PMIN))


def yr(v):
    return RT + RH * (1 - v / 100)


C = dict(surface="#ffffff", text="#191919", text2="#666666", grid="#e9e9e9",
         up="#00a07f", down="#e03b3c", ma50="#257de0", ma200="#f47230",
         res="#ec4647", sup="#00b894", target="#6a4ce2")

s = []
a = s.append
a(f'<rect width="{W}" height="{H}" fill="{C["surface"]}"/>')
a(f'<text x="{L}" y="28" font-size="19" font-weight="600" fill="{C["text"]}">OMXS30 – kurs, glidande medelvärden och RSI, 1 jun–10 dec 2026</text>')
last = rows[-1]
chg = (closes[-1] / closes[-2] - 1) * 100
a(f'<text x="{L}" y="50" font-size="13" fill="{C["text2"]}">Senast {last["Close"]:,.2f} ({chg:+.2f} %) · MA50 {ma50[-1]:,.0f} · MA200 {ma200[-1]:,.0f} · RSI(14) {rsi14[-1]:.0f}</text>'.replace(",", " "))

# legend
lx = L
for lab, col, dash in (("Kurs (dagsljus)", C["up"], None), ("MA50", C["ma50"], None), ("MA200", C["ma200"], None),
                       ("Motstånd", C["res"], "band"), ("Stöd", C["sup"], "band"), ("Uppsidemål (Torssell)", C["target"], "4 3")):
    if dash == "band":
        a(f'<rect x="{lx}" y="60" width="16" height="9" fill="{col}" opacity="0.22"/>')
    elif dash:
        a(f'<line x1="{lx}" x2="{lx+16}" y1="65" y2="65" stroke="{col}" stroke-width="2" stroke-dasharray="{dash}"/>')
    else:
        a(f'<line x1="{lx}" x2="{lx+16}" y1="65" y2="65" stroke="{col}" stroke-width="2.5"/>')
    a(f'<text x="{lx+21}" y="69" font-size="12" fill="{C["text2"]}">{lab}</text>')
    lx += 21 + 7.2 * len(lab) + 18

# grid + y-axis
for v in range(3000, 3481, 100):
    a(f'<line x1="{L}" x2="{L+pw}" y1="{yp(v):.1f}" y2="{yp(v):.1f}" stroke="{C["grid"]}"/>')
    a(f'<text x="{L+pw+6}" y="{yp(v)+4:.1f}" font-size="11" fill="{C["text2"]}">{v:,}</text>'.replace(",", " "))

# zoner
for lo, hi, col, lab in ((3374, 3383, C["res"], "Motstånd 3 374–3 383"), (3157, 3175, C["sup"], "Stöd 3 157–3 175")):
    a(f'<rect x="{L}" y="{yp(hi):.1f}" width="{pw}" height="{yp(lo)-yp(hi):.1f}" fill="{col}" opacity="0.18"/>')
    a(f'<text x="{L+pw*0.42:.1f}" y="{yp(lo)+15:.1f}" font-size="11.5" fill="{C["text"]}" stroke="#fff" stroke-width="3" paint-order="stroke">{lab}</text>' if lo < 3200 else f'<text x="{L+6}" y="{yp(hi)-4:.1f}" font-size="11.5" fill="{C["text"]}">{lab}</text>')
for v, lab in ((3445, "Trendlinje/mål ~3 440–3 450"),):
    a(f'<line x1="{L}" x2="{L+pw}" y1="{yp(v):.1f}" y2="{yp(v):.1f}" stroke="{C["target"]}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    a(f'<text x="{L+6}" y="{yp(v)-4:.1f}" font-size="11.5" fill="{C["text"]}">{lab}</text>')

# månadsetiketter
mon = {"06": "jun", "07": "jul", "08": "aug", "09": "sep", "10": "okt", "11": "nov", "12": "dec"}
prev = None
for k, i in enumerate(idx):
    m = rows[i]["Date"][5:7]
    if m != prev:
        a(f'<line x1="{x(k)-step/2:.1f}" x2="{x(k)-step/2:.1f}" y1="{PT}" y2="{RT+RH}" stroke="{C["grid"]}"/>')
        a(f'<text x="{x(k)-step/2+4:.1f}" y="{RT+RH+16}" font-size="11" fill="{C["text2"]}">{mon[m]}</text>')
        prev = m

# ljus
bw = max(step * 0.62, 2)
for k, i in enumerate(idx):
    r = rows[i]
    col = C["up"] if r["Close"] >= r["Open"] else C["down"]
    a(f'<line x1="{x(k):.1f}" x2="{x(k):.1f}" y1="{yp(r["High"]):.1f}" y2="{yp(r["Low"]):.1f}" stroke="{col}" stroke-width="1"/>')
    top, bot = yp(max(r["Open"], r["Close"])), yp(min(r["Open"], r["Close"]))
    a(f'<rect x="{x(k)-bw/2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(bot-top,1):.1f}" fill="{col}"/>')


def path(series, yf):
    pts = [f"{x(k):.1f},{yf(series[i]):.1f}" for k, i in enumerate(idx) if series[i] is not None]
    return "M" + " L".join(pts)


a(f'<clipPath id="pc"><rect x="{L}" y="{PT}" width="{pw}" height="{PH}"/></clipPath>')
a(f'<path d="{path(ma200, yp)}" fill="none" stroke="{C["ma200"]}" stroke-width="2.5" clip-path="url(#pc)"/>')
a(f'<path d="{path(ma50, yp)}" fill="none" stroke="{C["ma50"]}" stroke-width="2.5"/>')

# annoteringar: bottnar och sista kurs
for d, lab in (("2026-10-22", "22 okt: 3 163"), ("2026-11-20", "20 nov: 3 175")):
    k = [kk for kk, i in enumerate(idx) if rows[i]["Date"] == d][0]
    r = rows[idx[k]]
    a(f'<text x="{x(k):.1f}" y="{yp(r["Low"])+30:.1f}" font-size="11" text-anchor="middle" fill="{C["text"]}" stroke="#fff" stroke-width="3" paint-order="stroke">{lab}</text>')
yl = yp(closes[-1])
a(f'<rect x="{L+pw+2}" y="{yl-9:.1f}" width="{R-4}" height="18" rx="3" fill="{C["text"]}"/>')
a(f'<text x="{L+pw+6}" y="{yl+4:.1f}" font-size="11.5" font-weight="600" fill="#fff">{closes[-1]:,.0f}</text>'.replace(",", " "))

# RSI-panel
a(f'<text x="{L}" y="{RT-8}" font-size="12" font-weight="600" fill="{C["text"]}">RSI (14 dagar)</text>')
a(f'<rect x="{L}" y="{yr(70):.1f}" width="{pw}" height="{yr(30)-yr(70):.1f}" fill="#f4f4f4"/>')
for v in (30, 50, 70):
    a(f'<line x1="{L}" x2="{L+pw}" y1="{yr(v):.1f}" y2="{yr(v):.1f}" stroke="#cfcfcf" stroke-dasharray="{"" if v == 50 else "3 3"}"/>')
    a(f'<text x="{L+pw+6}" y="{yr(v)+4:.1f}" font-size="11" fill="{C["text2"]}">{v}</text>')
a(f'<path d="{path(rsi14, yr)}" fill="none" stroke="{C["text"]}" stroke-width="1.6"/>')

a(f'<text x="{L}" y="{H-8}" font-size="11" fill="{C["text2"]}">Data: investing.com, dagliga stängningar. Stöd/motstånd och mål enligt J. Torssell, DNB Carnegie (30 nov och 7 dec). MA = glidande medelvärde. Ej investeringsråd.</text>')

html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{margin:0}}svg{{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;display:block}}</style></head>
<body><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(s)}</svg></body></html>'''
open(out, "w").write(html)
print(f"MA50={ma50[-1]:.1f} MA200={ma200[-1]:.1f} RSI={rsi14[-1]:.1f} bars={N}")
