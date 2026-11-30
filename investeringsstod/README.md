# Investeringsstödet: öppen kommunpanel (4NA920)

`python3 hamta.py` hämtar allt från öppna källor och skriver till `data/`:

| Fil | Innehåll |
|---|---|
| `regioner.csv` | 290 kommuner, stödregion före/efter Boverkets beslut 2021-05-24, stödnivå kr/m² |
| `kommunpanel_ar.csv` | kommun × år 1991–2025: färdigställda hyresrätter (flerbostadshus, småhus), folkmängd (t.o.m. 2024), region |
| `kommunpanel_kvartal.csv` | kommun × kvartal 2010K1–: påbörjade och färdigställda lägenheter (flerbostadshus, småhus), region |
| `loparvariabel_2020.csv` | befolkningstillväxt 3 och 5 år till 2020-12-31, löpvariabeln bakom region 2/3 |
| `figur_hyresratter_per_region.png` | första figuren: utfallet över tid per stödregion |

Källor: SCB PxWeb (BO0101A/LghReHtypUfAr, BO0101C/LagenhetNyKv16, BE0101A/BefolkningNy);
Boverket, regionindelning juni 2021, beslut dnr 2030/2021 och ändringsbeslut dnr 3973/2021.

Kräver `pdftotext` (poppler-utils).

## Regeln bakom region 2/3 (`regel.py`)

`python3 regel.py` (efter `hamta.py`) räknar fram stödregion per kommun och beslutsår 2017–2021
ur 7 § förordningen (2016:881): kommuner utanför Stockholms, Göteborgs och Malmös FA-regioner
(Tillväxtanalys FA15, PM 2015:22) hamnar i region 2 vid minst 5 % befolkningsökning på fem år
eller fler än 75 000 invånare.

- Tolkningen "5 år >= 5 %" ger 0 fel av 205 mot indelningen efter beslutet 2021.
- Indelningen före 2021 stämmer på 3 kommuner när (Mjölby, Essunga, Mellerud) om kommuner
  2017–2020 bara kunde flyttas upp (spärrmodell). 2021 var den första översynen nedåt.
- `figur_rd_5procent.png`: färdigställda hyresrätter per 1 000 inv. mot tillväxten 2011–2016
  runt gränsen, under stödet (2018–2023) och som placebo före (2010–2015).

## Första kausala skattningar (`analys.py`)

Staplad RD över beslutsåren 2017–2021 (skarp och fuzzy, faktisk region instrumenterad med
regeln), placebo för 2011–2015, och event study för kommunerna som flyttades upp 2018.
Utfall: påbörjade lägenheter i flerbostadshus per 1 000 inv. (kvartal), samt färdigställda
hyresrätter och bostadsrätter per år med difference-in-discontinuities mot 2011–2014.
Figurer: `figur_kausal.png`, `figur_rd_fardigstallda.png`.
