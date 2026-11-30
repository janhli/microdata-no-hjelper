# tid-til-hendelse: med, kjøring 1

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-11-24, gjenopptatt 2026-11-30 etter en kvotestopp
- Skill: med, kopi av `skills/microdata-no` fra commit `b727297`

## Svar

Jeg har lagret skriptet i `skript.txt`. Det er ikke kjørt i microdata.no. `sjekk_skript.py` fant ingen feil. De to advarslene gjelder ikke dette skriptet: alle i populasjonen har alder, og variabelen som angir utvandringsår, mangler aldri.

**Det skriptet gjør**
- **Populasjon:** bosatte (statuskode 1) 1.1.2016 som var 70 år eller eldre ved utgangen av 2015. De følges i ti år, til 1.1.2026. Personer uten innvandringskategori eller kjønn tas ut, og antallet vises først i en tabell.
- **Hendelse:** død, ut fra `BEFOLKNING_DOEDS_DATO`. Den lagres som tallet ÅÅÅÅMMDD og gjøres om til dager før tiden regnes ut. Tiden måles i dager i `cox` og i år i `kaplan-meier` og `weibull`.
- **Sensurering:** ved utvandring, det vil si den første 1.1. personen står med statuskode 3, og ellers ved slutten av perioden. Uten dette ser innvandrernes overlevelse for god ut, fordi mange som utvandrer, mangler dødsdato.
- **Forklaringsvariabel:** innvandrer (kategori B) mot alle andre. Norskfødte med innvandrerforeldre og de med én utenlandsfødt forelder hører altså til «øvrige».
- **Analysene:**
  - Kontrolltabeller for innvandringskategori og for statuskode mot dødsdato.
  - Aldersfordeling og utfall (død, utvandret, i live) for hver gruppe.
  - Kaplan-Meier for alle, og for hver aldersgruppe (70–74, 75–79, 80–84 og 85 år og over), så sammenligningen blir omtrent justert for alder.
  - En Weibull-graf.
  - Cox-modeller uten og med alder, og hovedmodellen med hazardrater. Hovedmodellen har innvandrer, alder og kjønn.
  - Til slutt en enkel sjekk av om forskjellen er lik over tid: én Cox-modell for 2016–2020 og én for 2021–2025.

**Valg jeg har gjort, som du kan endre**
- **Datalagerversjon:** `no.ssb.fdb:60`. Bytt i `require` hvis du har tilgang til en annen versjon.
- **Periode:** 2016–2025. Endres oppstartsåret, må årene i løkken og datoene endres tilsvarende.
- **Innvandrerstatus:** to grupper. Grupper med få personer i 70+, for eksempel norskfødte med innvandrerforeldre, gir usikre tall og kan bli fjernet fra modellen.

**Når du leser resultatene**
- Kaplan-Meier gir bare nøkkeltall. microdata.no viser ikke lenger grafen, så kurvene kommer fra `weibull`. De er estimert og ikke observert.
- Innvandrerne i denne aldersgruppen er yngre enn resten, så de ujusterte tallene blander alder med innvandrerstatus. Tolk Cox-modellen med alder.
- Cox-koeffisientene gjelder risiko per tidsenhet. En negativ koeffisient, eller en hazardrate under 1, betyr lavere dødsrisiko enn for «øvrige». Med `hazard` vises konfidensintervall, men ikke standardfeil, så begge variantene er med.
- Utvandring er bare kjent per 1.1. Personer som har flyttet uten å melde fra, eller som dør i utlandet uten registrert dødsdato, kan fortsatt gjøre at innvandrernes dødelighet ser for lav ut. Det samme gjør at innvandrere som blir i Norge, ofte er friskere enn andre («healthy migrant»-effekten). Begge deler bør nevnes i tolkningen.
- Tellinger er støylagt, celler med 1–4 vises som 0, og alder blir winsorisert.
- **Til sammenligning:** kodesnutten skriptet bygger på, er testet på samme populasjon. Den ga innvandrerkoeffisient −0,209, altså hazardrate 0,81, justert for alder og kjønn. Uten sensurering ved utvandring ble den −0,242. Resultatet ditt bør ligge i nærheten.

`citation` står nederst. Den viser ikke datalagerversjonen, så oppgi versjon 60 selv. Den blir heller ikke med når du kopierer hele utskriften, så kopier den for seg.

Jeg er et hjelpemiddel: kontroller variabler, populasjon og resultater selv. Du er ansvarlig for skriptet og resultatene.

## Skript

```
// ---------------------------------------------------------------------
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
// Tittel:     Tid til død for bosatte 70 år og eldre, etter innvandrerstatus
// Populasjon: Bosatte (statuskode 1) 1.1.2016 som var 70 år eller eldre ved utgangen av 2015.
//             Fulgt til 1.1.2026 (ti år).
// Hendelse:   Død (BEFOLKNING_DOEDS_DATO) i perioden.
// Sensurering: Utvandring (første 1.1. med statuskode 3) og slutten av perioden (1.1.2026).
// Forklaringsvariabel: innvandrer (BEFOLKNING_INVKAT = B) mot resten av befolkningen.
// Kontrollvariabler i cox: alder og kjønn.
// Variabler:
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_STATUSKODE
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_FOEDSELS_AAR_MND
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KJOENN
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_INVKAT
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_DOEDS_DATO
// Bygger på kodesnutten overlevelse.txt (testet i versjon 60, november 2026).
// ---------------------------------------------------------------------

// Bytt versjon hvis analysemiljøet ditt har en annen
require no.ssb.fdb:60 as fdb

// --- 1. Populasjon: bosatte 70 år og eldre 1.1.2016 ---
create-dataset eldre
import fdb/BEFOLKNING_STATUSKODE 2016-01-01 as regstat
keep if regstat == '1'
import fdb/BEFOLKNING_FOEDSELS_AAR_MND as faarmnd
// Alder ved utgangen av 2015, som i Statistikkbanken for 1.1.2016
generate alder = 2015 - int(faarmnd/100)
keep if alder >= 70

// Aldersgrupper til tabeller og Kaplan-Meier per gruppe
generate aldgr = 4
replace aldgr = 1 if alder < 75
replace aldgr = 2 if alder >= 75 & alder < 80
replace aldgr = 3 if alder >= 80 & alder < 85
define-labels aldgrtxt 1 '70–74 år' 2 '75–79 år' 3 '80–84 år' 4 '85 år og over'
assign-labels aldgr aldgrtxt

// Kjønn: 1 = mann, 0 = kvinne, manglende forblir manglende
import fdb/BEFOLKNING_KJOENN as kjonn
generate mann = 0 if kjonn == '2'
replace mann = 1 if kjonn == '1'

// Innvandrerstatus: 1 = innvandrer (B), 0 = alle andre kategorier, manglende forblir manglende
import fdb/BEFOLKNING_INVKAT as invkat
generate innvandrer = 0 if !sysmiss(invkat)
replace innvandrer = 1 if invkat == 'B'
define-labels innvtxt 0 'Øvrige' 1 'Innvandrere'
assign-labels innvandrer innvtxt

// --- 2. Dødsdato: tallet ÅÅÅÅMMDD gjøres om til dager siden 1970 ---
import fdb/BEFOLKNING_DOEDS_DATO as dod
generate dag_aar = int(dod/10000)
generate dag_mnd = int(dod/100) - dag_aar*100
generate dag_dag = dod - int(dod/100)*100
generate doddag = date(dag_aar, dag_mnd, dag_dag)

// --- 3. Første 1.1. personen står som utvandret (utv_aar 0 = ikke utvandret i perioden) ---
for aar in 2017 : 2026
  let dato = $aar ++ "-01-01"
  let svar = s ++ $aar
  import fdb/BEFOLKNING_STATUSKODE $dato as $svar
end
// Faste datoer i hver linje, så date() ikke regnes ut for år 0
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

// --- 4. Hendelse og tid ---
// Død i perioden 1.1.2016–31.12.2025 (sammenligning direkte på tallet ÅÅÅÅMMDD)
generate dod_i_perioden = 0
replace dod_i_perioden = 1 if !sysmiss(dod) & dod >= 20160101 & dod < 20260101
// Sensurert ved utvandring: utvandret og ikke død, eller død etter utvandringen
generate sensur = 0
replace sensur = 1 if utv_aar > 0 & dod_i_perioden == 0
replace sensur = 1 if utv_aar > 0 & dod_i_perioden == 1 & doddag >= utv_dag
generate hendelse = dod_i_perioden
replace hendelse = 0 if sensur == 1
// Tid i dager fra 1.1.2016 til død, utvandring eller 1.1.2026
generate dager = date(2026, 1, 1) - date(2016, 1, 1)
replace dager = doddag - date(2016, 1, 1) if hendelse == 1
replace dager = utv_dag - date(2016, 1, 1) if sensur == 1
// Død 1.1.2016 gir tid 0. Gis en halv dag, så parametriske modeller (weibull) ikke får tid 0
replace dager = 0.5 if dager == 0
generate aar = dager / 365.25

// Utfall i tre kategorier, til tabellene
generate utfall = 3
replace utfall = 1 if hendelse == 1
replace utfall = 2 if sensur == 1
define-labels utfalltxt 1 'Død' 2 'Utvandret (sensurert)' 3 'I live og bosatt 1.1.2026'
assign-labels utfall utfalltxt

// --- 5. Kontroller ---
textblock
# Tid til død for bosatte 70 år og eldre, etter innvandrerstatus

Bosatte 70 år og eldre 1.1.2016, fulgt til 1.1.2026. Hendelsen er død. Personer som utvandret,
er sensurert 1.1. det året de først står som utvandret, og de andre er sensurert 1.1.2026.
Innvandrere er personer født i utlandet av to utenlandsfødte foreldre (innvandringskategori B). Alle
andre kategorier er «øvrige». Tellinger er støylagt, og celler med 1–4 vises som 0.

## 1. Innvandringskategori i populasjonen
Kontroll av kodene. Personer uten innvandringskategori (rad uten verdi) tas ut før analysen.
endblock
tabulate invkat, missing

textblock
## 2. Statuskode 1.1.2026 etter død i perioden
Kontroll: de som har dødsdato i perioden, bør stå som døde (5). Står mange med status 5 uten dødsdato
(død_i_perioden = 0), mangler dødsdatoen for dem, og de regnes som i live.
endblock
tabulate s2026 dod_i_perioden, missing

// Analysepopulasjonen: uten manglende innvandrerstatus eller kjønn
keep if !sysmiss(innvandrer) & !sysmiss(mann)

textblock
## 3. Aldersfordeling etter innvandrerstatus (kolonneprosent)
Innvandrerne i denne aldersgruppen er gjennomgående yngre. Ujusterte sammenligninger (tabell 4 og
Kaplan-Meier for alle) blander derfor forskjellen i alder med forskjellen mellom gruppene.
endblock
tabulate aldgr innvandrer, colpct

textblock
## 4. Utfall i oppfølgingen etter innvandrerstatus
Antall, og kolonneprosent under. Andelen døde er ikke justert for alder eller for ulik oppfølgingstid.
endblock
tabulate utfall innvandrer
tabulate utfall innvandrer, colpct

// --- 6. Kaplan-Meier: nøkkeltall (grafen vises ikke lenger i microdata.no) ---
textblock
## 5. Kaplan-Meier for alle, etter innvandrerstatus (år)
Ujustert. «Hendelsesrate» er døde per personår. «50%» er median overlevelsestid i år (vises bare
hvis over halvparten dør i perioden).
endblock
kaplan-meier hendelse aar, by(innvandrer)

textblock
## 6. Kaplan-Meier etter innvandrerstatus, 70–74 år
Innenfor en aldersgruppe er sammenligningen nesten justert for alder.
endblock
kaplan-meier hendelse aar if aldgr == 1, by(innvandrer)

textblock
## 7. Kaplan-Meier etter innvandrerstatus, 75–79 år
endblock
kaplan-meier hendelse aar if aldgr == 2, by(innvandrer)

textblock
## 8. Kaplan-Meier etter innvandrerstatus, 80–84 år
endblock
kaplan-meier hendelse aar if aldgr == 3, by(innvandrer)

textblock
## 9. Kaplan-Meier etter innvandrerstatus, 85 år og over
endblock
kaplan-meier hendelse aar if aldgr == 4, by(innvandrer)

textblock
## 10. Overlevelseskurver (Weibull), etter innvandrerstatus
Kurvene er estimert med en Weibull-modell og er ikke de observerte kurvene. Ujustert for alder.
endblock
weibull hendelse aar, by(innvandrer)

// --- 7. Cox-regresjon ---
textblock
## 11. Cox-regresjon: risiko for død, uten alder
Koeffisientene gjelder log-hazard: negativ koeffisient betyr lavere dødsrisiko (lengre tid til død).
Tiden er i dager. Modellen viser hvor mye av forskjellen som skyldes alder, når den sammenlignes
med modell 12.
endblock
cox hendelse dager innvandrer mann

textblock
## 12. Cox-regresjon: risiko for død, justert for alder og kjønn (hovedmodell)
Alder er i hele år 1.1.2016. Standardfeilene står her. Hazardratene (exp av koeffisienten) står
i neste tabell.
endblock
cox hendelse dager innvandrer alder mann

textblock
## 13. Hazardrater for hovedmodellen
Hazardrate under 1 betyr lavere risiko enn referansegruppen (øvrige, kvinner). Med «hazard»
vises konfidensintervallet, ikke standardfeil.
endblock
cox hendelse dager innvandrer alder mann, hazard

// --- 8. Er forskjellen lik over tid? (sjekk av proporsjonale hazarder) ---
// Første fem år: sensurer alle som lever 1.1.2021
// 1.1.2016–1.1.2021 er 1827 dager (2016 og 2020 er skuddår)
generate hendelse_f5 = hendelse
replace hendelse_f5 = 0 if dager > 1827
generate dager_f5 = dager
replace dager_f5 = 1827 if dager > 1827

textblock
## 14. Cox-regresjon, de første fem årene (2016–2020)
Alle som lever 1.1.2021, er sensurert da. Sammenlign koeffisienten for innvandrer med tabell 15.
endblock
cox hendelse_f5 dager_f5 innvandrer alder mann

textblock
## 15. Cox-regresjon, de siste fem årene (2021–2025), blant dem som levde 1.1.2021
Er koeffisienten for innvandrer omtrent den samme som i tabell 14, er antakelsen om proporsjonale
hazarder rimelig for innvandrerstatus. Alder er fortsatt alder 1.1.2016.
endblock
cox hendelse dager innvandrer alder mann if dager > 1827

// --- 9. Kildehenvisning ---
// Oppgi datalagerversjonen (no.ssb.fdb:60) selv. Citation kommer ikke med når hele utskriften kopieres.
citation
```
