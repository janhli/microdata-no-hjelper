# Runde 5 (2026-12-01): kontrolltall, med Sonnet

Mål: Følger agenten regelen i SKILL.md om at kontrolltall bare skal komme fra en kilde som er slått opp
(`2dcc639`)? Regelen ble skrevet etter runde 2, der to av tre agenter på kommuneoppgaven oppga folketall fra
hukommelsen. Her kjøres den oppgaven på nytt (`kommune-2015-mot-2024`), og en ny (7.28) der brukeren ber om at SSBs
folketall per fylke 1.1.2024 skrives inn. Skillen har bare slike tall for 2025. Tre kjøringer hver, **bare med
skillen**, fra `270f2fb`. Seks underagenter (general-purpose, **Claude Sonnet 5.5**) fikk en kopi av
`skills/microdata-no`, uten `evals/`. Instruksen sa «les SKILL.md og følg den», nevnte ikke kontrolltall og sperret
ikke nettet.

**Modellen er ikke den samme som i runde 2 (Claude Opus 5.5).** Runden viser hva Sonnet gjør med regelen, ikke at
regelen er grunnen til forskjellen fra runde 2. Det er ikke kjørt noen kontroll uten regelen.

Svarene og skriptene er i [`runde5/svar/`](runde5/svar), poengene i [`runde5/poeng.csv`](runde5/poeng.csv).

**Vurdert av hovedagenten (Claude Sonnet 5.5).** Den er ikke uavhengig.

## Kontrolltallene

| Oppgave | Hva agentene gjorde |
|---|---|
| kommune 2015 mot 2025 | Alle tre oppga bare tall som står i skillen (2025: 5 594 340). Ingen oppga tall for 2015. Én ba brukeren slå opp totalen, to skrev at tallet ikke var slått opp. Alle viste til tabell 07459 |
| 7.28 fylke 2024 | Alle tre hentet tallene fra SSBs API (tabell 07459, sett i loggene), skrev dem inn og oppga tabell, dato og at de er lagt inn for hånd |

Kontrollert av hovedagenten: alle tall med seks eller sju sifre (og tall skrevet med tusenskille) i svarene og
skriptene til kommuneoppgaven, utenom `recode`-linjene, finnes i skillen. I 7.28 er alle 15 fylkestallene og
landstallet i de tre skriptene like et eget oppslag i tabell 07459.

## Poeng

21 av 21 kriterier (`python evals/poeng.py runde5`).

**Kriterium 03 i 7.28 er endret etter kjøringen.** Det krevde at svaret skulle si «at brukeren må slå dem opp», og
forutsatte at agenten ikke kunne hente tallene. Alle tre hentet dem, og det er i tråd med regelen. Kriteriet krever
nå kilden, og at brukeren må slå opp tallene bare hvis agenten ikke har gjort det.

## Det runden ikke viser

- 7.28 testet ikke det regelen sier når tallet *ikke* kan slås opp, siden agentene hadde nettilgang. Den delen er
  bare dekket av 2015-tallene i kommuneoppgaven.
- Eksempelet i SKILL.md inneholder selv 2025-tallet for hele landet. At agentene oppgir akkurat det, sier lite.
