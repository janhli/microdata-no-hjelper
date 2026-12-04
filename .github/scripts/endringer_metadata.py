"""Lager en endringsoversikt (Markdown) mellom to uttrekk av metadataene fra microdata.no.

Metadataene og manualen ligger ikke i repoet (ingen åpen lisens, se README), så den ukentlige jobben kan ikke
vise endringene som en diff. I stedet sammenligner den forrige uttrekk (fra cachen) med det nye, og legger
oversikten i et issue. Oversikten inneholder bare navn og henvisninger: variabelnavn, hvilke felt som er
endret, og lenker til manualsidene på microdata.no. Ikke innholdet.

Kjøres av .github/workflows/oppdater-metadata.yml. Lokalt:
  python .github/scripts/endringer_metadata.py <forrige metadata-mappe> <ny metadata-mappe>

Skriver ingenting når det ikke er noen endringer.
"""

import csv
import hashlib
import re
import sys
from pathlib import Path

MAKS = 60  # flere navn enn dette i en liste kortes ned (issue-teksten har en lengdegrense)
DEKNING = ("fra", "til")
ANDRE_FELT = ("label", "temporalitet", "datatype", "enhet", "beskrivelse", "populasjon", "datalager")
KILDE = re.compile(r"<!-- Kilde: (\S+) -->")


def les_versjoner(mappe):
    """{datalager: versjon} fra VERSJON."""
    try:
        linjer = (mappe / "VERSJON").read_text(encoding="utf-8").split()
    except OSError:
        return {}
    return dict(l.rpartition(";")[::2] for l in linjer if ";" in l)


def les_variabler(mappe):
    try:
        with open(mappe / "variabler.csv", encoding="utf-8-sig", newline="") as f:
            return {r["navn"]: r for r in csv.DictReader(f, delimiter=";")}
    except OSError:
        return {}


def les_kodelister(mappe):
    """{variabel: fingeravtrykk av kodelisten}. Bare for å se om listen er endret."""
    lister = {}
    try:
        with open(mappe / "kodelister.csv", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f, delimiter=";"):
                lister.setdefault(r["navn"], []).append(f"{r['kode']}\t{r['kategori']}")
    except OSError:
        return {}
    return {n: hashlib.sha1("\n".join(sorted(k)).encode()).hexdigest() for n, k in lister.items()}


def les_manual(mappe):
    """{relativ sti: (fingeravtrykk, kilde-URL)}. Mellomrom og tomme linjer teller ikke som endring."""
    rot = mappe / "manual"
    sider = {}
    for fil in sorted(rot.rglob("*.md")) if rot.is_dir() else []:
        tekst = fil.read_text(encoding="utf-8")
        m = KILDE.search(tekst)
        normal = re.sub(r"\s+", " ", KILDE.sub("", tekst)).strip()
        sider[fil.relative_to(rot).as_posix()] = (hashlib.sha1(normal.encode()).hexdigest(), m.group(1) if m else "")
    return sider


def liste(navn, lag=lambda n: f"`{n}`"):
    navn = sorted(navn)
    vis = ", ".join(lag(n) for n in navn[:MAKS])
    return vis + (f" og {len(navn) - MAKS} til" if len(navn) > MAKS else "")


def side(sider):
    def lag(sti):
        url = sider.get(sti, ("", ""))[1]
        tittel = sti.removesuffix(".md")
        return f"[{tittel}]({url})" if url else f"`{tittel}`"
    return lag


def oversikt(forrige, ny):
    """Returnerer Markdown-linjer. Tom liste betyr ingen endringer."""
    ut = []

    fv, nv = les_versjoner(forrige), les_versjoner(ny)
    for lager in sorted(set(fv) | set(nv)):
        if fv.get(lager) != nv.get(lager):
            ut.append(f"- **{lager}:** versjon {fv.get(lager, '–')} → {nv.get(lager, '–')}")
    if ut:
        ut.insert(0, "### Datalagerversjoner")

    fvar, nvar = les_variabler(forrige), les_variabler(ny)
    fkod, nkod = les_kodelister(forrige), les_kodelister(ny)
    felles = set(fvar) & set(nvar)
    variabler = [
        ("Nye variabler", set(nvar) - set(fvar)),
        ("Fjernede variabler", set(fvar) - set(nvar)),
        ("Endret dekning (`fra`/`til`)", {n for n in felles if any(fvar[n].get(k) != nvar[n].get(k) for k in DEKNING)}),
        ("Endret kodeliste", {n for n in felles if fkod.get(n) != nkod.get(n)}),
        ("Endret label, beskrivelse, populasjon eller type",
         {n for n in felles if any(fvar[n].get(k) != nvar[n].get(k) for k in ANDRE_FELT)}),
    ]
    if any(navn for _, navn in variabler):
        ut += ["", "### Variabler (`variabler.csv`, `kodelister.csv`)"]
        ut += [f"- **{tittel} ({len(navn)}):** {liste(navn)}" for tittel, navn in variabler if navn]

    fman, nman = les_manual(forrige), les_manual(ny)
    sider = [
        ("Nye sider", set(nman) - set(fman), nman),
        ("Fjernede sider", set(fman) - set(nman), fman),
        ("Endrede sider", {s for s in set(fman) & set(nman) if fman[s][0] != nman[s][0]}, nman),
    ]
    if any(s for _, s, _ in sider):
        ut += ["", "### Manualen"]
        ut += [f"- **{tittel} ({len(s)}):** {liste(s, side(kilde))}" for tittel, s, kilde in sider if s]

    return ut


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    forrige, ny = Path(sys.argv[1]), Path(sys.argv[2])
    if not (forrige / "variabler.csv").exists():
        # Uten forrige uttrekk (tom cache) ville alt se nytt ut. Da er det ingenting å sammenligne med.
        print(f"Ingen forrige uttrekk i {forrige}, hopper over sammenligningen.", file=sys.stderr)
        return
    linjer = oversikt(forrige, ny)
    if linjer:
        sys.stdout.reconfigure(encoding="utf-8")
        print("\n".join(linjer).lstrip("\n"))


if __name__ == "__main__":
    main()
