"""Henter variabelkatalog, kodelister og manual fra microdata.no til metadata/ på denne maskinen.

Manualen og metadataene på microdata.no tilhører SSB og Sikt og har ingen åpen lisens, så de er ikke en del av
repoet (git ignorerer dem). Hver bruker henter dem selv fra de åpne sidene. Kjøres fra skill-mappen:

    python verktoy/hent_metadata.py            # henter det som mangler, og ny versjon hvis datalageret er oppdatert
    python verktoy/hent_metadata.py --alle     # alt på nytt (ca. 6 min)

Første gang tar det ca. 6 minutter. Skriptet er en samlet inngang til hent_variabler.py og hent_manual.py
og sender argumentene videre til begge. Trenger nettilgang.
"""

import subprocess
import sys
from pathlib import Path

VERKTOY = Path(__file__).resolve().parent
SKRIPT = ("hent_variabler.py", "hent_manual.py")


def main():
    args = sys.argv[1:]
    for skript in SKRIPT:
        # --alle gjelder bare hent_variabler.py; hent_manual.py henter alltid hele manualen.
        a = [x for x in args if not (skript == "hent_manual.py" and x == "--alle")]
        print(f"== {skript} {' '.join(a)}".rstrip(), flush=True)
        r = subprocess.run([sys.executable, "-I", str(VERKTOY / skript), *a])
        if r.returncode != 0:
            sys.exit(r.returncode)


if __name__ == "__main__":
    main()
