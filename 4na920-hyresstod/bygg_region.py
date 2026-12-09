"""Boverkets regionlista juni 2021 (PDF -> CSV med SCB-kommunkoder)."""
import re, csv, pathlib
from collections import Counter
D = pathlib.Path(__file__).parent / "data"
scb = {}
for r in csv.reader(open(D/'raw/folkmangd_ar.csv', encoding='utf-8')):
    if r[0][:4].isdigit(): scb[r[0][5:]] = r[0][:4]
# stavfel i Boverkets PDF
fix = {'Stafanstorp':'Staffanstorp','Säfe':'Säffle','Upplands-Väsby':'Upplands Väsby',
       'Bengtfors':'Bengtsfors','Robertfors':'Robertsfors'}
t = open(D/'raw/boverket/2021-05-regionindelning---stod_tillganglig.txt', encoding='utf-8').read()
t = t[:t.index('Studentbostäder')]
sek = re.split(r'\n\s*([123])\. ', t)
ut, ej = [], []
for i in range(1, len(sek), 2):
    reg, lines = sek[i], sek[i+1].splitlines()[1:]
    for line in lines:
        if 'Boverket' in line or 'varaktig befolkningstillväxt' in line: continue
        for n in re.split(r'\s{2,}', line.strip()):
            n = fix.get(n, n)
            if n:
                (ut.append((scb[n], n, reg)) if n in scb else ej.append((reg, n)))
c = Counter(k for k, _, _ in ut)
print('omatchade:', ej, '| rader', len(ut), 'unika', len(c), '| saknas:', sorted(set(scb.values()) - set(c)))
with open(D/'boverket_region_juni2021.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['kommunkod','kommun','stodregion','anm'])
    for k, n, r in sorted(ut):
        w.writerow([k, n, r, 'står i både region 2 och 3 i Boverkets lista' if c[k] > 1 else ''])
