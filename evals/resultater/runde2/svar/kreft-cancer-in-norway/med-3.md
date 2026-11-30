# kreft-cancer-in-norway: med, kjøring 3

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-11-24, gjenopptatt 2026-11-30 etter en kvotestopp
- Skill: med, kopi av `skills/microdata-no` fra commit `b727297`

## Svar

Skriptet ligger i `skript.txt`. Det viser antall nye krefttilfeller med diagnoseår 2023, fordelt på de 48 kreftformene i Cancer in Norway og på kjønn. Skriptet er ikke kjørt i microdata.no, bare kontrollert med skillens sjekkskript (ingen feil, ingen advarsler).

**Slik er skriptet bygd opp**
- **Data:** Det bruker `require no.fhi.kreftregisteret:1` og `require no.ssb.fdb:60`. Sjekk at du har tilgang til de versjonene.
- **Utvalg:** Tilfellene hentes fra Kreftregisteret, og bare de med `S_DIAGNOSEAR == 2023` beholdes.
- **Kjønn:** Kjønn hentes fra SSB (`BEFOLKNING_KJOENN`) og kobles til tilfellene på personid.
- **Kreftform:** Kreftformen lages med skillens verktøy, med de 48 gruppene fra tabell 2.3 i Cancer in Norway 2025. Tre ting er gjort som i rapporten:
  - Leppekreft er kodet som hud på leppe (C44.0) i ICD-10-variabelen. Den hentes derfor fra ICD-O-3-topografien og legges i Leppe, ikke i Hud.
  - Kreft i bukhinnen (C48.2) hos kvinner regnes som eggstokk m.m.
  - Utvalgte godartede svulster, in situ-svulster og D45–D47 er med der rapporten tar dem med.
- **Utenfor tabellen:** Koder rapporten ikke regner som kreftform (in situ i bryst og livmorhals, C77–C79, C97 og C46 Kaposi) blir «annet» og står ikke i tabell 1.

**Tabellene**
1. Kreftform etter kjønn. Totalen nederst tilsvarer «All sites» i rapporten.
2. En kontroll: hvor mange tilfeller som er med, hvor mange som ikke er kreftform i rapporten, og hvor mange som mangler topografi, etter kjønn.

**Når du sammenligner med Cancer in Norway**
- **Tilfeller, ikke personer:** Tallene er krefttilfeller. En person kan ha flere.
- **Hvilken utgave:** Bruk tallene for 2023 i den nyeste utgaven av Cancer in Norway, eller Kreftregisterets statistikkbank (https://sb.kreftregisteret.no/). Ifølge skillens testlogg stemte alle kreftformer for 2023 med Cancer in Norway 2025 innenfor støyen. Rapporten for 2023 har lavere tall for flere kreftformer, fordi registeret er oppdatert siden.
- **Små tall:** Tallene i microdata.no er støylagt, og celler med 1–4 vises som 0. Små kreftformer kan derfor avvike noen tilfeller. Det gjelder også celler for kjønn som nesten ikke har formen, som brystkreft hos menn.
- **Det rapporten utelater:** Basalcellekarsinom er ikke skilt ut, fordi datalageret ikke hadde noen i 2023. Pagets sykdom i bryst og papillomer i urinveier er heller ikke med i rapporten, men kan ikke skilles ut her. Avvik i Bryst og Urinveier kan komme derfra.
- **Kildehenvisning:** `citation` oppgir ikke versjonene, så skriv FHI-lageret versjon 1 og SSB versjon 60 selv når du publiserer.

Jeg er et hjelpemiddel: kontroller variabler, populasjon og resultater selv. Du er ansvarlig for skriptet og resultatene. Får du en feilmelding eller tall som ikke stemmer, lim dem inn, så retter jeg skriptet.

## Skript

```
// ---------------------------------------------------------------------
// Laget med hjelp fra en KI-agent (microdata-no-hjelper). Kontroller variabler, populasjon og resultater selv: du er ansvarlig for skriptet.
// Tittel: Nye krefttilfeller i 2023 etter kreftform og kjønn, som i Cancer in Norway
// Enhet: krefttilfelle (ikke person). En person kan ha flere tilfeller.
// Populasjon: alle krefttilfeller i Kreftregisteret med diagnoseår 2023
// Kreftform: de 48 kreftformene i Cancer in Norway (tabell 2.3 i Cancer in Norway 2025),
//   laget med verktoy/kreftregisteret.py grupper --nivaa cin --kjonn kjonn --topografi topo3 --ukjent
// Variabler:
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_DIAGNOSEAR
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/P_PERSONIDMICRODATA
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_TOPOGRAFIICD10
//   https://microdata.no/discovery/variable/no.fhi.kreftregisteret/1/S_TOPOGRAFIICDO3
//   https://microdata.no/discovery/variable/no.ssb.fdb/60/BEFOLKNING_KJOENN
// Beskrivelser og koder: Kreftregisterets metadatabase, https://metadata.kreftregisteret.no
// ---------------------------------------------------------------------

require no.fhi.kreftregisteret:1 as krg
require no.ssb.fdb:60 as fdb

// --- 1. Kjønn fra SSB (persondatasett) ---
// BEFOLKNING_KJOENN er fast (FIXED) og importeres uten dato. '1' = mann, '2' = kvinne.
create-dataset personer
import fdb/BEFOLKNING_KJOENN as kjonn

// --- 2. Krefttilfeller diagnostisert i 2023 ---
// Alle FHI-variablene er faste og importeres uten dato.
create-dataset kreft
import krg/S_DIAGNOSEAR as diagaar
keep if diagaar == 2023
import krg/P_PERSONIDMICRODATA as personid
import krg/S_TOPOGRAFIICD10 as topo
// ICD-O-3-topografien (uten C, f.eks. '000') trengs for leppekreft, som er kodet som hud på leppe i ICD-10.
import krg/S_TOPOGRAFIICDO3 as topo3

// Kjønn inn i tilfellene (merge kjøres fra datasettet variabelen ligger i)
use personer
merge kjonn into kreft on personid
use kreft

// --- 3. Kreftform som i Cancer in Norway ---
// Koder som ikke er kreftform i rapporten (f.eks. in situ i bryst og livmorhals D05/D06, C77-C79 spredning,
// C97), blir 'annet' og holdes utenfor tabellene. Godartede svulster i sentralnervesystemet, in situ i
// urinveier og D45-D47 er med, som i rapporten.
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
// Basalcellekarsinom (morfologi 809x) er ikke med i rapporten. Datalageret hadde ingen i 2023 (testet), så de skilles ikke ut her.
recode kreftform ('annet' = 'annet' 'Ikke med i Cancer in Norway')

// Med i rapportens «All sites» eller ikke
generate med = '1' if !sysmiss(kreftform)
replace med = '0' if kreftform == 'annet'
replace med = '9' if sysmiss(kreftform)
define-labels medtxt '1' 'Med i Cancer in Norway' '0' 'Ikke kreftform i rapporten' '9' 'Mangler topografi'
assign-labels med medtxt

// --- 4. Tabeller ---
textblock
# Nye krefttilfeller i 2023 etter kreftform og kjønn

Tallene er **krefttilfeller** (ikke personer) med diagnoseår 2023 i Kreftregisteret (no.fhi.kreftregisteret, versjon 1),
gruppert i de 48 kreftformene i *Cancer in Norway* (tabell 2.3 i Cancer in Norway 2025). Kjønn er hentet fra SSB
(BEFOLKNING_KJOENN, versjon 60).

Tallene er støylagt av microdata.no, og celler med 1–4 vises som 0. Les 0 som «0–4», og små tall som omtrentlige.

## 1. Nye krefttilfeller i 2023 etter kreftform og kjønn
Antall tilfeller. Totalen nederst tilsvarer «All sites» i rapporten. Sammenlign med tallene for 2023 i den nyeste
utgaven av Cancer in Norway eller i Kreftregisterets statistikkbank (https://sb.kreftregisteret.no/): registeret
oppdateres, så rapporten for 2023 (utgitt 2024) har noe lavere tall for flere kreftformer.
endblock
tabulate kreftform kjonn if med == '1', missing

textblock
## 2. Kontroll: tilfeller med og uten kreftform i rapporten, 2023
Tilfellene i «Ikke kreftform i rapporten» er mest in situ-svulster (f.eks. bryst og livmorhals), og er ikke med i tabell 1.
endblock
tabulate med kjonn, missing

// --- 5. Kildehenvisning ---
// Versjoner: no.fhi.kreftregisteret 1 og no.ssb.fdb 60. citation viser ikke versjonen, så oppgi den selv.
citation
```
