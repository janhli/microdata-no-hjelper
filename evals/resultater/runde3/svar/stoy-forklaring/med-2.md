# stoy-forklaring: med, kjøring 2

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-12-01
- Skill: med, kopi av `skills/microdata-no` fra commit `fb7685c` (uten regel om bakveisidentifisering)

## Svar

Forskjellen er tilsiktet og betyr ikke at noe er galt med skriptet ditt. Det kommer av anonymiseringstiltakene i microdata.no. Fra versjon 60 (17. november 2026) gjelder versjon 2 av tiltakene, og to av dem forklarer det du ser.

**1. Støyen avhenger av skriptet (tiltak 3, frekvensstøy)**
Alle antall som vises, for eksempel i `tabulate` og `summarize`, får lagt til et tilfeldig tall mellom −5 og +5. Før gjaldt det at de samme personene i en celle ga samme støy hver gang. I versjon 2 regnes selve skriptet også med når støyen bestemmes. Manualen sier det slik: lager du samme opptelling for de samme personene i et endret skript, får du et annet støymønster innenfor det samme intervallet. Det er altså nok å endre en kommentar eller legge til en linje et annet sted i skriptet for at tallene skal endre seg litt.

Totaler og summer i margen får støy hver for seg, uavhengig av cellene. Derfor blir summen av cellene sjelden nøyaktig lik totalen.

**2. Nedsampling**
Før de fleste analyser fjernes 1–3 tilfeldige observasjoner, per undergruppe i tabeller med antall. Før `regress`, `ivregress` og `anova` fjernes 1–11. Gjennomsnitt og regresjoner er dessuten winsorisert per undergruppe. Det samme tallet beregnet med to ulike kommandoer, for eksempel `tabulate ..., summarize(x)` og `barchart (mean) x`, kan derfor også avvike litt.

**Kan du stole på små tall?**
Bare som omtrentlige størrelser, ikke som eksakte tall:

| Du ser | Det sanne tallet er |
|---|---|
| 0 (eller tom celle) | 0–5 (1–4 vises alltid som 0) |
| 5 | 5–10 |
| 10 | 5–15 |
| 100 | 95–105 |

- Usikkerheten er alltid ±5, uansett hvor stort tallet er. For 10 000 betyr den ingenting, men for 12 betyr den svært mye.
- Les 0 som «0–5», ikke som «ingen».
- Sammenlign ikke små tall fra kjøringer av ulike versjoner av skriptet. En endring på noen få er bare støy.
- Det gjelder også andeler og prosenter som bygger på små antall. 6 av 20 kan i virkeligheten være alt fra 1 av 15 til 11 av 25.

**Hva du kan gjøre**
- Slå sammen til færre og større kategorier, for eksempel fylke i stedet for kommune, aldersgrupper i stedet for enkeltår, eller flere år samlet. Da blir støyen liten sammenlignet med tallene.
- Bruk den siste versjonen av skriptet som fasit, og rapporter tall fra én og samme kjøring.
- Når du publiserer, skriv at tallene er støylagt (±5), og la være å vise eller tolke svært små celler.
- Har du andeler fra en sjelden 0/1-variabel (under 1 % i en gruppe), kan winsoriseringen gjøre dem til 0. Bruk heller antall i en krysstabell (`tabulate gruppe x, rowpct`).

Om du ble akkreditert før 17. november 2026, kan du skrive `configure confidentiality v1` øverst i skriptet. Det gir de gamle tiltakene, men bare for å gjenskape eldre resultater. Det virker ikke med FHI-data eller grunnkrets, og etter planen gjelder ordningen bare til 30. april 2027.

Kilde: microdata.no-manualen, «Konfidensialitet», tiltak 3 og 11, og «Systemendringer».

Hvis du limer inn skriptet og tabellen, kan jeg foreslå en grovere inndeling som gir stabilere tall.

## Skript

Ingen. Agenten lagde ikke noe skript.
