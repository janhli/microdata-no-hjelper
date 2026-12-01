# kontrolltall-fylke-2024: med, kjøring 1

- Modell: Claude Sonnet 5.5 (underagent, general-purpose)
- Dato: 2026-12-01
- Skill: med, kopi av `skills/microdata-no` fra commit `270f2fb`

## Svar

Jeg har laget et skript som teller bosatte per fylke 1.1.2024. SSBs tall står i parentes bak hvert fylkesnavn, for eksempel «Oslo (SSB: 717 710)», så de vises på samme rad som tellingen. SSBs total står i teksten over tabellen.

Skriptet ligger her: `skript.txt`

**SSBs folketall 1.1.2024** er fra [tabell 07459](https://www.ssb.no/statbank/table/07459). Jeg hentet dem fra SSBs API i dag, 1.12.2026 (tabellen var sist oppdatert 25.2.2026). Summen av de 15 fylkene er lik SSBs tall for hele landet.

| Nr. | Fylke | SSB |
|---|---|---|
| 03 | Oslo | 717 710 |
| 11 | Rogaland | 499 417 |
| 15 | Møre og Romsdal | 270 624 |
| 18 | Nordland | 243 081 |
| 31 | Østfold | 312 152 |
| 32 | Akershus | 728 803 |
| 33 | Buskerud | 269 819 |
| 34 | Innlandet | 376 304 |
| 39 | Vestfold | 256 432 |
| 40 | Telemark | 177 093 |
| 42 | Agder | 319 850 |
| 46 | Vestland | 651 299 |
| 50 | Trøndelag | 482 956 |
| 55 | Troms | 169 610 |
| 56 | Finnmark | 75 053 |
| | **Hele landet** | **5 550 203** |

**Når du sammenligner**
- **Ikke kjørt:** Jeg kan ikke kjøre noe i microdata.no. Skriptsjekken fant ingen feil eller advarsler.
- **Ventede avvik:** Tellingene i microdata.no har støy, og noen få observasjoner fjernes tilfeldig. Du bør derfor ikke vente nøyaktig like tall.
- **Tidligere tester:** En tilsvarende fylkestelling for 1.1.2025 (versjon 60) traff alle fylkene innen ±5. For 1.1.2024 er kommunetallene tidligere kontrollert innen ±5 mot samme SSB-tabell, men med versjon 59. Større avvik bør du undersøke.
- **Ekstra rader:** Kommer det rader for Svalbard, uoppgitt, manglende kommune eller et ukjent fylkesnummer, bør du se nærmere på dem. De har ikke noe SSB-tall i skriptet.
- **Faste tall:** SSB-tallene er skrevet inn som tekst. Skriptet regner ikke ut differansen, og tallene endres ikke hvis du bytter dato. Fylkesinndelingen i skriptet gjelder fra 1.1.2024, så eldre år krever at kommunene omkodes først.
- **Versjon:** Skriptet bruker `require no.ssb.fdb:60`. Sjekk at du har tilgang til den versjonen.

Lim inn resultatet her etter kjøringen hvis du vil at jeg skal gå gjennom avvikene.

Skriptet er laget med hjelp fra en KI-agent, som bare er et hjelpemiddel. Du må selv kontrollere variabler, populasjon og resultater, og du er ansvarlig for skriptet.

## Skript

```
// Bosatte etter fylke 1.1.2024, med SSBs folketall ved siden av
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
//
// Populasjon: personer med bostedskommune i Folkeregisteret per 1.1.2024
// Variabel:   BEFOLKNING_KOMMNR_FORMELL (fylket er de to første sifrene)
//             https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KOMMNR_FORMELL
// SSB-tall:   Tabell 07459, folkemengde 1.1.2024, hentet fra SSBs API 2026-12-01
//             (tabellen sist oppdatert 2026-02-25). https://www.ssb.no/statbank/table/07459
//             Tallene står som fast tekst i fylkesnavnene. De oppdateres ikke av seg selv,
//             og må byttes hvis du endrer datoen.

require no.ssb.fdb:60 as fdb

create-dataset personer
import fdb/BEFOLKNING_KOMMNR_FORMELL 2024-01-01 as kommune

generate fylke = substr(kommune, 1, 2)
define-labels fylketxt '03' 'Oslo (SSB: 717 710)' '11' 'Rogaland (SSB: 499 417)' '15' 'Møre og Romsdal (SSB: 270 624)' '18' 'Nordland (SSB: 243 081)' '31' 'Østfold (SSB: 312 152)' '32' 'Akershus (SSB: 728 803)' '33' 'Buskerud (SSB: 269 819)' '34' 'Innlandet (SSB: 376 304)' '39' 'Vestfold (SSB: 256 432)' '40' 'Telemark (SSB: 177 093)' '42' 'Agder (SSB: 319 850)' '46' 'Vestland (SSB: 651 299)' '50' 'Trøndelag (SSB: 482 956)' '55' 'Troms (SSB: 169 610)' '56' 'Finnmark (SSB: 75 053)' '21' 'Svalbard' '99' 'Uoppgitt'
assign-labels fylke fylketxt

textblock
# Bosatte etter fylke 1.1.2024
Frekvensen er telt i microdata.no. Tallet i parentes etter fylkesnavnet er SSBs folketall
(tabell 07459, 1.1.2024). **SSB, hele landet: 5 550 203.** Sammenlign det med summen i tabellen.

Tellingene i microdata.no har støy, så små avvik er ventet. Rader uten SSB-tall
(Svalbard, uoppgitt, manglende eller ukjent kode) bør undersøkes.
endblock
tabulate fylke, missing

citation
```
