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
