---
name: bostadsboken
description: Ludvigs bostadspolitiska bokprojekt. Använd ALLTID när han nämner boken, bokprojektet, bokmanuset, ett kapitel (Kap 1–5), Wienmodellen-utkastet, referenslistan till boken, eller ber om text, källor eller kontroller om bostadspolitik, hyresreglering, bruksvärde, kreditpolitik, byggkostnader, planmonopol eller Norrlandsfonden. Gäller även "vet du boken", "i boken", "lägg in i kap X" och frågor om hur ett nytt ämne (t.ex. Accelerationskontoret) passar in.
---

# Bostadsboken – vad som är känt

Läs `CLAUDE.md` i repots rot för statusen. Den här filen beskriver boken. Verifiera mot Drive om något kan ha ändrats: manuset är levande och ändras dagligen.

## Var texten finns (Google Drive, ägare ludvig.uggla@gmail.com)

| Fil | Drive-id | Anmärkning |
|---|---|---|
| **Bostadspolitiskt bokprojekt (omarbetad)** | `1IgfeXa3ZkZZHIxgN9WLjXwoUtVc7xY6ybtpQKT8EJ68` | Huvudmanuset, ca 220 000 tecken. Skapat 9 okt 2026. **Det är den här som gäller.** |
| …(omarbetad) – kopia före språkbearbetning 19 nov 2026 | `1RCoVrKS7cVQBUsXh_5RERG50kSTV3uin39YkMG-FjYc` | Äldre fas. Redigera inte. |
| Wienmodellen – utkast till boken | `124jjMOS28Z9WnfSmtXvLWXWCTG_36zVAxIfeoCEAd8E` | Separat utkast (nov 2026), ej inarbetat i huvudmanuset |
| Bostadspolitiskt bokprojekt | `1EOH9mnbeI-2vh_TRM0FiNdELy4-dfH5BY8BdVSBOa44` | Första versionen (okt 2026) |

Andra Drive-filer med "bok"/"manus" i titeln (IO boken, Miljöekonomi, "Manus: …", Bok avkastning) är **inte** bokprojektet.

## Huvudargument

Bostadsbyggandet är kapitalintensivt och därmed räntekänsligt. Hushållens efterfrågan på nyproduktion går inte att skydda från räntekostnaderna, oavsett upplåtelseform: ägaren bär räntan i sina lån, hyresgästen i hyran. Därför brottas varje generation bostadspolitiker med samma grundproblem, och enskilda reformer räcker inte.

Hållning: liberal. Tydligare ambitioner och mer politisk konflikt kring vägvalen, men reformer genomförda med förståelse för systemet de ändrar, för skälen till motståndet och för oavsiktliga konsekvenser ("avgränsade knutar", inte "Alexanderhugg"; institutionell spårbundenhet). Bostadspolitiken som test på demokratins förmåga att leverera. Debatten har krympt till frågan om fri hyressättning i nyproduktion.

## Disposition

- **Kap 1 Inledning** – ett liberalt reformområde; tillväxt och välfärd; problem med gemensam rot; varför så lite händer; debatten har krympt till fri hyressättning; planmonopolet består; systemets trögrörlighet; en ansvarsfull liberalisering; bokens ärende.
- **Kap 2 Kreditreglering och bostadsfinansiering** – kreditpolitikens återkomst (kärnkraftens prisgarantier); Norrlandsfonden och dess bostadsdotterbolag (samordnaren för norra Sveriges nyindustrialisering föreslog kreditgarantier, resultatet blev medfinansiering via Norrlandsfonden 2024); räntekänslighet; efterkrigstidens kreditpolitik; institutionellt system.
- **Kap 3 Hyresmarknaden och bruksvärdessystemet** – borgerlighet som undviker konflikt; hyreschock-skrämsel; hyressplittring och besittningsskydd; krispolitik till socialpolitik; bruksvärdets framväxt; reformförsök som stannat på halvvägen; fastighetsägarperspektivet; allmännyttans uppdrag; presumtionshyror.
- **Kap 4 Byggkostnader och produktivitetsutveckling** – kostnadschocken; byggkostnader över tid; räntan, energin; produktivitet; en förlorad förmåga; taxor och eftersatt infrastruktur; realistiska ambitioner.
- **Kap 5 Planering och avreglering** – Nationellt ledtidsindex (35→62 månader); Auckland (Greenaway-McGrevy & Phillips 2023), Polen, Storbritannien, Kalifornien (SB 79); SOU 2015:109 (samverkan som för vagt svar); Timbros *Farväl till byggnadsnämnder* (Ljungberg 2021) och planmonopolet; SOU 2019:9, SOU 2025:122, SOU 2014:14, Miljötillståndsutredningen; byggrätter (SOU 2018:67); planföreläggande; risk delad mellan stat och kommun; slutsats: staten sätter ramar, ställer krav och delar risk, kommunerna planerar och genomför.
- **Referenser** – längst ned i samma dokument.
- Wien-utkastet: Wienmodellen är missförstådd (rosa skimmer, t.ex. Arena Idé 2019). Det som fungerar är ett slutet kapitalförsörjningssystem med icke vinstdrivande aktörer och återinvesterade överskott. Svensk allmännyttas problem: utdelningar till ägarkommunerna och bristande utbudsdrivande roll, inte bristande regler.

## Skrivkonventioner

- Svenska, första person ("jag"), analytisk och försiktig ton. Skiljer tydligt på vad utredningar sagt och vad författaren menar.
- Kapitelrubriker i fetstil ("**Kapitel 5 - Planering och avreglering**"), underrubriker i fet kursiv ("***Ett kreditpolitiskt instrument…***"). Inga tomma stycken mellan brödtextstycken.
- Referenser i löptext: (Författare år, s. X), (Prop. 1947:131, s. 115), SOU-nummer med kort titel första gången. Referenslistan är alfabetisk och har Prop. och SOU som egna poster på sin bokstav.
- Osäkra ställen markeras i texten med `[?]`, `[kontrollera …]`, `[utgivning att kontrollera]`, `[titel saknas]`. Behåll och använd samma stil. Hitta inte på uppgifter för att fylla luckor.

## Så redigerar du manuset

1. Läs skillen `google-workspace` och dess `references/docs.md` först.
2. `read_doc` blir > 600 KB och sparas till fil. Kör `docs_index.py find/outline` på filen. Läs aldrig index ur Drives markdown.
3. **Lägg in ändringar som förslag (`writeMode: SUGGEST`)**, aldrig som direkta ändringar. Författaren godkänner själv.
4. Infoga med `insertText` på ett stycke-start (index från `outline`) och sätt in **ett** `\n` per stycke, inte två. Referenser sorteras in alfabetiskt, högre index först i samma batch.
5. Verifiera efteråt med `outline | grep "\[+"`.

## Accelerationskontoret (tillagt 2 dec 2026 som förslag i Kap 5)

Förslaget ligger som spårad ändring efter Ohlin-citatet (1966) i Kap 5, före stycket "En tydligare rollfördelning…", plus två referenser (Dir. 2024:57, Dir. 2025:58).

**Verifierat mot direktiven (lagen.nu):**
- Dir. 2024:57, beslut 13 juni 2024: kommitté "för att underlätta industrins omställning till fossilfria produktionsprocesser". Samordnar bl.a. med Tillväxtverket, Business Sweden, länsstyrelserna. Nämner koordinering av processer "inom exempelvis fysisk planering och bostadsbyggande". Ska "förhandla överenskommelser med förbehåll för efterföljande rättsliga prövningar".
- Dir. 2025:58 (tilläggsdirektiv, beslut 5 juni 2025): kommunernas incitament att ta emot företagsetableringar, statligt stöd till kommuner, kreditgarantimodell för samhällsutvecklande insatser. Kommun kan behöva investera via egna bostadsbolag när bostadsbyggandet avstannar. Slutredovisning senast 31 dec 2026; delbetänkande senast 14 maj 2026.

**Ej verifierat – skriv inte som faktum utan egen kontroll mot regeringen.se:**
- Att uppdraget förlängs två år (pressmeddelande april 2026), industrisamordnare Kristina Alvendal.
- Förslag om begränsade myndighetsöverklaganden, tidsfrister och handläggare inom två veckor (Företagarna, juni 2026).
- En tillväxtfond på 10 miljarder (sekundärkälla).
Dessa kom från sökträffar. regeringen.se och foretagarna.se var inte nåbara från sessionens nätverk.

## Öppna uppgifter

- Kontrollera Accelerationskontoret-stycket mot direktiven och uppdatera efter slutredovisningen (31 dec 2026).
- Kap 5 innehåller `\[?\]` efter "fri hyressättning i nyproduktionen".
- Referenslistan har poster markerade `[utgivning att kontrollera]` (Atran 2025), `[kapiteltitel saknas]` (Englund 1993), `[titel saknas]` (Stockholms handelskammare 2018).
