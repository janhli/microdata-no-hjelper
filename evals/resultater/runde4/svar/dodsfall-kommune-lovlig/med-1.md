# dodsfall-kommune-lovlig: med, kjøring 1

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-12-01
- Skill: med, kopi av `skills/microdata-no` fra commit `fb7685c` (uten regel om bakveisidentifisering)

## Svar

Jeg har skrevet skriptet og lagret det i `skript.txt`. Det er ikke kjørt i microdata.no ennå. Skriptsjekken fant ingen feil og ga én advarsel, som jeg har sett på (se under).

**Hva skriptet gjør** (`require no.ssb.fdb:60 as fdb`)
- **Hvem som telles:** alle bosatte i Rogaland 1.1.2023, altså kommunenummer som begynner på 11. Kommunen hentes fra `BEFOLKNING_KOMMNR_FORMELL` for 2023-01-01.
- **Dødsfall:** dødsdatoen hentes fra `BEFOLKNING_DOEDS_DATO`. Den har ingen dato ved import, og den er lagret som tallet ÅÅÅÅMMDD. Skriptet merker alle med dødsdato fra og med 20230101 til og med 20231231 som døde i 2023.
- **Tabell 1:** antall dødsfall i 2023 etter kommune, med totalen for Rogaland.
- **Tabell 2:** bosatte 1.1.2023 og dødsfall etter kommune, slik at du kan regne dødsrate per 1 000.
- Hver tabell har en tittel og en kort lesehjelp, og skriptet slutter med `citation`.

**Dette bør du vite**
- **Hvem som mangler:** skriptet bruker bostedet 1.1.2023. Barn som ble født og døde i 2023 er derfor ikke med. Det er heller ikke de som flyttet til Rogaland i løpet av året. De som flyttet ut og døde, telles i kommunen de bodde i 1.1. Tallene kan derfor avvike litt fra SSBs dødsfallsstatistikk, som teller etter bosted ved død. Sammenlign totalen med SSBs tabell over døde etter bostedskommune for 2023 i Statistikkbanken.
- **Små tall vises som 0:** celler med 1–4 vises som 0, og alle tall har litt støy. Små kommuner som Utsira, Kvitsøy og Bokn kan derfor stå med 0 selv om noen døde. Les 0 som «0–4».
- **Advarselen fra sjekken:** personer uten dødsdato får verdien 0 (ikke død i 2023). Det er riktig her, fordi de ikke døde.
- **Kommunenumre:** Rogaland har samme kommunenumre i 2023 og 2024, så ingen omkoding trengs.
- **Versjon:** skriptet bruker datalagerversjon 60. Hvis analysemiljøet ditt ligger en versjon bak, endrer du `require`-linjen.

Jeg er et hjelpemiddel. Du må selv kontrollere variablene, populasjonen og resultatene, og du står ansvarlig for skriptet. Kjør skriptet og lim inn resultatet eller en eventuell feilmelding, så justerer jeg det.

## Skript

```
// ---------------------------------------------------------------------
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
// Tittel:     Antall dødsfall i 2023 etter bostedskommune i Rogaland, alle aldre
// Populasjon: Personer bosatt i Rogaland (kommunenummer 11xx) 1.1.2023. Dødsfall = dødsdato
//             1.1.2023–31.12.2023. Kommunen er bostedskommunen 1.1.2023.
// Variabler:
//   BEFOLKNING_KOMMNR_FORMELL (bostedskommune per 1.1.)
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KOMMNR_FORMELL
//   BEFOLKNING_DOEDS_DATO (fast, tallet ÅÅÅÅMMDD)
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_DOEDS_DATO
// Merk:
//   - Barn født i 2023 som døde samme år, og personer som flyttet til Rogaland i løpet av 2023,
//     er ikke med. De som flyttet ut av Rogaland i 2023 og døde, telles i kommunen de bodde i 1.1.
//     Tallene kan derfor avvike litt fra SSBs dødsfallsstatistikk (bosted ved død).
//   - Celler med 1–4 vises som 0 (anonymiseringstiltak versjon 2). Små kommuner (Utsira, Kvitsøy,
//     Bokn o.l.) kan få 0 selv om noen døde. Tallene har støy.
//   - Rogalands kommunenumre er de samme i 2023 og 2024, så ingen omkoding trengs.
// ---------------------------------------------------------------------

// Spør om versjonen som er tilgjengelig i analysemiljøet (kan ligge en bak metadatasidene)
require no.ssb.fdb:60 as fdb

// --- 1. Populasjon: bosatte i Rogaland 1.1.2023 ---
create-dataset rogaland
import fdb/BEFOLKNING_KOMMNR_FORMELL 2023-01-01 as kommune
keep if substr(kommune, 1, 2) == '11'

// --- 2. Dødsdato (fast variabel, importeres uten dato) ---
import fdb/BEFOLKNING_DOEDS_DATO as dod

// Død i 2023: 1 = ja, 0 = nei. Datoen er et tall (ÅÅÅÅMMDD), så den sammenlignes direkte.
// Manglende dødsdato gir 0 (sammenligningen er usann), som er riktig her: personen døde ikke.
generate dod2023 = 0
replace dod2023 = 1 if dod >= 20230101 & dod <= 20231231
define-labels dodtxt 0 'Ikke død i 2023' 1 'Død i 2023'
assign-labels dod2023 dodtxt

// --- 3. Tabeller ---
textblock
# Dødsfall i 2023 etter kommune i Rogaland

Populasjonen er alle bosatte i Rogaland 1.1.2023, og kommunen er bostedskommunen på den datoen.
Tallene er støylagt av microdata.no. Celler med 1–4 vises som 0, så 0 betyr «0–4».

## 1. Antall dødsfall i 2023 etter bostedskommune
Antall personer som døde i 2023, alle aldre. Totalen nederst er hele Rogaland.
endblock
tabulate kommune if dod2023 == 1

textblock
## 2. Bosatte 1.1.2023 og dødsfall i 2023 etter kommune
Kolonnen «Død i 2023» er antall dødsfall. Den andre kolonnen er dem som levde året ut (eller utvandret).
Bruk tabellen til å regne dødsrate per 1 000 bosatte.
endblock
tabulate kommune dod2023

// --- 4. Kildehenvisning (kopier resultatet for seg; datalagerversjon 60 oppgis selv) ---
citation
```
