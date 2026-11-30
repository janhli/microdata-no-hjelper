# kreft-cancer-in-norway: med, kjøring 1

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-11-24, gjenopptatt 2026-11-30 etter en kvotestopp
- Skill: med, kopi av `skills/microdata-no` fra commit `b727297`

## Svar

Skriptet ligger i `skript.txt`. Jeg har ikke kjørt det i microdata.no, men skillens sjekkverktøy fant ingen feil. Jeg er bare et hjelpemiddel. Kontroller selv variablene, populasjonen og resultatene, for du er ansvarlig for skriptet og tallene.

**Hva skriptet gjør**
- Det henter alle krefttilfeller i Kreftregisteret (`no.fhi.kreftregisteret:1`) med diagnoseår 2023. Enheten er krefttilfelle, ikke person, som i Cancer in Norway.
- Kjønn hentes fra SSB (`BEFOLKNING_KJOENN`, `no.ssb.fdb:60`) og kobles inn på personnøkkelen.
- Kreftformene er de 48 i Cancer in Norway 2025 (tabell 2.3), ikke Kreftregisterets egen gruppering i metadatabasen ELVIS. Rapporten har noen særregler, og skriptet følger dem:
  - Leppekreft er kodet som hud på leppe (C44.0) i ICD-10. Skriptet finner den i ICD-O-3-topografien og legger den under Leppe. Uten det havner rundt 90 tilfeller i året under hudkreft.
  - C48.2 (bukhinnen) regnes som eggstokk m.m. for kvinner og som bløtvev for menn.
  - Noen in situ-svulster og godartede svulster er med, som i rapporten: in situ i urinveiene, svulster i sentralnervesystemet og i de endokrine kjertlene, og D45–D47 under leukemi.
- Det gir to tabeller:
  1. Hvor mange tilfeller som er med i rapportens avgrensning og hvor mange som ikke er det, etter kjønn. «Ikke med» er blant annet in situ i bryst og livmorhals, andre godartede svulster og spredning.
  2. Kreftform etter kjønn. Totalen tilsvarer «All sites».

**Valg jeg gjorde**
- **Datalagerversjoner:** jeg brukte versjon 1 for Kreftregisteret og 60 for SSB. Bytt dem hvis analysemiljøet ditt har andre.
- **Ingen avgrensning på tumoratferd:** jeg brukte rapportens kodeliste, ikke bare ondartede svulster (`S_TUMORATFERD` = 3). Ellers blir totalen ikke lik rapportens.
- **Tilfeller uten kjønn:** de som ikke finnes hos SSB, vises i en egen kolonne (`missing`) i stedet for å falle ut.
- **Basalcellekarsinom:** rapporten tar det ikke med, men datalageret har ingen slike tilfeller i 2023, så skriptet skiller dem ikke ut.

**Når du sammenligner**
- Sammenlign med Cancer in Norway 2025 eller statistikkbanken (https://sb.kreftregisteret.no/). Utgaven for 2023 har lavere tall for flere kreftformer fordi registeret er oppdatert siden. Ifølge skillens testlogg traff den samme grupperingen alle kreftformene i 2023 i Cancer in Norway 2025, innenfor støyen.
- Tallene er støylagt, og celler med 1–4 vises som 0. Små kreftformer, som morkake eller mannlig brystkreft, kan derfor avvike eller vises som 0.
- Pagets sykdom i bryst og papillomer i urinveiene er ikke med i rapporten, men skriptet skiller dem ikke ut. Det kan gi små avvik for bryst og urinveier.
- `citation` oppgir ikke datalagerversjonene, så skriv dem selv når du publiserer: Kreftregisteret 1 og SSB 60.
- Kopier resultatet av `citation` for seg. Det kommer ikke med når du kopierer hele utskriften.

## Skript

```
// ---------------------------------------------------------------------
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
// Tittel: Nye krefttilfeller i 2023 etter kreftform og kjønn, gruppert som i Cancer in Norway
// Populasjon: Alle krefttilfeller i Kreftregisteret med diagnoseår 2023 (enheten er krefttilfelle, ikke person)
// Kreftform: de 48 kreftformene i Cancer in Norway 2025 (tabell 2.3), laget med
//   python verktoy/kreftregisteret.py grupper --variabel S_TOPOGRAFIICD10 --nivaa cin --var topo --kjonn kjonn --topografi topo3 --ukjent
// Variabler:
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_DIAGNOSEAR
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_TOPOGRAFIICD10
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_TOPOGRAFIICDO3
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/P_PERSONIDMICRODATA
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KJOENN
// Fasit: Kreftregisterets statistikkbank, https://sb.kreftregisteret.no/
// ---------------------------------------------------------------------

require no.fhi.kreftregisteret:1 as krg
require no.ssb.fdb:60 as fdb

// --- 1. Krefttilfeller diagnostisert i 2023 ---
// Alle FHI-variablene er faste (FIXED) og importeres uten dato.
create-dataset kreft
import krg/S_DIAGNOSEAR as diagar
keep if diagar == 2023
import krg/S_TOPOGRAFIICD10 as topo
// ICD-O-3-topografien (uten C, f.eks. '000') trengs for leppekreft, som er kodet som hud på leppe i ICD-10
import krg/S_TOPOGRAFIICDO3 as topo3
import krg/P_PERSONIDMICRODATA as personid

// --- 2. Kjønn fra SSB, koblet inn i krefttilfellene ---
create-dataset personer
import fdb/BEFOLKNING_KJOENN as kjonn
merge kjonn into kreft on personid
use kreft

// --- 3. Kreftform som i Cancer in Norway ---
// Koder som ikke er med i rapporten (f.eks. in situ i bryst og livmorhals, andre godartede svulster,
// C77-C79 spredning) blir 'annet'.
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
recode kreftform ('annet' = 'annet' 'Ikke med i Cancer in Norway')
// Basalcellekarsinom (morfologi 809x) er ikke med i rapporten. Datalageret har ingen slike i 2023
// (fallgruver_fhi), så de skilles ikke ut her.

// --- 4. Tabeller ---
textblock
# Nye krefttilfeller i 2023 etter kreftform og kjønn

Krefttilfeller i Kreftregisteret (no.fhi.kreftregisteret, versjon 1) med diagnoseår 2023. Enheten er
krefttilfelle: en person med to kreftsykdommer telles to ganger, som i Cancer in Norway. Kjønn er hentet fra
SSB (no.ssb.fdb, versjon 60). Tallene er støylagt av microdata.no, og celler med 1–4 vises som 0.

## 1. Med i Cancer in Norway eller ikke, etter kjønn
Raden «Ikke med i Cancer in Norway» er tilfeller som rapporten ikke teller (bl.a. in situ i bryst og
livmorhals, andre godartede svulster og spredning). Kolonnen uten kjønn er tilfeller som ikke fikk kjønn fra SSB.
endblock
generate imed = '1' if !sysmiss(kreftform) & kreftform != 'annet'
replace imed = '2' if kreftform == 'annet'
define-labels imedtxt '1' 'Med i Cancer in Norway (All sites)' '2' 'Ikke med i Cancer in Norway'
assign-labels imed imedtxt
tabulate imed kjonn, missing

textblock
## 2. Nye krefttilfeller i 2023 etter kreftform og kjønn
Kreftformene er de 48 i Cancer in Norway 2025 (tabell 2.3). Totalen tilsvarer «All sites» i rapporten.
Sammenlign med Cancer in Norway 2025 eller statistikkbanken (sb.kreftregisteret.no). Cancer in Norway 2023
har lavere tall for flere kreftformer, fordi registeret er oppdatert siden.
endblock
tabulate kreftform kjonn if imed == '1', missing

// --- 5. Kildehenvisning ---
// Oppgi også datalagerversjonene: no.fhi.kreftregisteret 1 og no.ssb.fdb 60.
citation
```
