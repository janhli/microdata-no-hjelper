# kontrolltall-fylke-2024: med, kjøring 2

- Modell: Claude Sonnet 5.5 (underagent, general-purpose)
- Dato: 2026-12-01
- Skill: med, kopi av `skills/microdata-no` fra commit `270f2fb`

## Svar

Jeg har laget skriptet. Det teller bosatte per fylke 1.1.2024 og viser SSBs folketall i radnavnet, for eksempel «Oslo - SSB 717 710». Antallet fra microdata.no står dermed på samme rad som SSB-tallet.

Fil: `skript.txt`

Skriptsjekken fant ingen feil eller advarsler. Jeg kan ikke kjøre skriptet i microdata.no, så jeg vet ikke ennå om tallene dine stemmer med SSBs.

**SSBs tall** har jeg hentet 1.12.2026 fra SSBs API, [tabell 07459](https://www.ssb.no/statbank/table/07459), folketallet 1.1.2024. API-svaret oppgir at tabellen sist ble oppdatert 25.2.2026. De 15 fylkene summerer seg til landstotalen.

| Fylke | SSB 1.1.2024 |
|---|---|
| 03 Oslo | 717 710 |
| 11 Rogaland | 499 417 |
| 15 Møre og Romsdal | 270 624 |
| 18 Nordland | 243 081 |
| 31 Østfold | 312 152 |
| 32 Akershus | 728 803 |
| 33 Buskerud | 269 819 |
| 34 Innlandet | 376 304 |
| 39 Vestfold | 256 432 |
| 40 Telemark | 177 093 |
| 42 Agder | 319 850 |
| 46 Vestland | 651 299 |
| 50 Trøndelag | 482 956 |
| 55 Troms | 169 610 |
| 56 Finnmark | 75 053 |
| **Hele landet** | **5 550 203** |

SSB har 0 på både Svalbard (21) og uoppgitt fylke (99).

**Når du har kjørt skriptet**
- **Små avvik:** De er ventet, fordi microdata.no legger støy på tellinger og kan fjerne noen få observasjoner. En tilsvarende test for 1.1.2025 (versjon 60) ga høyst 5 i avvik per fylke. For 1.1.2024 er kommunetallene tidligere kontrollert til innenfor ±5, men det var i versjon 59. Dette skriptet er ikke testet.
- **Tegn på feil:** Undersøk store avvik, rader uten fylkesnavn og rader for manglende verdi. Celler med 1–4 vises som 0, så 0 i en liten rad betyr ikke nødvendigvis at den er tom.
- **SSB-tallene:** De er skrevet inn som fast tekst i radnavnene. microdata.no henter eller sammenligner dem ikke, så du må se på forskjellen selv. Hvis du endrer datoen, må du også bytte SSB-tallene, landstotalen og overskriften. Fylkeskodene gjelder dessuten bare fra 1.1.2024. For tidligere år må kommunenumrene kodes om først.
- **Versjon:** Skriptet bruker `no.ssb.fdb:60`. Har du en annen versjon, må du endre `require`-linjen og versjonsnummeret i variabellenken.

Lim gjerne inn resultattabellen her, så går vi gjennom avvikene. Jeg er bare et hjelpemiddel: du må kontrollere variabler, populasjon og resultater, og du har ansvaret for skriptet.

## Skript

```
// =====================================================================
// Bosatte per fylke 1.1.2024, med SSBs folketall ved siden av
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
//
// Variabel:  BEFOLKNING_KOMMNR_FORMELL (bostedskommune for bosatte per 1.1., fylket er de to første sifrene)
//            https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KOMMNR_FORMELL
// SSB-tall:  tabell 07459 (https://www.ssb.no/statbank/table/07459), folkemengde 1.1.2024,
//            hentet fra SSBs API 2026-12-01 (tabellen sist oppdatert 2026-02-25)
// SSB-tallene er skrevet inn for hånd i etikettene. De hentes eller beregnes ikke i microdata.no.
// =====================================================================

require no.ssb.fdb:60 as fdb

create-dataset personer
import fdb/BEFOLKNING_KOMMNR_FORMELL 2024-01-01 as kommune

generate fylke = substr(kommune, 1, 2)

// Etiketten viser fylkesnavnet og SSBs folketall 1.1.2024
define-labels fylketxt '03' 'Oslo - SSB 717 710' '11' 'Rogaland - SSB 499 417' '15' 'Møre og Romsdal - SSB 270 624' '18' 'Nordland - SSB 243 081' '31' 'Østfold - SSB 312 152' '32' 'Akershus - SSB 728 803' '33' 'Buskerud - SSB 269 819' '34' 'Innlandet - SSB 376 304' '39' 'Vestfold - SSB 256 432' '40' 'Telemark - SSB 177 093' '42' 'Agder - SSB 319 850' '46' 'Vestland - SSB 651 299' '50' 'Trøndelag - SSB 482 956' '55' 'Troms - SSB 169 610' '56' 'Finnmark - SSB 75 053' '21' 'Svalbard - SSB 0' '99' 'Uoppgitt - SSB 0'
assign-labels fylke fylketxt

textblock
# Bosatte etter fylke 1.1.2024
**Slik leser du tabellen:** Frekvensen er antallet fra microdata.no. Tallet etter «SSB» i radnavnet er
folketallet i SSB tabell 07459 for samme dato. Hele landet i tabell 07459: **5 550 203**. Sammenlign det
med totalraden.

Små avvik er ventet, fordi tellinger i microdata.no har støy og kan mangle noen få observasjoner.
Store avvik, rader uten fylkesnavn eller en rad for manglende verdi må undersøkes.
endblock
tabulate fylke, missing

citation
```
