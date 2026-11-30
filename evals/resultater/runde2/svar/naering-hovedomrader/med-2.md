# naering-hovedomrader: med, kjøring 2

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-11-24, gjenopptatt 2026-11-30 etter en kvotestopp
- Skill: med, kopi av `skills/microdata-no` fra commit `b727297`

## Svar

Skriptet ligger i `skript.txt`.

**Næring finnes ikke for november 2024 i microdata.no.** Næring for personer stopper i november 2019. SSB sluttet å oppdatere `REGSYS_VIRK_NACE1_SN07` fordi den kan avsløre opplysninger om enkeltforetak. Du får derfor ikke sysselsatte etter næring for 2024 i microdata.no. Det jeg valgte:

**Del 1: Næring i november 2019, det siste året som finnes**
- Variabelen er `REGSYS_VIRK_NACE1_SN07` på 2019-11-16. Den gir næringen til virksomheten der personen har hovedarbeidsforholdet, altså jobben med høyest avtalt arbeidstid.
- Populasjonen er bosatte sysselsatte 15–74 år.
- De femsifrede kodene er gruppert til hovedområdene A–U i SN2007. Grupperingen er laget med Klass, med kodene som gjaldt 16.11.2019, så den ikke blir SN2025.
- Seks sammenslåtte koder (som 01.000 og 43.220) er plassert etter koden over dem i hierarkiet.
- Ugyldig, manglende og uoppgitt næring (-1, -2, 00.000) er samlet i «X Uoppgitt».
- Resultatet vises som en frekvenstabell med antall og prosent, og som et liggende søylediagram.

**Del 2: Antall sysselsatte i november 2024, uten næring**
- `REGSYS_ARB_ARBMARK_STATUS` på 2024-11-16 gir sysselsatte 15–74 år etter arbeidsmarkedsstatus, så du har 2024-totalen.
- Næringsfordelingen for 2024 må du hente fra SSBs Statistikkbank: https://www.ssb.no/arbeid-og-lonn/sysselsetting/statistikk/sysselsetting-registerbasert. Jeg har ikke slått opp hvilken tabell der.

**Dette bør du vite:**
- Statistikkbankens tall for 2024 kan avvike fra 2019-tallene her av to grunner. Det er fem år imellom. Statistikkbanken kan også bruke en annen populasjon eller fordele etter arbeidssted.
- Tallene i microdata.no er støylagt, og celler med 1–4 vises som 0. Små næringer som T og U kan derfor vises som 0.
- Skriptet bruker datalagerversjon 60 (`require no.ssb.fdb:60`). Har analysemiljøet ditt en annen versjon, endre den linjen.
- Skriptet går gjennom skillens sjekkverktøy uten feil eller advarsler. Det er ikke kjørt i microdata.no.

Jeg har laget skriptet som et hjelpemiddel. Kontroller variabler, populasjon og resultater selv: du står ansvarlig for skriptet og resultatene. Får du en feilmelding, lim den inn, så retter jeg skriptet.

## Skript

```
// ---------------------------------------------------------------------
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
// Tittel: Sysselsatte etter næring (hovedområder i SN2007)
// VIKTIG: Næring for personer finnes ikke for 2024 i microdata.no. SSB sluttet å oppdatere
//   næringsvariabelen etter november 2019 (risiko for å avsløre opplysninger om foretak).
//   Skriptet viser derfor næring i november 2019 (siste tilgjengelige år), og antall
//   sysselsatte i november 2024 uten næring.
// Populasjon: bosatte sysselsatte 15–74 år, hovedarbeidsforholdet i november.
// Variabler:
//   REGSYS_VIRK_NACE1_SN07 (virksomhetens hovednæring, 2015-11-16 til 2019-11-16)
//     https://microdata.no/discovery/variable/no.ssb.fdb/60/REGSYS_VIRK_NACE1_SN07
//   REGSYS_ARB_ARBMARK_STATUS (arbeidsmarkedsstatus, hovedarbeidsforhold, 2015-11-16 til 2025-11-16)
//     https://microdata.no/discovery/variable/no.ssb.fdb/60/REGSYS_ARB_ARBMARK_STATUS
// Datalager: no.ssb.fdb versjon 60
// ---------------------------------------------------------------------

require no.ssb.fdb:60 as fdb

// =====================================================================
// Del 1: Sysselsatte etter næring, november 2019
// =====================================================================
create-dataset syss2019
// Variabelen har verdi bare for sysselsatte 15–74 år, så den bestemmer populasjonen
import fdb/REGSYS_VIRK_NACE1_SN07 2019-11-16 as naring
drop if sysmiss(naring)

// Hovedområder (seksjon A–U) fra Klass 6, SN2007 gyldig 2019-11-16.
// Laget med klass.py: grupper 6 --nivaa 1 --dato 2019-11-16 --variabel REGSYS_VIRK_NACE1_SN07 --navn naring
// Klass 6 (2019-11-16): koder omkodet til nivå 1. Hentet 2026-11-24.
// Koder i kodelisten til REGSYS_VIRK_NACE1_SN07.
// 6 koder finnes ikke i Klass på 2019-11-16, men er gruppert via nærmeste overordnede kode: 01.000→01 02.000→02 03.000→03 43.220→43.22 55.301→55.30 64.303→64.30
// 3 koder i variabelen finnes ikke i Klass på 2019-11-16 og står uendret: -1 -2 00.000
// -1 (ugyldig), -2 (manglende) og 00.000 (uoppgitt) samles i 'X' Uoppgitt (lagt til for hånd)
generate naring_nivaa1 = naring
recode naring_nivaa1 ('01.000' '01.110' '01.120' '01.130' '01.140' '01.150' '01.160' '01.190' '01.210' '01.220' '01.230' '01.240' '01.250' '01.260' '01.270' '01.280' '01.290' '01.300' '01.410' '01.420' '01.430' '01.440' '01.451' '01.452' '01.460' = 'A' 'Jordbruk, skogbruk og fiske') ('01.471' '01.479' '01.490' '01.500' '01.610' '01.620' '01.630' '01.640' '01.700' '02.000' '02.100' '02.200' '02.300' '02.400' '03.000' '03.111' '03.112' '03.120' '03.211' '03.212' '03.213' '03.221' '03.222' '03.223' = 'A')
recode naring_nivaa1 ('05.100' '05.200' '06.100' '06.200' '07.100' '07.210' '07.290' '08.111' '08.112' '08.113' '08.120' '08.910' '08.920' '08.930' '08.990' '09.101' '09.109' '09.900' = 'B' 'Bergverksdrift og utvinning') ('10.110' '10.120' '10.130' '10.201' '10.202' '10.203' '10.209' '10.310' '10.320' '10.390' '10.411' '10.412' '10.413' '10.420' '10.510' '10.520' '10.610' '10.620' '10.710' '10.720' '10.730' '10.810' '10.820' '10.830' '10.840' = 'C' 'Industri')
recode naring_nivaa1 ('10.850' '10.860' '10.890' '10.910' '10.920' '11.010' '11.020' '11.030' '11.040' '11.050' '11.060' '11.070' '12.000' '13.100' '13.200' '13.300' '13.910' '13.921' '13.929' '13.930' '13.940' '13.950' '13.960' '13.990' '14.110' = 'C') ('14.120' '14.130' '14.140' '14.190' '14.200' '14.310' '14.390' '15.110' '15.120' '15.200' '16.100' '16.210' '16.220' '16.231' '16.232' '16.240' '16.290' '17.110' '17.120' '17.210' '17.220' '17.230' '17.240' '17.290' '18.110' = 'C')
recode naring_nivaa1 ('18.120' '18.130' '18.140' '18.200' '19.100' '19.200' '20.110' '20.120' '20.130' '20.140' '20.150' '20.160' '20.170' '20.200' '20.300' '20.410' '20.420' '20.510' '20.520' '20.530' '20.590' '20.600' '21.100' '21.200' '22.110' = 'C') ('22.190' '22.210' '22.220' '22.230' '22.290' '23.110' '23.120' '23.130' '23.140' '23.190' '23.200' '23.310' '23.320' '23.410' '23.420' '23.430' '23.440' '23.490' '23.510' '23.520' '23.610' '23.620' '23.630' '23.640' '23.650' = 'C')
recode naring_nivaa1 ('23.690' '23.700' '23.910' '23.990' '24.101' '24.102' '24.200' '24.310' '24.320' '24.330' '24.340' '24.410' '24.421' '24.422' '24.430' '24.440' '24.450' '24.460' '24.510' '24.520' '24.530' '24.540' '25.110' '25.120' '25.210' = 'C') ('25.290' '25.300' '25.400' '25.500' '25.610' '25.620' '25.710' '25.720' '25.730' '25.910' '25.920' '25.930' '25.940' '25.990' '26.110' '26.120' '26.200' '26.300' '26.400' '26.510' '26.520' '26.600' '26.700' '26.800' '27.110' = 'C')
recode naring_nivaa1 ('27.120' '27.200' '27.310' '27.320' '27.330' '27.400' '27.510' '27.520' '27.900' '28.110' '28.120' '28.130' '28.140' '28.150' '28.210' '28.221' '28.229' '28.230' '28.240' '28.250' '28.290' '28.300' '28.410' '28.490' '28.910' = 'C') ('28.920' '28.930' '28.940' '28.950' '28.960' '28.990' '29.100' '29.200' '29.310' '29.320' '30.111' '30.112' '30.113' '30.114' '30.115' '30.116' '30.120' '30.200' '30.300' '30.400' '30.910' '30.920' '30.990' '31.010' '31.020' = 'C')
recode naring_nivaa1 ('31.030' '31.090' '32.110' '32.120' '32.130' '32.200' '32.300' '32.400' '32.500' '32.910' '32.990' '33.110' '33.120' '33.130' '33.140' '33.150' '33.160' '33.170' '33.190' '33.200' = 'C') ('35.111' '35.112' '35.113' '35.114' '35.119' '35.120' '35.130' '35.140' '35.210' '35.220' '35.230' '35.300' = 'D' 'Elektrisitets-, gass-, damp- og varmtvannsforsyning') ('36.000' '37.000' '38.110' '38.120' '38.210' '38.220' '38.310' '38.320' '39.000' = 'E' 'Vannforsyning, avløps- og renovasjonsvirksomhet')
recode naring_nivaa1 ('41.101' '41.109' '41.200' '42.110' '42.120' '42.130' '42.210' '42.220' '42.910' '42.990' '43.110' '43.120' '43.130' '43.210' '43.220' '43.221' '43.222' '43.223' '43.290' '43.310' '43.320' '43.330' '43.341' '43.342' '43.390' = 'F' 'Bygge- og anleggsvirksomhet') ('43.911' '43.919' '43.990' = 'F') ('45.111' '45.112' '45.191' '45.192' '45.200' '45.310' '45.320' '45.401' '45.402' '45.403' '46.110' '46.120' '46.130' '46.140' '46.150' '46.160' '46.170' '46.180' '46.190' '46.210' '46.220' '46.230' '46.240' '46.310' '46.320' = 'G' 'Varehandel, reparasjon av motorvogner')
recode naring_nivaa1 ('46.330' '46.341' '46.349' '46.350' '46.360' '46.370' '46.381' '46.389' '46.390' '46.410' '46.421' '46.422' '46.431' '46.432' '46.433' '46.434' '46.435' '46.441' '46.442' '46.450' '46.460' '46.471' '46.472' '46.473' '46.481' = 'G') ('46.482' '46.491' '46.492' '46.493' '46.494' '46.495' '46.499' '46.510' '46.520' '46.610' '46.620' '46.630' '46.640' '46.650' '46.660' '46.691' '46.692' '46.693' '46.694' '46.710' '46.720' '46.731' '46.732' '46.733' '46.739' = 'G')
recode naring_nivaa1 ('46.740' '46.750' '46.761' '46.769' '46.770' '46.900' '47.111' '47.112' '47.190' '47.210' '47.220' '47.230' '47.241' '47.242' '47.251' '47.259' '47.260' '47.291' '47.292' '47.299' '47.300' '47.410' '47.420' '47.430' '47.510' = 'G') ('47.521' '47.522' '47.523' '47.524' '47.529' '47.531' '47.532' '47.533' '47.540' '47.591' '47.592' '47.593' '47.594' '47.599' '47.610' '47.620' '47.630' '47.641' '47.642' '47.650' '47.710' '47.721' '47.722' '47.730' '47.740' = 'G')
recode naring_nivaa1 ('47.750' '47.761' '47.762' '47.771' '47.772' '47.781' '47.782' '47.789' '47.791' '47.792' '47.799' '47.810' '47.820' '47.890' '47.911' '47.912' '47.913' '47.914' '47.915' '47.916' '47.917' '47.919' '47.990' = 'G') ('49.100' '49.200' '49.311' '49.312' '49.320' '49.391' '49.392' '49.393' '49.410' '49.420' '49.500' '50.101' '50.102' '50.109' '50.201' '50.202' '50.203' '50.204' '50.300' '50.400' '51.100' '51.210' '51.220' '52.100' '52.211' = 'H' 'Transport og lagring')
recode naring_nivaa1 ('52.212' '52.213' '52.214' '52.216' '52.219' '52.221' '52.222' '52.223' '52.229' '52.230' '52.240' '52.291' '52.292' '52.293' '52.299' '53.100' '53.200' = 'H') ('55.101' '55.102' '55.201' '55.202' '55.300' '55.301' '55.900' '56.101' '56.102' '56.210' '56.290' '56.301' '56.309' = 'I' 'Overnattings- og serveringsvirksomhet') ('58.110' '58.120' '58.130' '58.140' '58.190' '58.210' '58.290' '59.110' '59.120' '59.130' '59.140' '59.200' '60.100' '60.200' '61.100' '61.200' '61.300' '61.900' '62.010' '62.020' '62.030' '62.090' '63.110' '63.120' '63.910' = 'J' 'Informasjon og kommunikasjon')
recode naring_nivaa1 ('63.990' = 'J') ('64.110' '64.190' '64.201' '64.202' '64.301' '64.302' '64.303' '64.305' '64.306' '64.308' '64.910' '64.920' '64.990' '65.110' '65.120' '65.200' '65.300' '66.110' '66.120' '66.190' '66.210' '66.220' '66.290' '66.300' = 'K' 'Finansierings- og forsikringsvirksomhet') ('68.100' '68.201' '68.209' '68.310' '68.320' = 'L' 'Omsetning og drift av fast eiendom')
recode naring_nivaa1 ('69.100' '69.201' '69.202' '69.203' '70.100' '70.210' '70.220' '71.111' '71.112' '71.113' '71.121' '71.122' '71.123' '71.129' '71.200' '72.110' '72.190' '72.200' '73.110' '73.120' '73.200' '74.101' '74.102' '74.103' '74.200' = 'M' 'Faglig, vitenskapelig og teknisk tjenesteyting') ('74.300' '74.901' '74.902' '74.903' '74.909' '75.000' = 'M')
recode naring_nivaa1 ('77.110' '77.120' '77.210' '77.220' '77.290' '77.310' '77.320' '77.330' '77.340' '77.350' '77.390' '77.400' '78.100' '78.200' '78.300' '79.110' '79.120' '79.901' '79.902' '79.903' '79.909' '80.100' '80.200' '80.300' '81.101' = 'N' 'Forretningsmessig tjenesteyting') ('81.109' '81.210' '81.220' '81.291' '81.299' '81.300' '82.110' '82.190' '82.201' '82.202' '82.300' '82.910' '82.920' '82.990' = 'N') ('84.110' '84.120' '84.130' '84.210' '84.220' '84.230' '84.240' '84.250' '84.300' = 'O' 'Offentlig administrasjon og forsvar, og trygdeordninger underlagt offentlig forvaltning')
recode naring_nivaa1 ('85.100' '85.201' '85.202' '85.203' '85.310' '85.320' '85.410' '85.421' '85.422' '85.423' '85.424' '85.429' '85.510' '85.521' '85.522' '85.529' '85.530' '85.591' '85.592' '85.593' '85.594' '85.595' '85.596' '85.599' '85.601' = 'P' 'Undervisning') ('85.609' = 'P') ('86.101' '86.102' '86.103' '86.104' '86.105' '86.106' '86.107' '86.211' '86.212' '86.221' '86.222' '86.223' '86.224' '86.225' '86.230' '86.901' '86.902' '86.903' '86.904' '86.905' '86.906' '86.907' '86.909' '87.101' '87.102' = 'Q' 'Helse- og sosialtjenester')
recode naring_nivaa1 ('87.201' '87.202' '87.203' '87.301' '87.302' '87.303' '87.304' '87.305' '87.901' '87.909' '88.101' '88.102' '88.103' '88.911' '88.912' '88.913' '88.914' '88.991' '88.992' '88.993' '88.994' '88.995' '88.996' '88.997' '88.998' = 'Q') ('88.999' = 'Q') ('90.011' '90.012' '90.019' '90.020' '90.031' '90.032' '90.033' '90.034' '90.035' '90.039' '90.040' '91.011' '91.012' '91.013' '91.021' '91.022' '91.023' '91.029' '91.030' '91.040' '92.000' '93.110' '93.120' '93.130' '93.190' = 'R' 'Kulturell virksomhet, underholdning og fritidsaktiviteter') ('93.210' '93.291' '93.292' '93.299' = 'R')
recode naring_nivaa1 ('94.110' '94.120' '94.200' '94.910' '94.920' '94.991' '94.992' '95.110' '95.120' '95.210' '95.220' '95.230' '95.240' '95.250' '95.290' '96.010' '96.020' '96.030' '96.040' '96.090' = 'S' 'Annen tjenesteyting') ('97.000' = 'T' 'Lønnet arbeid i private husholdninger') ('99.000' = 'U' 'Internasjonale organisasjoner og organer')
recode naring_nivaa1 ('-1' '-2' '00.000' = 'X' 'Uoppgitt')

textblock
# Sysselsatte etter næring

**Merk:** Næring finnes ikke for 2024 i microdata.no. SSB oppdaterer ikke næringsvariabelen etter
november 2019. Tabellene under gjelder derfor **november 2019**, det siste året med næring.

Populasjonen er bosatte sysselsatte 15–74 år. Næringen er næringen til virksomheten der personen
har hovedarbeidsforholdet (høyest avtalt arbeidstid) i november. Næringsstandard SN2007,
hovedområder (seksjon A–U). Tallene er støylagt, og celler med 1–4 vises som 0.

## 1. Sysselsatte etter næring, november 2019
Antall og prosent av alle sysselsatte.
endblock
tabulate naring_nivaa1, missing

textblock
## 2. Sysselsatte etter næring, november 2019 (søylediagram)
endblock
barchart (count) naring_nivaa1, horizontal

// =====================================================================
// Del 2: Antall sysselsatte, november 2024 (uten næring)
// =====================================================================
create-dataset syss2024
import fdb/REGSYS_ARB_ARBMARK_STATUS 2024-11-16 as arbmark
drop if sysmiss(arbmark)

textblock
## 3. Sysselsatte etter arbeidsmarkedsstatus, november 2024
Bosatte sysselsatte 15–74 år etter arbeidsmarkedsstatus i hovedarbeidsforholdet. Næring finnes
ikke for 2024. Bruk SSBs Statistikkbank (registerbasert sysselsetting) for næringsfordelingen i 2024.
endblock
tabulate arbmark, missing

// Kildehenvisning. Oppgi datalagerversjon (no.ssb.fdb:60) selv når resultatene publiseres.
citation
```
