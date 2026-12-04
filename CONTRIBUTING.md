# Bidra

Det viktigste bidraget er **fallgruver**: feil og overraskelser du har møtt i microdata.no som ikke
står tydelig i manualen. Én fallgruve kan spare neste person (og neste AI-assistent) for en time.

## Slik bidrar du med en fallgruve

**Enklest:** Opprett en issue med malen «Ny fallgruve». Da formulerer og legger vi den inn.

**Direkte:** Lag en pull request mot
[`skills/microdata-no/referanser/fallgruver.md`](skills/microdata-no/referanser/fallgruver.md):

1. Legg den under riktig overskrift, eller lag en ny. Gjelder den bare analyse, geografi, Klass eller FHI-data,
   legges den i temafilen (`fallgruver_analyse.md`, `fallgruver_geografi.md`, `fallgruver_klass.md` eller
   `fallgruver_fhi.md`), så hovedfilen holdes kort.
2. Bruk formatet **Symptom** (gjerne med eksakt feilmelding), **Årsak** og **Løsning**.
3. Oppgi datalagerversjon/dato hvis fallgruven kan bli utdatert (f.eks. data som mangler for siste år).
4. Hold den kort og generell. Skriv om hva som gjelder alle, ikke ditt spesifikke prosjekt.

## Slik bidrar du med en kodesnutt

Kodesnutter ligger i [`skills/microdata-no/kodesnutter/`](skills/microdata-no/kodesnutter/).

1. Kopier toppseksjonen fra en eksisterende snutt: tittel, status, variabler med kilde-URL, hva den
   lager, og fallgruver.
2. Snutten skal være **frittstående**: den har `require`, oppretter sitt eget datasett og avslutter med
   en `textblock` og en `tabulate`, så den kan limes inn og kjøres direkte.
3. Grupperinger skal alltid ha en kategori for ukjent (`sysmiss`).
4. Sett status ærlig: `testet` (kjørt alene uten feil), `testet i større skript` eller `utkast`, med
   datalagerversjon og måned.
5. Legg den inn i tabellen i `kodesnutter/README.md`, og fjern den fra ønskelisten hvis den sto der.
6. Kjør `python skills/microdata-no/verktoy/sjekk_skript.py --snutt <snutt>`. Testene gjør det samme for
   alle snuttene og feiler på det sjekken finner.

Har du kjørt en snutt som står som `utkast` eller `testet i større skript` uten feil? Send en liten
pull request som oppgraderer statuslinjen. Det er et svært nyttig bidrag.

## Resultater fra microdata.no

Aggregerte resultater fra microdata.no (antall, andeler, koeffisienter) kan legges inn i issues, pull
requests, `TESTLOGG.md` og `kodesnutter/TESTRESULTATER.md`. De er nyttige for å vise at en fallgruve eller
snutt er testet. Oppgi datalagerversjon og dato, og microdata.no som kilde, slik
[sluttbrukeravtalen og referansekravene](https://www.microdata.no/kildehenvisning) krever (kommandoen `citation`
lager teksten). Ikke legg inn opplysninger om enkeltpersoner eller lister over enheter, og ikke resultater som
er laget for å finne igjen enheter. Bakveisidentifisering er ikke tillatt etter avtalen.

Tallene hører hjemme i TESTLOGG og TESTRESULTATER. Fallgruvene beskriver regelen, uten tallene.

## Metadata og manual

Manualen og variabelmetadataene fra microdata.no ligger ikke i repoet. De tilhører SSB og Sikt og har ingen
åpen lisens, så hver bruker henter dem selv med `python verktoy/hent_metadata.py` (fra `skills/microdata-no`).
Git ignorerer dem. **Ikke commit dem, og ikke lim inn lange utdrag fra manualen i fallgruver eller snutter.**
Skriv regelen med egne ord og vis til siden på microdata.no.

Klass- og FHI-dataene i `skills/microdata-no/metadata/` committes. Grunnkretsene oppdateres hver uke av en
GitHub Action, som åpner en pull request når noe er endret. Ikke rediger filene der for hånd. Feil i
hentescriptene rettes i `skills/microdata-no/verktoy/`.

## Tester

Endrer du noe i `skills/microdata-no/verktoy/`, kjør testene fra repoets rot (ingen avhengigheter):

    python -m unittest discover -s tests

De kjøres også av GitHub Actions ved push og pull request. Testene for `klass.py` bruker SSB Klass og
hoppes over uten nett (eller med `UTEN_NETT=1`). Testene sjekker at `recode`-utskriften gir riktig
resultat slik manualen beskriver `recode`. Om microdata.no oppfører seg slik, står i
[`TESTLOGG.md`](TESTLOGG.md).

## Oppsett på GitHub (én gang, for eieren av repoet)

1. **Settings → Branches → Add branch ruleset** (eller «Add rule») for `main`:
   - Require a pull request before merging
   - Require approvals: 1
   - Require review from Code Owners
   - Block force pushes
2. **Settings → Actions → General → Workflow permissions:** velg «Read and write permissions» og kryss
   av for «Allow GitHub Actions to create and approve pull requests». Da kan den ukentlige
   metadataoppdateringen åpne pull requests (grunnkrets) og issues (endringsoversikt for metadataene fra microdata.no).
3. **Issues → Labels:** opprett etikettene `fallgruve` og `metadata`.
4. Ny vedlikeholder: gi personen rollen *Write* under Settings → Collaborators, og legg brukernavnet
   til i `CODEOWNERS`.
