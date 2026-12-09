# Investeringsstödet och hyresbyggande vid 5 %-gränsen: resultat

Kört 2026-12-09 14:45. Urval: 190 kommuner (7 § SFS 2016:881).

## Spec 1: panel per beslutsår (seminariebildernas specifikation, rättat urval)
- ±2 pp: hopp före +2.71*** (0.74), under +1.19** (0.48), **skillnad -1.51* (0.85)**, n=342 kommun-år
- ±4 pp: hopp före +1.29*** (0.27), under +1.02** (0.45), **skillnad -0.27 (0.58)**, n=788 kommun-år
- ±6 pp: hopp före +1.90*** (0.67), under +1.00** (0.44), **skillnad -0.90 (0.84)**, n=1155 kommun-år

Första steget under stödet (andel i region 2 enligt faktisk lista, ±4 pp):
- hopp i sannolikheten att ligga i region 2: +0.68*** (0.07). Låsningen gör årsvis tillväxt till en svag och flummig tilldelningsvariabel; därav spec 2.

År för år (hopp vid gränsen, ±4 pp, linjärt, robusta s.e.):
- 2011: +1.37*** (0.38), n=32
- 2012: -0.33** (0.13), n=33
- 2013: +0.81*** (0.17), n=30
- 2014: +0.32*** (0.08), n=42
- 2017: +1.58** (0.76), n=130
- 2018: +0.73 (0.77), n=138
- 2019: +0.85 (0.63), n=139
- 2020: +0.59 (0.54), n=132
- 2021: +1.67** (0.68), n=112

## Spec 2: skarp tilldelning (låst regel), tvärsnitt, diff-in-disc via ΔY
Tilldelning: M ≥ 0 förutsäger region 2 för 188 av 190 kommuner (avvikare: Essunga, Mellerud).
Kommuner inom ±2/±4/±6 pp: 79 / 147 / 171.
Medel ΔY (hyresrätter/1 000 inv/år) inom ±4 pp: 0.72; y_pre 0.43, y_post 1.15.

### Huvudresultat och känslighet (ITT, hopp i ΔY vid M = 0, robusta s.e.)
| Specifikation | Hopp i ΔY | Hopp i y_post | Hopp i y_pre |
|---|---|---|---|
| ±2 pp, grad 1, likformig | -0.44 (0.30), n=79 | -0.14 (0.36) | +0.29* (0.16) |
| ±2 pp, grad 1, triangulär | -0.30 (0.33), n=79 | +0.01 (0.38) | +0.31** (0.15) |
| ±4 pp, grad 1, likformig | +0.42 (0.28), n=147 | +0.45 (0.34) | +0.03 (0.15) |
| ±4 pp, grad 1, triangulär | +0.04 (0.26), n=147 | +0.25 (0.31) | +0.21 (0.13) |
| ±4 pp, grad 2, likformig | -0.47 (0.42), n=147 | -0.05 (0.49) | +0.42** (0.19) |
| ±4 pp, grad 2, triangulär | -0.50 (0.35), n=147 | -0.12 (0.40) | +0.37** (0.16) |
| ±6 pp, grad 1, likformig | +0.24 (0.25), n=171 | +0.34 (0.29) | +0.10 (0.11) |
| ±6 pp, grad 1, triangulär | +0.23 (0.24), n=171 | +0.34 (0.28) | +0.11 (0.12) |
| ±6 pp, grad 2, likformig | +0.21 (0.33), n=171 | +0.33 (0.38) | +0.12 (0.16) |
| ±6 pp, grad 2, triangulär | -0.14 (0.32), n=171 | +0.14 (0.37) | +0.28* (0.15) |
| ±8 pp, grad 1, likformig | +0.33 (0.26), n=186 | +0.39 (0.29) | +0.06 (0.12) |
| ±8 pp, grad 1, triangulär | +0.28 (0.23), n=186 | +0.37 (0.27) | +0.09 (0.12) |
| ±8 pp, grad 2, likformig | +0.14 (0.29), n=186 | +0.31 (0.35) | +0.17 (0.16) |
| ±8 pp, grad 2, triangulär | +0.03 (0.30), n=186 | +0.22 (0.35) | +0.19 (0.15) |

rdrobust (CCT, MSE-optimal bandbredd h=1.51 pp, triangulär): konventionell -0.24 (0.46), robust bias-korrigerad -0.25 (s.e. 0.55, p=0.65), n=46+16.
Minsta upptäckbara effekt (80 % styrka, 5 % nivå) i huvudspecifikationen: 0.78 = 68% av y_post. 95 %-intervall: [-0.13, +0.97].

### Andra utfall (±4 pp, linjärt, likformig kärna)
- alla färdigställda (undanträngning?): +0.28 (0.35), n=147
- bostadsrätter (undanträngning?): -0.03 (0.13), n=147
- påbörjade, alla upplåtelseformer, 2017-22 vs 2009-14: +0.54 (0.52), n=147
- hyresrätter, smalare fönster 2018-22 (före nya regionlistan): +0.68** (0.33), n=147
- tilldelningsvariabel max 2016-2018 i stället för 2015-2018: +0.29 (0.25), n=146
- utan Essunga, Mellerud, Mjölby, Avesta: +0.40 (0.29), n=143
- första steget (region 2): +0.91*** (0.08); fuzzy-skattning ≈ ITT / 0.91 = +0.46

### Placebogränser (ΔY, ±2 pp på samma sida om den riktiga gränsen, linjärt)
- gräns vid 2 %: +0.29 (0.80), n=90
- gräns vid 3 %: -0.10 (0.41), n=115
- gräns vid 7 %: -0.61 (0.81), n=32
- gräns vid 8 %: -1.73** (0.75), n=20

### Kovariatbalans (förbestämda, ±4 pp, linjärt)
- log folkmängd 2014: +0.40* (0.22), n=147
- hyresrätter/1 000 inv 2005-08: -0.10 (0.19), n=147
- alla färdigställda/1 000 inv 2005-08: +0.25 (0.47), n=147
- befolkningstillväxt 2005-10, %: +1.34 (0.90), n=147
- hyresrätter/1 000 inv 2009-16 (= hoppet före): +0.03 (0.15), n=147

### Täthet i tilldelningsvariabeln
- rddensity (Cattaneo, Jansson & Ma), jackknife: t = -1.60, p = 0.11
- antal inom ±1 pp: 35 under, 14 över

### Hoppet år för år med fast tilldelningsvariabel (hyresrätter/1 000 inv, ±4 pp)
| År | Hopp | s.e. |
|---|---|---|
| 2005 | -0.56 | 0.39 |
| 2006 | +0.42 | 0.44 |
| 2007 | +0.20 | 0.35 |
| 2008 | -0.47 | 0.27 |
| 2009 | -0.12 | 0.23 |
| 2010 | -0.04 | 0.19 |
| 2011 | -0.22 | 0.18 |
| 2012 | -0.23 | 0.40 |
| 2013 | +0.54 | 0.28 |
| 2014 | -0.08 | 0.30 |
| 2015 | +0.04 | 0.30 |
| 2016 | +0.31 | 0.46 |
| 2017 | -0.85 | 0.48 |
| 2018 | +0.00 | 0.50 |
| 2019 | +0.94 | 0.80 |
| 2020 | +0.49 | 0.91 |
| 2021 | +1.46 | 0.52 |
| 2022 | +0.56 | 0.59 |
| 2023 | -0.56 | 1.02 |
| 2024 | +0.06 | 0.70 |
| 2025 | +0.50 | 0.49 |

Spridning i hoppet 2009-2016: min -0.23, max +0.54. Diff-in-disc förutsätter att hoppet före stödet är konstant.

## Dynamik och undanträngning (spec 2, fast tilldelningsvariabel, ±4 pp, linjärt)
| År | Hyresrätter | Bostadsrätter + äganderätter | Alla färdigställda | Påbörjade, alla |
|---|---|---|---|---|
| 2005 | -0.56 (0.39) | +0.05 (0.28) | -0.51 (0.56) |  |
| 2006 | +0.42 (0.44) | +0.22 (0.42) | +0.63 (0.68) | +0.47 (0.71) |
| 2007 | +0.20 (0.35) | +0.70 (0.49) | +0.90 (0.62) | +0.01 (0.50) |
| 2008 | -0.47 (0.27) | +0.44 (0.49) | -0.03 (0.56) | +0.26 (0.46) |
| 2009 | -0.12 (0.23) | +0.31 (0.28) | +0.19 (0.41) | -0.01 (0.45) |
| 2010 | -0.04 (0.19) | -0.11 (0.40) | -0.16 (0.45) | +0.46 (0.61) |
| 2011 | -0.22 (0.18) | +0.50 (0.51) | +0.28 (0.57) | +0.46 (0.57) |
| 2012 | -0.23 (0.40) | +0.62 (0.38) | +0.38 (0.65) | +0.91 (0.50) |
| 2013 | +0.54 (0.28) | +0.68 (0.43) | +1.21 (0.50) | -0.16 (0.44) |
| 2014 | -0.08 (0.30) | -0.07 (0.28) | -0.16 (0.47) | +1.28 (0.67) |
| 2015 | +0.04 (0.30) | +0.38 (0.32) | +0.42 (0.49) | +0.37 (0.91) |
| 2016 | +0.31 (0.46) | +0.73 (0.50) | +1.04 (0.76) | +0.22 (0.95) |
| 2017 | -0.85 (0.48) | +0.60 (0.50) | -0.25 (0.79) | +0.38 (0.73) |
| 2018 | +0.00 (0.50) | +0.63 (0.49) | +0.63 (0.77) | +0.97 (0.96) |
| 2019 | +0.94 (0.80) | +0.37 (0.37) | +1.31 (0.94) | +0.57 (0.79) |
| 2020 | +0.49 (0.91) | -0.23 (0.45) | +0.26 (1.03) | +1.07 (0.88) |
| 2021 | +1.46 (0.52) | +0.64 (0.35) | +2.10 (0.64) | +1.60 (0.85) |
| 2022 | +0.56 (0.59) | +0.52 (0.50) | +1.08 (0.90) | +1.41 (1.92) |
| 2023 | -0.56 (1.02) | -0.01 (0.68) | -0.56 (1.31) | +0.84 (0.65) |
| 2024 | +0.06 (0.70) | -0.14 (0.30) | -0.08 (0.86) | +0.81 (0.58) |
| 2025 | +0.50 (0.49) | +0.07 (0.22) | +0.58 (0.56) | +0.59 (0.45) |

Periodsnitt (hopp i snitt per år, ΔY mot 2009-2016):
- hyresrätter, 2018-22: +0.68** (0.33)
- hyresrätter, 2023-25: -0.02 (0.45)
- bostadsrätter och äganderätter, 2018-22: +0.01 (0.20)
- bostadsrätter och äganderätter, 2023-25: -0.40 (0.27)
- alla färdigställda, 2018-22: +0.69 (0.45)
- alla färdigställda, 2023-25: -0.43 (0.49)
- kumulativt 2018-25 minus 2009-16, hyresrätter: +3.35 (2.24) bostäder per 1 000 inv
- kumulativt 2018-25 minus 2009-16, bostadsrätter och äganderätter: -1.10 (1.51) bostäder per 1 000 inv
- kumulativt 2018-25 minus 2009-16, alla färdigställda: +2.25 (2.77) bostäder per 1 000 inv

![](hopp_ar_for_ar.png)
![](rd_fore_under.png)
![](tathet.png)
![](dynamik_upplatelseform.png)
