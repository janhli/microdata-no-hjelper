# microdata-no-hjelper

> **Uoffisielt prosjekt.** Prosjektet er laget av Analyseseksjonen i Akershus fylkeskommune og er åpent for
> bidrag fra alle. Det er ikke tilknyttet SSB eller Sikt, som eier og drifter microdata.

En skill for AI-assistenter og kodeagenter (Claude, GitHub Copilot, Codex, Cursor, Gemini CLI og andre)
som skal skrive skript for [microdata](https://www.microdata.no/), SSB og Sikts tjeneste for
registerdata. Skillen følger det åpne [Agent Skills](https://agentskills.io/)-formatet (`SKILL.md` med
referansefiler), og verktøyene er Python-skript uten avhengigheter.

Den inneholder:

- **Verktøy som henter variabelkatalog, kodelister og brukermanual** fra microdata til din egen maskin,
  så assistenten kan søke lokalt og slå opp eksakt syntaks (se [Metadata fra microdata](#metadata-fra-microdata))
- **Fallgruver**: en felles samling feil og overraskelser fra faktiske kjøringer. [Bidra gjerne!](CONTRIBUTING.md)
- **Kodesnutter**: frittstående, kommenterte biter med teststatus (alder, innvandringskategori, utdanning, lavinntekt, mor–barn-kobling osv.)

Skillen kjører ingenting i microdata. Assistenten skriver skriptet, du kjører det og limer inn
resultatet eller feilmeldingen.

## Ansvar

Skillen og KI-agenten er hjelpemidler, ikke kvalitetssikring. Agenten kan velge feil variabel, populasjon
eller periode, og resultatene kan se rimelige ut selv om de er feil. Det er du som bruker som er ansvarlig
for skriptet, for å kontrollere variabler, dekning og resultater, og for hvordan resultatene brukes. At en
kodesnutt er merket «testet», betyr at den har kjørt uten feil med en gitt datalagerversjon, ikke at den er
riktig for ditt spørsmål. Skript agenten skriver, får en linje om dette øverst.

## Installasjon

Skillen er mappen [`skills/microdata-no`](skills/microdata-no). Klon repoet ett sted og lenk mappen inn
der agenten din leter etter skills. Med en lenke (ikke kopi) får du endringene med `git pull`.

```
git clone https://github.com/janhli/microdata-no-hjelper.git
```

**GitHub Copilot (VS Code, CLI), Codex, Cursor og Gemini CLI** leser alle personlige skills fra
`~/.agents/skills/`:

```
# macOS / Linux
mkdir -p ~/.agents/skills
ln -s "$PWD/microdata-no-hjelper/skills/microdata-no" ~/.agents/skills/microdata-no

# Windows (cmd, ingen administratorrettigheter trengs)
mkdir "%USERPROFILE%\.agents\skills"
mklink /J "%USERPROFILE%\.agents\skills\microdata-no" "%CD%\microdata-no-hjelper\skills\microdata-no"
```

For ett prosjekt i stedet: lenk mappen til `.agents/skills/microdata-no` i prosjektet. Agentene har i
tillegg egne mapper (`~/.copilot/skills`, `~/.cursor/skills`, `~/.gemini/skills`, `.github/skills`).
I Gemini CLI må skills foreløpig slås på i innstillingene. Sjekk at skillen er funnet med `/skills`.

**Claude Code:**

```
/plugin marketplace add janhli/microdata-no-hjelper
/plugin install microdata-no@microdata-no-hjelper
```

Eller lenk mappen til `~/.claude/skills/microdata-no` som over. Pluginen installerer bare mappen
`skills/microdata-no`, ikke testene, evalueringene eller testloggen.

**claude.ai:** Last ned repoet, pakk mappen `skills/microdata-no` som zip og last den opp under
Settings → Capabilities → Skills.

**Agenter uten støtte for skills:** Legg en linje i prosjektets `AGENTS.md` (eller tilsvarende
instruksjonsfil) om at agenten skal lese `<sti>/skills/microdata-no/SKILL.md` når den skriver skript
for microdata. Se [`AGENTS.md`](AGENTS.md) i dette repoet for et eksempel.

Skillen bruker bare lesing av filer, søk og Python 3 (standardbiblioteket), så den virker i alle
agenter som kan det.

Første gang skillen brukes, henter agenten metadataene fra microdata (ca. 6 minutter, trenger nett).
Du kan også gjøre det selv på forhånd:

```
cd microdata-no-hjelper/skills/microdata-no
python verktoy/hent_metadata.py
```

### Oppdatere skillen

Skillen har ikke versjonsnummer. Hver endring på GitHub er en ny versjon. Ingen agent henter endringene
av seg selv uten at du har slått det på:

| Installert som | Slik oppdaterer du |
|---|---|
| Klonet repo med lenke (`~/.agents/skills`, `~/.claude/skills`) | `git pull` i repoet. Gjelder fra neste økt |
| Plugin i Claude Code | `claude plugin update microdata-no@microdata-no-hjelper`, eller slå på automatisk oppdatering under `/plugin` → Marketplaces. En oppdatering kan fjerne de hentede metadataene, og da henter agenten dem på nytt |
| Kopi av mappen, eller zip på claude.ai | Last ned på nytt og bytt ut mappen (eller last opp zip-filen på nytt) |

## Metadata fra microdata

Brukermanualen og variabelmetadataene i microdata er åndsverk som tilhører SSB og Sikt, og de har
foreløpig ingen åpen lisens. De er også autoritative kilder. Derfor ligger de ikke i dette repoet. Hver bruker
henter dem selv fra de åpne sidene til `skills/microdata-no/metadata/` på egen maskin, der git
ignorerer dem (se [`.gitignore`](.gitignore)). Ikke del de hentede filene videre, og ikke commit dem.

Henting og oppdatering (bare standardbiblioteket i Python er nødvendig):

```
cd skills/microdata-no
python verktoy/hent_metadata.py           # det som mangler eller er endret (--alle: alt på nytt, ca. 6 min)
```

`hent_metadata.py` kjører `hent_variabler.py` og `hent_manual.py`. Når microdata får ny datalagerversjon,
henter du på nytt. Ved tvil om en variabel eller kommando er det de offisielle sidene som gjelder.

**claude.ai:** zip-filen kan ikke inneholde metadataene. Kjør `hent_metadata.py` lokalt før du pakker mappen,
bare til eget bruk.

## Bidrag og vedlikehold

Alle kan foreslå endringer, men en liten gruppe vedlikeholdere godkjenner dem. Innholdet havner i
agentsesjonen til alle som bruker skillen, så alt gjennomgås før det flettes inn. Se
[CONTRIBUTING.md](CONTRIBUTING.md).

Vedlikeholdere står i [`.github/CODEOWNERS`](.github/CODEOWNERS).

## Kilder og kreditering

- Variabelmetadata og manual: [microdata](https://microdata.no/) (SSB og Sikt). Innholdet tilhører
  dem. Det ligger ikke i repoet, men hentes av hver bruker fra de åpne sidene (se over). Brukermanualen har
  fra desember 2026 lisensen [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)
  ([lisens](https://microdata.no/manual/lisens)). Variabelmetadataene har ingen oppgitt lisens.
- Kreftformer og verdier for `no.fhi.kreftregisteret`: Kreftregisterets metadatabase
  [ELVIS](https://metadata.kreftregisteret.no) (FHI), hentet med `verktoy/kreftregisteret.py hent`.
- Kreftformene i Cancer in Norway (`metadata/fhi/kreftregisteret/cancer_in_norway.csv`): tabell 2.3 i
  [Cancer in Norway 2025](https://www.fhi.no/publ/2026/cancer-in-norway-2025/) (FHI), skrevet av fra gjengivelsen på
  [fhi.no](https://fhi.no/is/ncd/dodelighet-sykelighet/kreft).
- Kommune-, region-, grunnkrets- og næringskoder: [SSB Klass](https://www.ssb.no/klass/).
- Kodeeksempler: [JOSliper/Microdata-skript](https://github.com/JOSliper/Microdata-skript) (Trøndelag)
  er bare lenket til, ikke kopiert (repoet har ingen lisens).

## Lisens

Koden og teksten som er skrevet for prosjektet (verktøy, kodesnutter, fallgruver, `SKILL.md`, tester), har
[MIT-lisens](LICENSE). Lisensen gjelder ikke innholdet som er hentet fra andre kilder til
`skills/microdata-no/metadata/` (se over), eller metadataene og manualen fra microdata, som hver bruker henter
selv. Det tilhører eierne.
