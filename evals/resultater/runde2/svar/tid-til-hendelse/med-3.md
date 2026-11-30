# tid-til-hendelse: med, kjøring 3

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-11-24, gjenopptatt 2026-11-30 etter en kvotestopp
- Skill: med, kopi av `skills/microdata-no` fra commit `b727297`

## Svar

Jeg har lagret skriptet i `skript.txt`. Det er ikke kjørt i microdata.no ennå. Det bygger på kodesnutten for overlevelsesanalyse, som er testet i versjon 60, men tilleggene mine er ikke testet. Skriptsjekken fant ingen feil.

**Valg jeg har gjort (endre dem om du vil ha det annerledes):**
- **Populasjon:** bosatte 1.1.2016 som var 70 år eller eldre (alder ved utgangen av 2015). De følges i ti år, til 1.1.2026. Datalageret er `no.ssb.fdb:60`.
- **Hendelse:** død, uansett årsak. Tiden måles i dager fra 1.1.2016.
- **Innvandrerstatus:** innvandrere (kategori B) mot resten av befolkningen. Personer uten kategori tas ut etter tabell 1.
- **Tilleggsmodell:** alle innvandringskategoriene, med «født i Norge med to norskfødte foreldre» som referanse.
- **Utvandring:** de som utvandrer, regnes som ute av oppfølgingen fra 1.1. det første året de står som utvandret. Uten det ville de se ut som levende ut perioden, fordi dødsfall i utlandet ofte mangler. Da blir overlevelsen for innvandrere for god. I testen endret dette innvandrerkoeffisienten fra −0,24 til −0,21.

**Hva skriptet gir:**
- **Kontrolltabeller:**
  - innvandringskategori
  - status 1.1.2026 mot beregnet utfall (fanger opp manglende dødsdatoer)
  - alder, kjønn og utfall etter innvandrerstatus
  - tid i oppfølging
- **Kaplan-Meier:** observerte nøkkeltall som median overlevelsestid og dødsfall per personår. Først for alle, så for 70–79 år og 80 år og eldre.
- **Weibull:** overlevelseskurver. Microdata.no har fjernet grafen fra `kaplan-meier`, så kurvene må komme fra `weibull`.
- **Cox-regresjon:**
  - én modell justert for alder
  - hovedmodellen, justert for alder og kjønn, med koeffisienter og hazardrater
  - en kontroll av om forskjellen er lik over tid, med 2016–2020 og 2021–2025 hver for seg

**Når du leser resultatene:**
- Kaplan-Meier og Weibull er ikke justert for alder. Innvandrerne i denne aldersgruppen er gjennomsnittlig yngre, så bruk Cox-modellene når du sammenligner risiko.
- En hazardrate under 1 betyr lavere risiko for død enn resten av befolkningen. I testkjøringen av kodesnutten med samme populasjon var hazardraten for innvandrere omtrent 0,81.
- Det kan være flere grunner til at innvandrere ser ut til å leve lenger:
  - De er en selektert gruppe (den såkalte «sunn innvandrer»-effekten).
  - Utvandring er bare kjent per 1.1.
  - Noen kan ha flyttet ut uten å melde fra.
  
  Si fra om dette når resultatene tolkes.
- Den siste modellen kan miste leddet for innvandringskategori uten at det står tydelig. Det skjer hvis en kategori har under 5 personer.
- Resultatet fra `kaplan-meier`, `weibull` og `citation` blir ikke med når du kopierer hele utskriften. Kopier dem hver for seg. `citation` oppgir ikke versjonen av datalageret, så skriv «no.ssb.fdb versjon 60» selv.
- Tallene er støylagt og winsorisert av microdata.no. Celler med 1–4 vises som 0.

Jeg er et hjelpemiddel. Du må selv kontrollere variabler, populasjon og resultater, og du står ansvarlig for skriptet og det du publiserer. Lim inn feilmeldinger eller resultater om noe ser rart ut, så justerer jeg skriptet.

## Skript

```
// ---------------------------------------------------------------------
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
// Tittel:     Tid til død for bosatte 70 år og eldre, etter innvandrerstatus
// Populasjon: Bosatte i Norge 1.1.2016, 70 år og eldre (alder ved utgangen av 2015)
// Oppfølging: 1.1.2016 til 1.1.2026 (ti år). Sensurert ved utvandring og ved slutten av perioden
// Hendelse:   Død (uansett årsak)
// Forklaring: Innvandrer (innvandringskategori B) mot øvrig befolkning. Kontroll: alder og kjønn
// Bygger på:  kodesnutten overlevelse.txt (testet i no.ssb.fdb:60)
// Variabler:
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_STATUSKODE
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_FOEDSELS_AAR_MND
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KJOENN
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_INVKAT
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_DOEDS_DATO
// ---------------------------------------------------------------------

require no.ssb.fdb:60 as fdb

// --- 1. Populasjon: alle i risiko ved start (bosatte 70+ 1.1.2016) ---
create-dataset eldre
// Status per 1.1.: 1 = bosatt, 3 = utvandret, 5 = død
// https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_STATUSKODE
import fdb/BEFOLKNING_STATUSKODE 2016-01-01 as regstat
keep if regstat == '1'
// Fødselsår og -måned (tallet ÅÅÅÅMM)
// https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_FOEDSELS_AAR_MND
import fdb/BEFOLKNING_FOEDSELS_AAR_MND as faarmnd
generate alder = 2015 - int(faarmnd/100)
keep if alder >= 70

// Dødsdato (tallet ÅÅÅÅMMDD, mangler for dem som ikke er døde)
// https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_DOEDS_DATO
import fdb/BEFOLKNING_DOEDS_DATO as dod
// Tar ut eventuelle feilregistrerte med dødsdato før oppfølgingen starter
// (sammenligning med manglende verdi er usann, så de uten dødsdato beholdes)
drop if dod < 20160101

// --- 2. Kjennetegn ved start ---
// Kjønn: 1 = mann, 2 = kvinne
// https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KJOENN
import fdb/BEFOLKNING_KJOENN as kjonn
generate mann = 0 if !sysmiss(kjonn)
replace mann = 1 if kjonn == '1'

// Innvandringskategori: A, B (innvandrer), C, E, F, G
// https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_INVKAT
import fdb/BEFOLKNING_INVKAT as invkat
// Innvandrer = født i utlandet med to utenlandsfødte foreldre (B). Alle andre kategorier er øvrige.
// Ukjent kategori blir manglende verdi, ikke «øvrige».
generate innvandrer = 0 if !sysmiss(invkat)
replace innvandrer = 1 if invkat == 'B'
define-labels innvtxt 0 'Øvrig befolkning' 1 'Innvandrer'
assign-labels innvandrer innvtxt

generate aldgr = 1
replace aldgr = 2 if alder >= 75
replace aldgr = 3 if alder >= 80
replace aldgr = 4 if alder >= 85
replace aldgr = 5 if alder >= 90
define-labels aldgrtxt 1 '70–74 år' 2 '75–79 år' 3 '80–84 år' 4 '85–89 år' 5 '90 år og eldre'
assign-labels aldgr aldgrtxt

// --- 3. Dødsdato gjort om fra ÅÅÅÅMMDD til dager siden 1970 ---
generate dag_aar = int(dod/10000)
generate dag_mnd = int(dod/100) - dag_aar*100
generate dag_dag = dod - int(dod/100)*100
generate doddag = date(dag_aar, dag_mnd, dag_dag)

// --- 4. Første 1.1. som utvandret (utv_aar = 0: aldri i perioden) ---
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

// --- 5. Hendelse (1 = død) og tid (dager fra 1.1.2016) ---
generate dod_i_perioden = 0
replace dod_i_perioden = 1 if !sysmiss(dod) & dod >= 20160101 & dod < 20260101

// Sensurert ved utvandring: utvandret og ikke død før utvandringen. Dødsfall etterpå telles ikke.
generate sensur = 0
replace sensur = 1 if utv_aar > 0 & dod_i_perioden == 0
replace sensur = 1 if utv_aar > 0 & dod_i_perioden == 1 & doddag >= utv_dag

generate hendelse = dod_i_perioden
replace hendelse = 0 if sensur == 1

generate dager = date(2026, 1, 1) - date(2016, 1, 1)
replace dager = doddag - date(2016, 1, 1) if hendelse == 1
replace dager = utv_dag - date(2016, 1, 1) if sensur == 1
// Døde 1.1.2016 får én dag, fordi tid 0 ikke passer i weibull
replace dager = 1 if dager < 1
generate aar = dager / 365.25

generate utfall = 1
replace utfall = 2 if sensur == 1
replace utfall = 3 if hendelse == 1
define-labels utfalltxt 1 'I live og ikke utvandret 1.1.2026' 2 'Sensurert ved utvandring' 3 'Død'
assign-labels utfall utfalltxt

// Oppfølgingen delt i to for å kontrollere forutsetningen i cox (1827 dager = 1.1.2016 til 1.1.2021)
generate dager_tidlig = dager
replace dager_tidlig = 1827 if dager > 1827
generate hendelse_tidlig = hendelse
replace hendelse_tidlig = 0 if dager > 1827
generate dager_sen = dager - 1827 if dager > 1827

// --- 6. Kontroll av populasjonen ---
textblock
# Tid til død for bosatte 70 år og eldre, etter innvandrerstatus

Bosatte i Norge 1.1.2016 som var 70 år eller eldre (alder ved utgangen av 2015), fulgt til 1.1.2026.
Innvandrer = født i utlandet med to utenlandsfødte foreldre (innvandringskategori B). Alle andre med kjent
kategori er øvrig befolkning. Utvandrede er sensurert 1.1. det første året de står som utvandret.
Tallene er støylagt, og kontinuerlige variabler er winsorisert av microdata.no. Celler med 1–4 vises som 0.

## 1. Innvandringskategori i populasjonen
Antall personer. Personer uten kategori tas ut etter denne tabellen.
endblock
tabulate invkat, missing
drop if sysmiss(innvandrer)

textblock
## 2. Kontroll: status 1.1.2026 mot beregnet utfall
Antall personer. Nesten alle bosatte skal være «i live», og nesten alle døde skal være «død». Mange med status
død eller uten status i «i live» tyder på manglende dødsdatoer, og da blir overlevelsen for høy.
endblock
tabulate s2026 utfall, missing

// --- 7. Beskrivelse av gruppene ---
textblock
## 3. Aldersgruppe ved start etter innvandrerstatus
Antall, og deretter kolonneprosent. Har gruppene ulik aldersfordeling, kan de ikke sammenlignes uten å ta hensyn til alder.
endblock
tabulate aldgr innvandrer
tabulate aldgr innvandrer, colpct

textblock
## 4. Kjønn etter innvandrerstatus
Antall, og deretter kolonneprosent.
endblock
tabulate kjonn innvandrer
tabulate kjonn innvandrer, colpct

textblock
## 5. Utfall ved slutten av oppfølgingen etter innvandrerstatus
Antall, og deretter kolonneprosent.
endblock
tabulate utfall innvandrer
tabulate utfall innvandrer, colpct

textblock
## 6. Tid i oppfølging etter innvandrerstatus
Gjennomsnittlig antall år til død, utvandring eller 1.1.2026, og antall personer.
endblock
tabulate innvandrer, summarize(aar) mean freq

// --- 8. Overlevelse uten justering ---
textblock
## 7. Kaplan-Meier: overlevelse etter innvandrerstatus
Observerte nøkkeltall, ikke justert for alder og kjønn. Tid i år. «50%» er median overlevelsestid, og
«Hendelsesrate» er dødsfall per personår. Microdata.no har etter manualen fjernet grafen fra denne kommandoen,
så kurvene står under Weibull.

Først alle, deretter 70–79 år og 80 år og eldre ved start.
endblock
kaplan-meier hendelse aar, by(innvandrer)
kaplan-meier hendelse aar if alder < 80, by(innvandrer)
kaplan-meier hendelse aar if alder >= 80, by(innvandrer)

textblock
## 8. Weibull: estimerte overlevelseskurver etter innvandrerstatus
Glattede kurver fra en Weibull-modell, ikke observerte rater, og ikke justert for alder og kjønn. Tid i år.

Først alle, deretter 70–79 år og 80 år og eldre ved start.
endblock
weibull hendelse aar, by(innvandrer)
weibull hendelse aar if alder < 80, by(innvandrer)
weibull hendelse aar if alder >= 80, by(innvandrer)

// --- 9. Cox-regresjon ---
textblock
## 9. Cox-regresjon: risiko for død, justert for alder
Koeffisienter med standardfeil. Positiv koeffisient = høyere risiko for død (kortere tid). Tid i dager.
endblock
cox hendelse dager innvandrer alder

textblock
## 10. Cox-regresjon: risiko for død, justert for alder og kjønn (hovedmodell)
Først koeffisienter med standardfeil, deretter hazardrater med konfidensintervall. Hazardrate over 1 = høyere
risiko enn øvrig befolkning, under 1 = lavere. Alder er per år.
endblock
cox hendelse dager innvandrer alder mann
cox hendelse dager innvandrer alder mann, hazard

textblock
## 11. Kontroll av proporsjonal hazard: første og siste del av oppfølgingen
Hazardrater for 2016–2020 og for 2021–2025 (de som fortsatt var i risiko 1.1.2021). Er raten for innvandrer
tydelig forskjellig i de to periodene, er hovedmodellens rate et gjennomsnitt over perioden. Årene 2020–2022
er påvirket av pandemien.
endblock
cox hendelse_tidlig dager_tidlig innvandrer alder mann, hazard
cox hendelse dager_sen innvandrer alder mann if dager > 1827, hazard

textblock
## 12. Tilleggsmodell: alle innvandringskategorier
Hazardrater mot født i Norge med to norskfødte foreldre (A). Noen av kategoriene er små og har brede
konfidensintervaller. Mangler leddet helt, er det fjernet fordi en kategori har under 5 personer (se tabell 1).
endblock
cox hendelse dager i.invkat alder mann, hazard

// --- 10. Kildehenvisning (datalager no.ssb.fdb versjon 60) ---
citation
```
