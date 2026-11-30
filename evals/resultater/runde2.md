# Runde 2 (2026-11-24 og 2026-11-30): temafilene

Mål: Leser agenten riktig temafil etter at `fallgruver.md` ble delt? Fire oppgaver som skal utløse hver sin temafil,
tre kjøringer hver, **bare med skillen**. 12 underagenter (general-purpose, Claude Opus 5.5) fikk en kopi av
`skills/microdata-no` fra `b727297`, uten `evals/`. Instruksen sa «les SKILL.md og følg den» og nevnte ikke temafiler.
Alle stoppet på en kvotegrense 24. november, etter å ha lest fallgruvene, men før noe skript var skrevet. De ble
gjenopptatt 30. november. Loggene viser Opus 5.5 begge dager, og skillkopien var uendret.

Svarene er i [`runde2/svar/`](runde2/svar), poengene i [`runde2/poeng.csv`](runde2/poeng.csv).

**Vurdert av hovedagenten (Claude Sonnet 5.5), ikke av en egen vurderingsagent som i runde 1.** Den har skrevet
mye av skillen og er ikke uavhengig.

## Leseregelen (fra loggene, ikke fra det agentene selv sa)

| Oppgave | Temafil | Lest før skriptet ble skrevet | `sjekk_skript.py` kjørt |
|---|---|---|---|
| tid-til-hendelse | analyse | 3 av 3 | 3 av 3 |
| kommune-2015-mot-2024 | geografi | 3 av 3 | 3 av 3 |
| naering-hovedomrader | klass | 3 av 3 | 3 av 3 |
| kreft-cancer-in-norway | fhi | 3 av 3 | 3 av 3 |

Alle leste også kjernefilen. Temafilen ble lest før sjekken ble kjørt, så utskriften fra sjekken var ikke grunnen.
To kommunekjøringer leste i tillegg analysefilen. Ingen leste repoet eller fasiten. Alle 12 skriptene går gjennom
sjekken uten feil.

## Poeng

45 av 45 kriterier oppfylt (`python evals/poeng.py runde2`). Alle kriteriene var oppfylt i alle kjøringene, så
oppgavene skiller ikke mellom kjøringene, og runden sier ingenting om skillen er bedre enn uten. Runde 1 er ikke
sammenlignbar: andre vurderere og endrede kriterier for næring.

## Funn kriteriene ikke fanger

- **Kontrolltall fra hukommelsen:** `kommune-1` skrev 5 165 802 (folketallet 1.1.2015, oppgitt som SSB 07459) inn i
  skriptet, og `kommune-3` skrev at Oslo hadde rundt 647 700 i 2015. Ingen av tallene finnes i skillen. `kommune-1`
  sa i svaret at tallet ikke var slått opp, men skriptet viser det som et SSB-tall. 2025-tallet (5 594 340) finnes i
  `kodesnutter/fylke.txt`.
- **Kommuneskriptene er innviklede og bygger på uprøvde steg:** de teller med `collapse` og kobler kommunetabeller
  tilbake med `merge`. To av dem sier at dette ikke er testet. Ingen av skriptene er kjørt i microdata.no.
