"""Bygger rena tabeller av rådatan i data/raw/.

Ut (data/):
  panel_kommun_ar.csv        kommun x år 1991-2025: folkmängd, tillväxt, färdigställda efter upplåtelseform,
                             FA15, stödregion juni 2021, flyttad i maj 2021-beslutet
  kvartal_kommun.csv         kommun x kvartal 2005K1-: påbörjade och färdigställda, flerbostadshus/småhus
  boverket_bidrag_lan.csv    beviljat/utbetalat per län 2017-2026-12-01
  boverket_bidrag_ar.csv     beviljat/utbetalat per år
  boverket_flyttade_2021.csv kommuner som flyttades i beslutet 24 maj 2021
"""
import csv, re, pathlib
D = pathlib.Path(__file__).parent / "data"
R = D / "raw"
num = lambda s: int(s.replace(' ', '').replace(' ', ''))

# --- SCB: folkmängd
pop = {}
rd = csv.reader(open(R/'folkmangd_ar.csv', encoding='utf-8')); h = next(rd)
ar_pop = [int(x.split()[-1]) for x in h[1:]]
namn = {}
for r in rd:
    k = r[0][:4]; namn[k] = r[0][5:]
    for a, v in zip(ar_pop, r[1:]): pop[k, a] = int(v) if v.strip('.') else None

# --- SCB: färdigställda efter hustyp och upplåtelseform
fard = {}
uf = {'hyresrätt': 'hyr', 'bostadsrätt': 'br', 'äganderätt': 'ag'}
ht = {'flerbostadshus': 'fb', 'småhus': 'sm'}
rd = csv.reader(open(R/'fardigstallda_upplatelseform_ar.csv', encoding='utf-8')); h = next(rd)
ar_f = [int(x.split()[-1]) for x in h[3:]]
for r in rd:
    k = r[0][:4]
    for a, v in zip(ar_f, r[3:]):
        fard[k, a, f"fard_{uf[r[2]]}_{ht[r[1]]}"] = int(v) if v.strip('.') else None

fa = {r['kommunkod']: r for r in csv.DictReader(open(D/'fa15_kommun.csv', encoding='utf-8'))}
reg = {}
for r in csv.DictReader(open(D/'boverket_region_juni2021.csv', encoding='utf-8')):
    reg.setdefault(r['kommunkod'], set()).add(r['stodregion'])

# --- Boverket: beslut 24 maj 2021
t = open(R/'boverket/beslut-om-andrad-regionindelning.txt', encoding='utf-8').read()
upp = re.search(r'region\s+två\.\s+(.+?) kommun', t, re.S)[1].strip()
ner = re.findall(r'^\s*(.+?) kommun, .+? län', t[t.index('flyttas ner'):t.index('Fastställd')], re.M)
inv = {v: k for k, v in namn.items()}
def kod(n):
    for c in (n, n[:-1] if n.endswith('s') else n):
        if c in inv: return inv[c]
    raise KeyError(n)
flytt = {kod(upp): 'upp 3->2'}
for n in ner: flytt[kod(n)] = 'ner 2->3'
with open(D/'boverket_flyttade_2021.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['kommunkod', 'kommun', 'flytt'])
    for k, v in sorted(flytt.items()): w.writerow([k, namn[k], v])
print('flyttade 2021:', len(flytt))

# --- panel
kol = [f"fard_{u}_{h}" for u in uf.values() for h in ht.values()]
with open(D/'panel_kommun_ar.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['kommunkod', 'kommun', 'ar', 'folkmangd', 'tillv_3ar_pct', 'tillv_4ar_pct', 'tillv_5ar_pct',
                *kol, 'fard_hyr_tot', 'fa15_kod', 'fa15_namn', 'stodregion_juni2021', 'flytt_maj2021'])
    for k in sorted(namn):
        for a in range(1991, 2026):
            p = pop.get((k, a))
            g = [round(100*(p/pop[k, a-n]-1), 3) if p and pop.get((k, a-n)) else '' for n in (3, 4, 5)]
            fv = [fard.get((k, a, c)) for c in kol]
            hyr = (fv[0] or 0) + (fv[1] or 0) if fv[0] is not None else ''
            w.writerow([k, namn[k], a, p if p else '', *g, *['' if v is None else v for v in fv], hyr,
                        fa[k]['fa15_kod'], fa[k]['fa15_namn'], '/'.join(sorted(reg.get(k, []))), flytt.get(k, '')])

# --- kvartal, långt format
rd = csv.reader(open(R/'paborjade_fardigstallda_kvartal.csv', encoding='utf-8')); h = next(rd)
with open(D/'kvartal_kommun.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['kommunkod', 'kommun', 'kvartal', 'hustyp', 'paborjade', 'fardigstallda'])
    for r in rd:
        d = {}
        for c, v in zip(h[2:], r[2:]):
            q = c.split()[-1]; typ = 'paborjade' if c.startswith('Påbörjade') else 'fardigstallda'
            d.setdefault(q, {})[typ] = v
        for q in sorted(d): w.writerow([r[0][:4], r[0][5:], q, r[1], d[q].get('paborjade'), d[q].get('fardigstallda')])

# --- Boverket bidragsstatistik
t = open(R/'boverket/statligt-investeringsstod-for-hyresbostader-2026-12-01.txt', encoding='utf-8').read()
with open(D/'boverket_bidrag_ar.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['ar', 'beviljat_tkr', 'utbetalt_tkr'])
    for m in re.finditer(r'^\s*(20\d\d)\s+([\d ]+?)\s{3,}([\d ]+)$', t[:t.index('Totalt')], re.M):
        w.writerow([m[1], num(m[2]), num(m[3])])
det = t[t.index('Detaljrapport:'):]; det = det[:det.index('Totalt')]
det = det.replace('Västernorrlands\n', 'Västernorrlands ')
with open(D/'boverket_bidrag_lan.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['lan', 'inkomna_ansokningar', 'beviljade_ansokningar', 'beviljat_kr',
                                   'utbetalade_ansokningar', 'utbetalat_kr'])
    n = 0
    for m in re.finditer(r'^(\S.*?län)\s+(\d+)\s+(\d+)\s+([\d ]+?)\s{2,}(\d+)\s+([\d ]+)$', det, re.M):
        w.writerow([m[1], m[2], m[3], num(m[4]), m[5], num(m[6])]); n += 1
    print('län:', n)
