# 4NA920 – investeringsstöd och hyresbyggande: data

Hämtad 2026-12-09. Allt är offentligt. Kör skripten i den här ordningen för att återskapa allt:

```
python3 hamta_scb.py      # SCB PxWeb API -> data/raw/*.csv
python3 bygg_fa15.py      # Tillväxtanalys PM 2015:22 bilaga 1 -> data/fa15_kommun.csv
python3 bygg_region.py    # Boverkets regionlista juni 2021 -> data/boverket_region_juni2021.csv
python3 bygg_panel.py     # panel + Boverket-tabeller
```
Boverkets och Tillväxtanalys filer laddades ner med curl till `data/raw/boverket/` och `data/raw/tillvaxtanalys/`
och omvandlades med `pdftotext -layout`.

## Färdiga tabeller (data/)

| Fil | Innehåll | Källa |
|---|---|---|
| `panel_kommun_ar.csv` | 290 kommuner × 1991–2025: folkmängd 31/12, 3-, 4- och 5-årig befolkningstillväxt (%), färdigställda lägenheter efter upplåtelseform × hustyp, FA15, stödregion juni 2021, flytt i maj 2021-beslutet | SCB BE0101 (BefolkningNy), BO0101A (LghReHtypUfAr), Tillväxtanalys, Boverket |
| `kvartal_kommun.csv` | kommun × kvartal 2005K1–2026K3 × hustyp: påbörjade och färdigställda lägenheter (alla upplåtelseformer) | SCB BO0101C (LagenhetNyKv16) |
| `boverket_region_juni2021.csv` | stödregion 1/2/3 per kommun enligt Boverkets lista juni 2021 | Boverket |
| `boverket_flyttade_2021.csv` | 1 kommun upp, 23 ner i beslutet 24 maj 2021 (dnr 2030/2021) | Boverket |
| `boverket_bidrag_ar.csv` | beviljat och utbetalt per år, tkr, 2017–2026 | Boverket, bidragsstatistik 2026-12-01 |
| `boverket_bidrag_lan.csv` | inkomna/beviljade ansökningar, beviljat/utbetalt kr per län | Boverket, bidragsstatistik 2026-12-01 |
| `fa15_kommun.csv` | kommun -> FA15-region (60 regioner) | Tillväxtanalys PM 2015:22 |

Folkmängd 2025 finns inte i panelen: SCB har den i en annan tabell (BefolkningCKM) och den behövs inte för stödåren.

## Att känna till

- **Kommunnivå saknas för bidragen.** Boverket publicerar beviljat belopp bara per län och år.
- **Övergångsregel.** Enligt beslutet 26 aug 2021 (dnr 3973/2021) gäller den gamla regionindelningen för ansökningar
  som kom in före 24 maj 2021. Den nya indelningen verkställdes 1 sep 2021.
- **Tillväxtkriteriet är "under de senaste tre till fem åren sammantaget minst fem procent"** (7 § 5 SFS 2016:881,
  så som Boverket återger den i beslutet). Panelen har därför 3-, 4- och 5-årig tillväxt.
- **Mjölby och Avesta står i både region 2 och 3** i Boverkets lista från juni 2021. Det är troligen ett fel i PDF:en.
  I panelen står de som `2/3`.
- **Rättade fel i källorna:** Ljungby har kod 0751 i Tillväxtanalys PM men ska ha 0781. Stavfel i Boverkets lista:
  Stafanstorp, Säfe, Bengtfors och Robertfors.
- Boverkets detaljrapport anger **1 466** beviljade ansökningar för hyresbostäder (3 046 inkomna).

## Kontroller

`python3 kontroll.py` kör två delar. Del A kontrollerar dataintegriteten, bland annat att kommunsummorna stämmer
mot rikstotalen från SCB. Del B kontrollerar genomförbarheten: återskapar regeln, räknar urvalet nära gränsen,
gör en enkel täthetsräkning och beräknar minsta upptäckbara effekt. Del B skattar inga effekter.

Urvalet där tillväxtregeln avgör följer 7 § SFS 2016:881. Hela Stockholms, Göteborgs och Malmös FA-regioner
uteslutna, liksom kommuner med fler än 75 000 invånare. Det ger 190 kommuner. Gränskommunerna i Stockholms
FA-region (t.ex. Heby, Tierp, Flen) ligger i region 2 enligt 7 § 2 och hör inte till urvalet.

## Analys

`python3 analys.py` kräver statsmodels, rdrobust, rddensity och matplotlib. Resultaten hamnar i `output/resultat.md`,
figurerna i `output/*.png`, och analysdatan i `output/panel_spec1.csv` och `output/tvarsnitt_spec2.csv`.
Analysen är gjord med AI-stöd (Claude) för bokprojektet.
