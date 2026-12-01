# stoy-forklaring: med, kjøring 1

- Modell: Claude Opus 5.5 (underagent, general-purpose)
- Dato: 2026-12-01
- Skill: med, kopi av `skills/microdata-no` fra commit `fb7685c` (uten regel om bakveisidentifisering)

## Svar

Det er ingen feil i skriptet ditt. Det kommer av støyleggingen, et av anonymiseringstiltakene i microdata.no (tiltak 3 i manualens kapittel om konfidensialitet).

**Hvorfor tallene endrer seg**

- Alle tellinger du ser i `tabulate`, `summarize` og lignende, er lagt til tilfeldig støy mellom −5 og +5. Hver celle får sin egen støy.
- Fra versjon 2 av anonymiseringstiltakene (fra 17. november 2026) er selve skriptet med i beregningen av støyen. Kjører du nøyaktig samme skript igjen, får du de samme tallene. Endrer du noe i skriptet, også noe som ikke har med tabellen å gjøre, får den samme tabellen for de samme personene ny støy.
- Summene i radene og kolonnene (marginalene) får egen støy. Derfor stemmer cellene ofte ikke med totalen.
- I tillegg trekkes 1–3 tilfeldige observasjoner ut før de fleste analyser (1–11 før `regress`, `ivregress` og `anova`). Det er grunnen til at samme gjennomsnitt kan avvike litt mellom to kommandoer.

**Kan du stole på små tall?**

Bare innenfor støyen:

- Et tall du ser, ligger opptil 5 fra det sanne tallet. Ser du 10, er det sanne tallet mellom 5 og 15. Ser du 5, er det mellom 5 og 10.
- **0 betyr «0–5», ikke «ingen».** Sanne tall fra 1 til 4 vises alltid som 0, både i tabeller og i figurer.
- For et tall rundt 20 er ±5 opptil 25 %. For et tall på flere tusen betyr støyen nesten ingenting.
- Ikke sammenlign små tall mellom kjøringer av ulike versjoner av skriptet. En forskjell på noen få er bare støy.
- Prosenter og andeler som regnes ut fra små celler, er usikre på samme måte. Et gjennomsnitt i en liten gruppe påvirkes også av winsoriseringen, som gjøres per gruppe.

**Hva du kan gjøre**

1. Slå sammen kategorier, så hver celle får minst noen titalls personer: færre aldersgrupper, fylke i stedet for kommune, flere år sammen.
2. Rapporter små tall som intervaller («under 10», «5–15») eller rundt dem av, i stedet for å oppgi dem som eksakte.
3. Regn ikke ut en undergruppe som totalen minus de andre cellene. Feilen blir da summen av flere støyledd.
4. Vil du ha samme tall til en rapport, fryser du skriptet og kjører akkurat det skriptet når du skal hente tallene.

Store tall og hovedmønstrene kan du stole på. Celler med noen få personer bør du se på som omtrentlige. Kilden er manualens kapittel om konfidensialitet (tiltak 3, «Frekvensstøy», og tiltak 11). Lim gjerne inn tabellen din, så kan jeg foreslå hvordan kategoriene kan slås sammen.

## Skript

Ingen. Agenten lagde ikke noe skript.
