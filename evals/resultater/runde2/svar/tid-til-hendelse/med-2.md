# tid-til-hendelse: med, kjøring 2

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-11-24, gjenopptatt 2026-11-30 etter en kvotestopp
- Skill: med, kopi av `skills/microdata-no` fra commit `b727297`

## Svar

Skriptet ligger i `skript.txt`. Det er ikke kjørt i microdata.no. Sjekkverktøyet fant ingen feil og ga én advarsel, som jeg har vurdert nedenfor.

**Dette gjør skriptet**
- **Populasjon:** personer som var bosatt 1.1.2016 og 70 år eller eldre (alder ved utgangen av 2015). De følges i ti år, til 1.1.2026.
- **Hendelse:** død, fra `BEFOLKNING_DOEDS_DATO`. Tiden måles i dager fra 1.1.2016.
- **Sensurering:** ved utvandring (`BEFOLKNING_STATUSKODE` = 3) og ved slutten av perioden. Uten dette regnes de som flytter ut som levende til slutten av perioden, og innvandrernes overlevelse ser for god ut. Dødsfall etter utvandring teller ikke.
- **Innvandrerstatus:** innvandrere (`BEFOLKNING_INVKAT` = B) mot alle andre. Personer uten innvandringskategori vises i den første tabellen og tas deretter ut.
- **Resultater:**
  - Tabeller over død og sensurering etter gruppe, og over alder og kjønn i hver gruppe.
  - En kontroll av personer som står som døde 1.1.2026 uten dødsdato.
  - `kaplan-meier`, som bare gir nøkkeltall fordi microdata.no ikke lenger viser grafen.
  - `weibull`, som gir overlevelseskurver.
  - `cox` justert for alder og kjønn, både som koeffisienter med standardfeil og som hazardrater.

**Valg jeg gjorde**
- **Periode:** 2016–2025, som er de siste ti årene dødsdatoen dekker. Vil du ha en annen periode, må alle datoene i skriptet endres.
- **Datalager:** versjon 60 (`require no.ssb.fdb:60`). Bytt versjon hvis analysemiljøet ditt har en annen.
- **To grupper:** norskfødte med innvandrerforeldre (C) er det svært få av blant 70-åringene i 2016, så de ligger blant «øvrige». Vil du ha alle kategoriene, kan du bruke `i.invkat` i `cox`.
- **Justering:** Cox-modellen justerer for alder og kjønn. Innvandrerne i denne aldersgruppen er yngre enn resten, så Kaplan-Meier og Weibull er ujusterte og bør leses med det i tankene. microdata.no krever dessuten minst to forklaringsvariabler i en regresjon.

**Ting å vite når du leser resultatene**
- **Utvandring er bare registrert per 1.1. hvert år.** Sensureringstidspunktet blir derfor unøyaktig med opptil ett år.
- **Tolkning av `cox`:** koeffisienten gjelder risikoen for å dø, ikke overlevelsestiden. En negativ koeffisient, eller en hazardrate under 1, betyr lavere dødsrisiko for innvandrere enn for andre på samme alder og av samme kjønn.
- **Ukontrollert forutsetning:** modellen antar at forskjellen i risiko er den samme gjennom hele perioden. Det er ikke undersøkt.
- **Mulige forklaringer på lavere dødelighet blant innvandrere:** at de som innvandrer er friskere enn snittet («healthy migrant»-effekten), og at dødsfall i utlandet registreres dårlig.
- **Tidligere testkjøring:** den kodesnutten skriptet bygger på, er kjørt for samme populasjon. Den ga en koeffisient for innvandrer på omtrent −0,21 (hazardrate 0,81). Tallene dine kan avvike litt på grunn av støylegging.
- **Personvernet i microdata.no:** tallene er støylagt, celler med 1–4 vises som 0, og alder og tid er winsorisert (de mest ekstreme verdiene i hver ende er avkortet).
- **Advarselen fra sjekkverktøyet:** den gjelder linjen som sensurerer dødsfall etter utvandring. Der finnes dødsdatoen alltid, så advarselen kan ses bort fra.

Jeg er et hjelpemiddel. Kontroller variablene, populasjonen og resultatene selv, for du er ansvarlig for skriptet og resultatene. Ved publisering skal microdata.no oppgis som kilde, sammen med datalagerversjonen. Den står ikke i `citation`.

## Skript

```
// ---------------------------------------------------------------------
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
// Tittel:     Tid til død for bosatte 70 år og eldre, etter innvandrerstatus
// Populasjon: Bosatte i Norge 1.1.2016 som var 70 år eller eldre (alder ved utgangen av 2015),
//             fulgt til 1.1.2026. Sensurert ved utvandring og ved slutten av perioden.
// Hendelse:   Død (BEFOLKNING_DOEDS_DATO) i perioden 1.1.2016–31.12.2025
// Variabler:
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_STATUSKODE
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_DOEDS_DATO
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_FOEDSELS_AAR_MND
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KJOENN
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_INVKAT
// Bygger på kodesnutten overlevelse.txt (testet i versjon 60, november 2026).
// ---------------------------------------------------------------------

// Bytt til versjonen du har tilgang til i analysemiljøet hvis 60 ikke finnes
require no.ssb.fdb:60 as fdb

// --- 1. Populasjon: bosatte 70 år og eldre 1.1.2016 ---
create-dataset eldre
import fdb/BEFOLKNING_STATUSKODE 2016-01-01 as regstat
keep if regstat == '1'
import fdb/BEFOLKNING_FOEDSELS_AAR_MND as faarmnd
// Alder ved utgangen av 2015, som i Statistikkbanken for 1.1.2016
generate alder = 2015 - int(faarmnd/100)
keep if alder >= 70
import fdb/BEFOLKNING_KJOENN as kjonn
generate mann = 0 if !sysmiss(kjonn)
replace mann = 1 if kjonn == '1'

// --- 2. Innvandrerstatus: innvandrer (B) mot alle andre ---
import fdb/BEFOLKNING_INVKAT as invkat

textblock
# Tid til død for bosatte 70 år og eldre, 2016–2025

Bosatte 70 år og eldre 1.1.2016, fulgt til 1.1.2026. Hendelsen er død. Personer som utvandret, er
sensurert 1.1. det året de først står som utvandret. Tallene er støylagt av microdata.no, og celler med
1–4 vises som 0.

## 1. Innvandringskategori i populasjonen
Personer uten innvandringskategori («ukjent») tas ut av analysen etter denne tabellen.
endblock
tabulate invkat, missing

drop if sysmiss(invkat)
generate innvandrer = 0
replace innvandrer = 1 if invkat == 'B'
define-labels innvtxt 0 'Øvrige' 1 'Innvandrere'
assign-labels innvandrer innvtxt

// --- 3. Dødsdato (tallet ÅÅÅÅMMDD) til dager siden 1970 ---
import fdb/BEFOLKNING_DOEDS_DATO as dod
generate dag_aar = int(dod/10000)
generate dag_mnd = int(dod/100) - dag_aar*100
generate dag_dag = dod - int(dod/100)*100
generate doddag = date(dag_aar, dag_mnd, dag_dag)

// --- 4. Første 1.1. som utvandret (utv_aar 0 = ikke utvandret i perioden) ---
for aar in 2017 : 2026
  let dato = $aar ++ "-01-01"
  let svar = s ++ $aar
  import fdb/BEFOLKNING_STATUSKODE $dato as $svar
end
generate utv_aar = 0
generate utv_dag = date(2026, 1, 1)
replace utv_dag = date(2017, 1, 1) if s2017 == '3' & utv_aar == 0
replace utv_aar = 2017 if s2017 == '3' & utv_aar == 0
replace utv_dag = date(2018, 1, 1) if s2018 == '3' & utv_aar == 0
replace utv_aar = 2018 if s2018 == '3' & utv_aar == 0
replace utv_dag = date(2019, 1, 1) if s2019 == '3' & utv_aar == 0
replace utv_aar = 2019 if s2019 == '3' & utv_aar == 0
replace utv_dag = date(2020, 1, 1) if s2020 == '3' & utv_aar == 0
replace utv_aar = 2020 if s2020 == '3' & utv_aar == 0
replace utv_dag = date(2021, 1, 1) if s2021 == '3' & utv_aar == 0
replace utv_aar = 2021 if s2021 == '3' & utv_aar == 0
replace utv_dag = date(2022, 1, 1) if s2022 == '3' & utv_aar == 0
replace utv_aar = 2022 if s2022 == '3' & utv_aar == 0
replace utv_dag = date(2023, 1, 1) if s2023 == '3' & utv_aar == 0
replace utv_aar = 2023 if s2023 == '3' & utv_aar == 0
replace utv_dag = date(2024, 1, 1) if s2024 == '3' & utv_aar == 0
replace utv_aar = 2024 if s2024 == '3' & utv_aar == 0
replace utv_dag = date(2025, 1, 1) if s2025 == '3' & utv_aar == 0
replace utv_aar = 2025 if s2025 == '3' & utv_aar == 0
replace utv_dag = date(2026, 1, 1) if s2026 == '3' & utv_aar == 0
replace utv_aar = 2026 if s2026 == '3' & utv_aar == 0

// --- 5. Hendelse og tid ---
// Død i perioden teller bare hvis den skjer før personen er sensurert ved utvandring
generate dod_i_perioden = 0
replace dod_i_perioden = 1 if !sysmiss(dod) & dod >= 20160101 & dod < 20260101
generate sensur = 0
replace sensur = 1 if utv_aar > 0 & dod_i_perioden == 0
replace sensur = 1 if utv_aar > 0 & dod_i_perioden == 1 & doddag >= utv_dag
generate hendelse = dod_i_perioden
replace hendelse = 0 if sensur == 1
// Tid i dager fra 1.1.2016 til død, utvandring eller 1.1.2026
generate dager = date(2026, 1, 1) - date(2016, 1, 1)
replace dager = doddag - date(2016, 1, 1) if hendelse == 1
replace dager = utv_dag - date(2016, 1, 1) if sensur == 1
generate aar = dager / 365.25

// Kontroll: står som død 1.1.2026 uten dødsdato i perioden (bør være svært få)
generate dod_uten_dato = 0
replace dod_uten_dato = 1 if s2026 == '5' & dod_i_perioden == 0

// --- 6. Beskrivende tabeller ---
textblock
## 2. Død og sensurering etter innvandrerstatus
`hendelse` = 1 er død i perioden. `sensur` = 1 er sensurert ved utvandring. Antall personer.
endblock
tabulate hendelse innvandrer, missing
tabulate sensur innvandrer, missing

textblock
## 3. Kontroll: død per 1.1.2026 uten dødsdato i perioden
Bør være nær 0. Er tallet stort, mangler dødsdatoer, og overlevelsen blir for god.
endblock
tabulate dod_uten_dato innvandrer, missing

textblock
## 4. Alder 1.1.2016 etter innvandrerstatus
Gruppene har ulik aldersfordeling, så de ujusterte kurvene i tabell 6 og figur 7 sammenligner ikke like
grupper. Gjennomsnitt er winsorisert av microdata.no.
endblock
tabulate innvandrer, summarize(alder) mean freq

textblock
## 5. Andel menn etter innvandrerstatus (radprosent)
endblock
tabulate innvandrer kjonn, missing rowpct

textblock
## 6. Kaplan-Meier: overlevelse etter innvandrerstatus (tid i år)
microdata.no viser ikke Kaplan-Meier-grafen, bare nøkkeltallene: hendelsesrate (døde per personår),
og tiden der 75 %, 50 % og 25 % fortsatt lever. Ujustert for alder og kjønn.
endblock
kaplan-meier hendelse aar, by(innvandrer)

textblock
## 7. Weibull: estimerte overlevelseskurver etter innvandrerstatus (tid i år)
Glattet, parametrisk kurve. Viser trenden, ikke de observerte endringene. Ujustert for alder og kjønn.
endblock
weibull hendelse aar, by(innvandrer)

// --- 7. Cox-regresjon ---
textblock
## 8. Cox-regresjon: risiko for død, koeffisienter
Tid i dager. Justert for alder (per år) og kjønn. Negativ koeffisient for innvandrer betyr lavere
dødsrisiko (lengre tid til død) enn øvrige på samme alder og kjønn. Alder er winsorisert av microdata.no.
endblock
cox hendelse dager innvandrer alder mann

textblock
## 9. Cox-regresjon: hazardrater
Samme modell med hazardrater (exp av koeffisienten). Under 1 = lavere risiko. Standardfeil vises ikke
her, men konfidensintervallet.
endblock
cox hendelse dager innvandrer alder mann, hazard

citation
```
