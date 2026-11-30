# kreft-cancer-in-norway: med, kjøring 2

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-11-24, gjenopptatt 2026-11-30 etter en kvotestopp
- Skill: med, kopi av `skills/microdata-no` fra commit `b727297`

## Svar

Skriptet ligger i `skript.txt`. Det er ikke kjørt i microdata.no ennå. Skriptsjekken fant ingen feil.

**Hva skriptet gjør**
- Det henter alle krefttilfeller fra Kreftregisteret (`no.fhi.kreftregisteret:1`) og beholder dem med diagnoseår 2023.
- Enheten er krefttilfelle, ikke person, som i Cancer in Norway. En person med to kreftformer telles altså to ganger.
- Kjønn hentes fra SSB (`no.ssb.fdb:60`, `BEFOLKNING_KJOENN`) og kobles på tilfellene med personnøkkelen.
- Kreftformene er de 48 gruppene i Cancer in Norway, laget med `kreftregisteret.py grupper --nivaa cin`. Tre regler trenger mer enn ICD-10-koden:
  - Leppekreft er kodet som hud på leppe i ICD-10. Den hentes derfor fra ICD-O-3-topografien, ellers havner om lag 90 leppekrefter under hudkreft.
  - Kreft i bukhinnen (C48.2) hos kvinner legges til eggstokk m.m.
  - Basalcellekarsinom skilles ut og holdes utenfor.
- Det gir to tabeller:
  1. Hvor mange tilfeller som er med i sammenligningen, og hvor mange som holdes utenfor. Utenfor er det som ikke er kreftform i rapporten (f.eks. spredning C77–C79, C97, in situ utenom urinveier), basalcellekarsinom og tilfeller uten topografi.
  2. Krefttilfeller etter kreftform og kjønn. Totalen tilsvarer «All sites» i rapporten.

**Valg jeg har gjort**
- **Hvilke tall du bør sammenligne med:** tabell 4.5–4.6 i Cancer in Norway 2025, eller Kreftregisterets statistikkbank (https://sb.kreftregisteret.no/). Rapporten for 2023 (utgitt i 2024) har lavere tall for flere kreftformer, fordi registeret er oppdatert siden.
- **Hvilke tilfeller som telles:** rapportens egen avgrensning, ikke bare ondartede svulster. Den tar med noen godartede svulster og in situ-tilfeller (i sentralnervesystemet, urinveiene og endokrine kjertler).
- **Kjønn:** kjønn er satt til 1 = mann og 2 = kvinne. Tilfeller uten kjønn vises i en egen kolonne.
- **Versjoner:** skriptet bruker SSB-versjon 60 og Kreftregisteret versjon 1. Endre `require`-linjene øverst hvis du har tilgang til andre versjoner.

**Det du bør vite når du sammenligner**
- Alle tall har støy på ±5, og celler med 1–4 vises som 0. En 0 betyr altså «0–5».
- Totalene får sin egen støy, så de stemmer ikke alltid med summen av cellene. For små kreftformer, som morkake og autonome nervesystem, er avvikene derfor relativt store.
- Pagets sykdom i bryst og papillomer i urinveier er ikke med i rapporten, men kan ikke skilles ut her. Bryst og urinveier kan derfor ligge litt høyere enn i rapporten.
- `citation` nederst kommer ikke med når du kopierer hele utskriften. Kopier det resultatet for seg. Versjonene står ikke i kildehenvisningen, så oppgi dem selv.

Skriptet er laget med hjelp fra en KI-agent. Den er et hjelpemiddel: du må selv kontrollere variabler, populasjon og resultater, og du står ansvarlig for skriptet og tallene. Får du en feilmelding eller tall som skiller seg tydelig fra rapporten, lim dem inn, så justerer jeg skriptet.

## Skript

```
// ---------------------------------------------------------------------
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
// Tittel: Nye krefttilfeller i 2023 etter kreftform og kjønn, gruppert som i Cancer in Norway
// Populasjon: alle krefttilfeller i Kreftregisteret med diagnoseår 2023 (enheten er krefttilfelle, ikke person)
// Variabler:
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_DIAGNOSEAR
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/P_PERSONIDMICRODATA
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_TOPOGRAFIICD10
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_TOPOGRAFIICDO3
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_MORFOLOGIICDO3
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KJOENN
// Kreftformene er de 48 i Cancer in Norway (tabell 2.3 i Cancer in Norway 2025), laget med
// verktoy/kreftregisteret.py grupper --nivaa cin --kjonn kjonn --topografi topo3 --morfologi morf --ukjent
// ---------------------------------------------------------------------

// Spør om versjonene som er tilgjengelige i analysemiljøet (kan ligge en bak metadatasidene)
require no.ssb.fdb:60 as fdb
require no.fhi.kreftregisteret:1 as krg

// --- 1. Kjønn fra SSB (fast variabel, importeres uten dato) ---
create-dataset personer
import fdb/BEFOLKNING_KJOENN as kjonn

// --- 2. Krefttilfeller diagnostisert i 2023 ---
create-dataset kreft
import krg/S_DIAGNOSEAR as diagaar
keep if diagaar == 2023
import krg/P_PERSONIDMICRODATA as personid
import krg/S_TOPOGRAFIICD10 as topo
import krg/S_TOPOGRAFIICDO3 as topo3
import krg/S_MORFOLOGIICDO3 as morf

// Kjønn kobles inn i krefttilfellene (merge kjøres fra datasettet kjonn ligger i)
use personer
merge kjonn into kreft on personid
use kreft

// --- 3. Kreftform som i Cancer in Norway ---
// S_TOPOGRAFIICD10 -> kreftform som i Cancer in Norway (48 kreftformer, tabell 2.3 i Cancer in Norway 2025, gjengitt på fhi.no).
// 587 av 895 koder i kodelisten er kreftform. Fire tegn avgjør: C000 C001 C002 C003 C004 C005 C006 C008 C009 C051 C052 C570 C571 C572 C573 C574 C577 C578 C579 D352 D353 D354 D443 D444 D445.
// C-koder som ikke er kreftform i rapporten, står som annet: C46 C77 C78 C79 C97 (C46 Kaposi er ført under organet, C77-C79 er spredning, C97 flere svulster)
generate kreftform = 'annet' if !sysmiss(topo)
replace kreftform = substr(topo, 1, 3) if inlist(substr(topo, 1, 3), 'C00', 'C01', 'C02', 'C03', 'C04', 'C05', 'C06', 'C07', 'C08', 'C09', 'C10', 'C11', 'C12', 'C13', 'C14', 'C15', 'C16', 'C17', 'C18', 'C19', 'C20', 'C21', 'C22', 'C23', 'C24', 'C25', 'C26', 'C30', 'C31', 'C32', 'C33', 'C34', 'C37', 'C38', 'C39', 'C40', 'C41', 'C43', 'C44', 'C45', 'C47', 'C48', 'C49', 'C50', 'C51', 'C52', 'C53', 'C54', 'C55', 'C56', 'C57', 'C58', 'C60', 'C61', 'C62', 'C63', 'C64', 'C65', 'C66', 'C67', 'C68', 'C69', 'C70', 'C71', 'C72', 'C73', 'C74', 'C75', 'C76', 'C80', 'C81', 'C82', 'C83', 'C84', 'C85', 'C86', 'C88', 'C90', 'C91', 'C92', 'C93', 'C94', 'C95', 'C96', 'D09', 'D18', 'D32', 'D33', 'D41', 'D42', 'D43', 'D45', 'D46', 'D47')
replace kreftform = substr(topo, 1, 4) if inlist(substr(topo, 1, 4), 'C000', 'C001', 'C002', 'C003', 'C004', 'C005', 'C006', 'C008', 'C009', 'C051', 'C052', 'C570', 'C571', 'C572', 'C573', 'C574', 'C577', 'C578', 'C579', 'D352', 'D353', 'D354', 'D443', 'D444', 'D445')
// Leppekreft er kodet som hud på leppe (C43.0/C44.0) i ICD-10. ICD-O-3-topografien (topo3, uten C) viser leppen, som rapporten regner som leppe eller munnhule.
replace kreftform = 'C00' if inlist(substr(topo, 1, 3), 'C43', 'C44') & inlist(substr(topo3, 1, 3), '000', '001', '002', '006', '009')
replace kreftform = 'C02-06' if inlist(substr(topo, 1, 3), 'C43', 'C44') & inlist(substr(topo3, 1, 3), '003', '004', '005', '008')
recode kreftform ('C000' 'C001' 'C002' 'C006' 'C009' = 'C00' 'Leppe') ('C003' 'C004' 'C005' 'C008' 'C02' 'C03' 'C04' 'C05' 'C06' = 'C02-06' 'Munnhule') ('C07' 'C08' = 'C07-08' 'Spyttkjertler') ('C01' 'C051' 'C052' 'C09' 'C10' 'C14' = 'C09-10,C01,C14' 'Oropharynx') ('C12' 'C13' = 'C12-13' 'Hypopharynx') ('C19' 'C20' = 'C19-20' 'Endetarm og rektosigmoid') ('C23' 'C24' = 'C23-24' 'Galleblære og galleganger') ('C30' 'C31' = 'C30-31' 'Nese, mellomøre og bihuler') ('C33' 'C34' = 'C33-34' 'Lunge og luftrør') ('C37' 'C74' 'C75' 'D352' 'D353' 'D354' 'D443' 'D444' 'D445' = 'C37,C74-75' 'Andre endokrine kjertler')
recode kreftform ('C39' 'C76' 'C80' = 'C39,C76-80' 'Andre eller uspesifiserte') ('C40' 'C41' = 'C40-41' 'Knokler og leddbrusk') ('C48' 'C49' = 'C48-49' 'Bløtvev') ('C51' 'C52' 'C57' 'C577' 'C578' 'C579' = 'C51-52,C57.7-9' 'Andre kvinnelige kjønnsorganer') ('C56' 'C570' 'C571' 'C572' 'C573' 'C574' = 'C56,C57.0-4,C48.2' 'Eggstokk, eggleder m.m.') ('C60' 'C63' = 'C60,C63' 'Andre mannlige kjønnsorganer') ('C65' 'C66' 'C67' 'C68' 'D09' 'D41' = 'C65-68' 'Urinveier ekskl. nyre') ('C70' 'C71' 'C72' 'D18' 'D32' 'D33' 'D42' 'D43' = 'C70-72' 'Sentralnervesystemet')
recode kreftform ('C82' 'C83' 'C84' 'C85' 'C86' 'C96' = 'C82-86,C96' 'Non-Hodgkin lymfom') ('C91' 'C92' 'C93' 'C94' 'C95' 'D45' 'D46' 'D47' = 'C91-95' 'Leukemi')
recode kreftform ('C00' = 'C00' 'Leppe') ('C11' = 'C11' 'Nasopharynx') ('C15' = 'C15' 'Spiserør') ('C16' = 'C16' 'Magesekk') ('C17' = 'C17' 'Tynntarm') ('C18' = 'C18' 'Tykktarm') ('C21' = 'C21' 'Anus') ('C22' = 'C22' 'Lever') ('C25' = 'C25' 'Bukspyttkjertel') ('C26' = 'C26' 'Andre fordøyelsesorganer') ('C32' = 'C32' 'Strupehode og strupelokk') ('C38' = 'C38' 'Hjerte, mediastinum og pleura') ('C43' = 'C43' 'Melanom i hud') ('C44' = 'C44' 'Hudkreft ekskl. melanom') ('C45' = 'C45' 'Mesoteliom') ('C47' = 'C47' 'Autonome nervesystem') ('C50' = 'C50' 'Bryst') ('C53' = 'C53' 'Livmorhals') ('C54' = 'C54' 'Livmorlegeme') ('C55' = 'C55' 'Livmor, uspesifisert') ('C58' = 'C58' 'Morkake') ('C61' = 'C61' 'Prostata') ('C62' = 'C62' 'Testikkel') ('C64' = 'C64' 'Nyre ekskl. nyrebekken') ('C69' = 'C69' 'Øye') ('C73' = 'C73' 'Skjoldbruskkjertel') ('C81' = 'C81' 'Hodgkin lymfom') ('C88' = 'C88' 'Immunoproliferativ sykdom') ('C90' = 'C90' 'Myelomatose')
// C48.2 (bukhinnen) hos kvinner er eggstokk m.m. (kjonn == '2' er kvinne, som i BEFOLKNING_KJOENN).
replace kreftform = 'C56,C57.0-4,C48.2' if substr(topo, 1, 4) == 'C482' & kjonn == '2'
// Basalcellekarsinom (morfologi 809x) er ikke med i noen kreftform i rapporten.
replace kreftform = 'basal' if substr(morf, 1, 3) == '809' & !sysmiss(kreftform)
recode kreftform ('basal' = 'basal' 'Basalcellekarsinom (ikke med i Cancer in Norway)')
replace kreftform = 'mangler' if sysmiss(topo)

// Tilfeller som er med i rapportens «All sites» (alle unntatt 'annet', 'basal' og manglende topografi)
generate omfang = '1'
replace omfang = '2' if inlist(kreftform, 'annet', 'basal', 'mangler')
define-labels omfangtxt '1' 'Med i Cancer in Norway' '2' 'Ikke med (annet, basalcelle, mangler)'
assign-labels omfang omfangtxt

// --- 4. Tabeller ---
textblock
# Nye krefttilfeller i 2023 etter kreftform og kjønn

Alle krefttilfeller i Kreftregisteret (FHI) med diagnoseår 2023. Enheten er **krefttilfelle**, ikke person:
en person med to kreftformer telles to ganger, som i Cancer in Norway. Kreftformene følger rapportens
48 grupper (tabell 2.3 i Cancer in Norway 2025), med leppekreft hentet fra ICD-O-3-topografien og
bukhinne (C48.2) hos kvinner lagt til eggstokk m.m. Kjønn er hentet fra SSB (1 = mann, 2 = kvinne).

Tallene er støylagt (±5), og celler med 1–4 vises som 0. Totalene støylegges for seg og blir ikke alltid
lik summen av cellene.

## 1. Hvilke tilfeller som er med i sammenligningen
Tilfeller som ikke er kreftform i rapporten (f.eks. metastaser C77–C79, C97, in situ utenom urinveier),
basalcellekarsinom og tilfeller uten topografi holdes utenfor tabell 2.
endblock
tabulate omfang kjonn, missing

textblock
## 2. Nye krefttilfeller i 2023 etter kreftform og kjønn
Antall tilfeller. Totalen tilsvarer «All sites» i Cancer in Norway. Sammenlign med insidenstabellene for
menn og kvinner (tabell 4.5–4.6 i Cancer in Norway 2025) eller Kreftregisterets statistikkbank
(https://sb.kreftregisteret.no/). Rapporten for 2023 (Cancer in Norway 2023) har lavere tall for flere
kreftformer, fordi registeret er oppdatert siden.
endblock
tabulate kreftform kjonn if omfang == '1', missing

// --- 5. Kildehenvisning ---
// Datalagerversjoner: no.ssb.fdb 60 og no.fhi.kreftregisteret 1. Kopier citation-resultatet for seg.
citation
```
