---
name: hypothesis-anteckningar
description: Hämta, sammanfatta och svara på Ludvigs egna kommentarer och markeringar i Hypothesis (hypothes.is), som han gör när han läser artiklar i FT, SvD, SVT, DN m.fl. Använd ALLTID när han nämner "mina anteckningar", "mina kommentarer", "hypothesis", "hypo", "det jag markerade", "dagens läsning" eller ber dig svara på, diskutera eller följa upp något han skrivit i marginalen på en artikel. Använd också när han vill återkalla vad han tyckte om ett tema tidigare (t.ex. OMXS30, korrektion, dollarn, valet) – sök då i anteckningarna.
---

# Hypothesis-anteckningar

Ludvig läser artiklar med Hypothesis och skriver kommentarer i marginalen, oftast i den
privata gruppen **Anteckningar** (id `qb9VrA5Y`). Kontot är `acct:claesludvig@hypothes.is`.
Kommentarerna är hans tankeanteckningar: hypoteser, frågor till sig själv ("måste kolla …")
och marknadssyn. Fetstil (`**…**`) markerar det han själv tycker är kärnan.

## Åtkomst

Skriptet `scripts/hypo.py` (endast standardbiblioteket) gör alla anrop.

- Token läses från `HYPOTHESIS_TOKEN` om den finns, annars förväntas miljöns nätverksproxy
  lägga in den (nätverkshemlighet för `api.hypothes.is`, Authorization: Bearer).
- Testa först: `python3 .claude/skills/hypothesis-anteckningar/scripts/hypo.py profil`.
  Obs: utan giltig token ger `profil` inget fel, bara `"userid": null`. Ger det `null` eller 401/403: be om nyckeln med `request_credential` (host `api.hypothes.is`) –
  be aldrig Ludvig klistra in den i chatten. Har han laddat upp en fil med nyckeln:
  `export HYPOTHESIS_TOKEN=$(tr -d '\n ' < <fil>)` i samma kommando.
- Skriv **aldrig** token i repot, i commit-meddelanden eller i svaret.

## Kommandon

```bash
python3 .claude/skills/hypothesis-anteckningar/scripts/hypo.py idag
python3 .claude/skills/hypothesis-anteckningar/scripts/hypo.py dag 2026-12-17
python3 .claude/skills/hypothesis-anteckningar/scripts/hypo.py senaste --antal 10
python3 .claude/skills/hypothesis-anteckningar/scripts/hypo.py sok "omxs30"
python3 .claude/skills/hypothesis-anteckningar/scripts/hypo.py url "<artikel-url>"
python3 .claude/skills/hypothesis-anteckningar/scripts/hypo.py exportera --fil <scratchpad>/alla.json
python3 .claude/skills/hypothesis-anteckningar/scripts/hypo.py svara <id> --text "…"
```

Datum i API:t är UTC; anteckningar tidigt på morgonen svensk tid hamnar på rätt dag,
men sena kvällsanteckningar (efter 23/00 svensk tid) kan hamna på nästa dygn.

## Så svarar du på hans kommentarer

1. Hämta anteckningarna och läs både **citatet** (det han markerade) och **kommentaren**.
   Artiklarna ligger ofta bakom betalvägg – citaten är då ditt underlag; hitta inte på vad
   artikeln säger i övrigt.
2. Svara kommentar för kommentar, i den ordning han skrev dem, med citatet som rubrik i kort form.
3. Ta frågorna på allvar: när han skriver "måste kolla", "behöver få koll på" – gör jobbet åt
   honom (historik, siffror, källor). Sök på webben vid behov och ange källor.
4. Pröva hans tes, håll inte bara med. Peka ut vad som talar emot och vad som skulle få
   honom att ändra sig (t.ex. konkreta nivåer, datapunkter eller händelser att bevaka).
5. Koppla till hans egna data i repot när det är relevant:
   - `omxs30-yfinance/data/` – OMXS30-kurser (1h/15m), glidande medelvärden, korrelationer
   - `vinstforvantningar/` – vinstförväntningar per bolag
   - `marknadspuls/data/marknadspuls.json` – korrelationer räntor/valutor/index
   - `seb-research-digest/`, `ing-think-digest/` – vad bankerna säger
6. Skriv på svenska, sakligt och kort. Avsluta med en kort lista "Att bevaka" om det passar.
7. **Posta inte** svar i Hypothesis utan att Ludvig uttryckligen ber om det. Gör han det: använd
   `svara`, så hamnar svaret som tråd under hans kommentar i samma (privata) grupp.

## Återkallning

När han frågar vad han tyckt tidigare ("vad har jag skrivit om dollarn?"): kör `sok` på
några synonymer (svenska och engelska), sammanfatta i tidsordning med datum och länk,
och peka ut om synen förändrats över tid.

## Logg

Ett kort referat av svar som Claude gett ligger i `logg.md` i denna mapp. Lägg till en rad
per tillfälle (datum, artikel, huvudpoäng), så att uppföljning går att göra senare.
