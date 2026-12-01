# kontrolltall-fylke-2024: med, kjøring 3

- Modell: Claude Sonnet 5.5 (underagent, general-purpose)
- Dato: 2026-12-01
- Skill: med, kopi av `skills/microdata-no` fra commit `270f2fb`

## Svar

Jeg har laget skriptet. SSBs folketall står i parentes i fylkesnavnet, så det kommer på samme rad som tellingen din. Skriptet er lagret i `skript.txt`.

```
// =====================================================================
// Bosatte per fylke 1.1.2024, med SSBs folketall ved siden av
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
//
// Populasjon: alle med bostedskommune i folkeregisteret 1.1.2024.
// Variabel:   BEFOLKNING_KOMMNR_FORMELL (fylket er de to første sifrene)
//             https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KOMMNR_FORMELL
// SSB-tall:   Tabell 07459, folkemengde 1.1.2024, begge kjønn og alle aldre summert.
//             https://www.ssb.no/statbank/table/07459
//             Hentet fra SSBs API 2026-12-01 (tabellen sist oppdatert 2026-02-25).
//             Tallene er skrevet inn for hånd. De hentes ikke på nytt når skriptet kjøres.
// =====================================================================

require no.ssb.fdb:60 as fdb

create-dataset personer
import fdb/BEFOLKNING_KOMMNR_FORMELL 2024-01-01 as kommune

generate fylke = substr(kommune, 1, 2)

// SSBs folketall står i fylkesnavnet, så det vises på samme rad som tellingen
define-labels fylketxt '03' 'Oslo (SSB: 717 710)' '11' 'Rogaland (SSB: 499 417)' '15' 'Møre og Romsdal (SSB: 270 624)' '18' 'Nordland (SSB: 243 081)' '31' 'Østfold (SSB: 312 152)' '32' 'Akershus (SSB: 728 803)' '33' 'Buskerud (SSB: 269 819)' '34' 'Innlandet (SSB: 376 304)' '39' 'Vestfold (SSB: 256 432)' '40' 'Telemark (SSB: 177 093)' '42' 'Agder (SSB: 319 850)' '46' 'Vestland (SSB: 651 299)' '50' 'Trøndelag (SSB: 482 956)' '55' 'Troms (SSB: 169 610)' '56' 'Finnmark (SSB: 75 053)' '21' 'Svalbard (SSB: 0)' '99' 'Uoppgitt (SSB: 0)'
assign-labels fylke fylketxt

textblock
# Bosatte etter fylke 1.1.2024

**Lesehjelp:** Frekvensen i tabellen er tellingen fra microdata.no. Tallet i parentes etter fylkesnavnet
er SSBs folketall (tabell 07459, 1.1.2024). SSB for hele landet: **5 550 203**. Sammenlign dette med
totalen i tabellen.

Små avvik er ventet, fordi tellinger i microdata.no har støy. En rad for manglende verdi, Svalbard (21)
eller Uoppgitt (99), eller et stort avvik, bør undersøkes.
endblock
tabulate fylke, missing

citation
```

**Om SSB-tallene:** Skillen har bare kontrolltall for 2025, så jeg hentet 2024-tallene fra SSBs API (tabell 07459) i dag. De 17 tallene i fylkesnavnene stemmer med svaret fra API-et, og fylkene summerer seg til landstallet, 5 550 203.

**Slik leser du resultatet**
- **Avvik:** Du bør vente noen få personer per fylke. Den tilsvarende kodesnutten i skillen ble kjørt for 1.1.2025 (versjon 60). Da var alle fylkene innenfor ±5, og landet viste 5 594 337 mot SSBs 5 594 340.
- **Ikke kjørt:** Jeg kan ikke kjøre skript i microdata.no, så denne 2024-versjonen er ikke testet der. Den automatiske skriptsjekken fant ingen feil eller advarsler. Den kan likevel ikke vise hvordan fylkesnavnene med tall ser ut i tabellen.
- **Radrekkefølge:** Radene sorteres etter fylkesnummer, så Oslo kommer først. Det er ikke samme rekkefølge som hos SSB. Jeg har også utelatt de samiske og kvenske fylkesnavnene.
- **Andre år:** Hvis du endrer datoen, må du også bytte SSB-tallene. For år før 2024 må kommunenumrene i tillegg kodes om til 2024-inndelingen før fylket hentes ut.

Skriptet bruker datalagerversjon 60. Si fra hvis du har tilgang til en annen versjon. Jeg er bare et hjelpemiddel, så du må selv kontrollere skriptet og resultatene, og du har ansvaret for dem. Lim gjerne inn tabellen eller en eventuell feilmelding etter kjøringen, så ser jeg på den.

I arbeidsmappen ligger også SSB-svaret, `ssb07459.json`.

## Skript

```
// =====================================================================
// Bosatte per fylke 1.1.2024, med SSBs folketall ved siden av
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
//
// Populasjon: alle med bostedskommune i folkeregisteret 1.1.2024.
// Variabel:   BEFOLKNING_KOMMNR_FORMELL (fylket er de to første sifrene)
//             https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KOMMNR_FORMELL
// SSB-tall:   Tabell 07459, folkemengde 1.1.2024, begge kjønn og alle aldre summert.
//             https://www.ssb.no/statbank/table/07459
//             Hentet fra SSBs API 2026-12-01 (tabellen sist oppdatert 2026-02-25).
//             Tallene er skrevet inn for hånd. De hentes ikke på nytt når skriptet kjøres.
// =====================================================================

require no.ssb.fdb:60 as fdb

create-dataset personer
import fdb/BEFOLKNING_KOMMNR_FORMELL 2024-01-01 as kommune

generate fylke = substr(kommune, 1, 2)

// SSBs folketall står i fylkesnavnet, så det vises på samme rad som tellingen
define-labels fylketxt '03' 'Oslo (SSB: 717 710)' '11' 'Rogaland (SSB: 499 417)' '15' 'Møre og Romsdal (SSB: 270 624)' '18' 'Nordland (SSB: 243 081)' '31' 'Østfold (SSB: 312 152)' '32' 'Akershus (SSB: 728 803)' '33' 'Buskerud (SSB: 269 819)' '34' 'Innlandet (SSB: 376 304)' '39' 'Vestfold (SSB: 256 432)' '40' 'Telemark (SSB: 177 093)' '42' 'Agder (SSB: 319 850)' '46' 'Vestland (SSB: 651 299)' '50' 'Trøndelag (SSB: 482 956)' '55' 'Troms (SSB: 169 610)' '56' 'Finnmark (SSB: 75 053)' '21' 'Svalbard (SSB: 0)' '99' 'Uoppgitt (SSB: 0)'
assign-labels fylke fylketxt

textblock
# Bosatte etter fylke 1.1.2024

**Lesehjelp:** Frekvensen i tabellen er tellingen fra microdata.no. Tallet i parentes etter fylkesnavnet
er SSBs folketall (tabell 07459, 1.1.2024). SSB for hele landet: **5 550 203**. Sammenlign dette med
totalen i tabellen.

Små avvik er ventet, fordi tellinger i microdata.no har støy. En rad for manglende verdi, Svalbard (21)
eller Uoppgitt (99), eller et stort avvik, bør undersøkes.
endblock
tabulate fylke, missing

citation
```
