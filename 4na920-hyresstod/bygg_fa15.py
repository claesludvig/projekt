"""Tillväxtanalys PM 2015:22, bilaga 1 (kommun -> FA15) till CSV."""
import re, csv, pathlib
D = pathlib.Path(__file__).parent / "data"
t = open(D/'raw/tillvaxtanalys/pm.txt', encoding='utf-8').read()
t = t[t.index('Bilaga 1 Kommunindelning i FA15'):]
FIX = {'0751': '0781'}  # tryckfel i rapporten: Ljungby har kod 0781
rows, fa = [], None
for line in t.splitlines():
    m = re.match(r'^(\d{2})\s{2,}(.+?)\s{2,}(\d{4})\s+(.+?)\s*$', line)
    if m:
        fa = (m[1], m[2].strip()); rows.append((FIX.get(m[3], m[3]), m[4].strip(), *fa)); continue
    m = re.match(r'^\s+(\d{4})\s+(\S.*?)\s*$', line)
    if m and fa: rows.append((FIX.get(m[1], m[1]), m[2], *fa))
rows = sorted(set(rows))
print('kommuner', len(rows), 'FA-regioner', len({r[2] for r in rows}))
with open(D/'fa15_kommun.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['kommunkod', 'kommun', 'fa15_kod', 'fa15_namn']); w.writerows(rows)
