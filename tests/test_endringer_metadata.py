"""Tester .github/scripts/endringer_metadata.py (endringsoversikten i issuet fra den ukentlige jobben)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
SKRIPT = ROT / ".github" / "scripts" / "endringer_metadata.py"
sys.path.insert(0, str(SKRIPT.parent))

import endringer_metadata as em  # noqa: E402

HODE = "navn;label;temporalitet;datatype;enhet;fra;til;antall_koder;emner;beskrivelse;populasjon;datalager;ekstern_metadata\n"


def lag(mappe, versjon, variabler, koder, sider):
    mappe.mkdir(parents=True)
    (mappe / "VERSJON").write_text(f"no.ssb.fdb;{versjon}\n", encoding="utf-8")
    (mappe / "variabler.csv").write_text(HODE + "".join(
        f"{n};{label};FIXED;String;Person;{fra};{til};1;;;;no.ssb.fdb;\n" for n, label, fra, til in variabler),
        encoding="utf-8-sig")
    (mappe / "kodelister.csv").write_text("navn;kode;kategori\n" + "".join(
        f"{n};{k};{kat}\n" for n, k, kat in koder), encoding="utf-8-sig")
    for sti, tekst in sider.items():
        fil = mappe / "manual" / sti
        fil.parent.mkdir(parents=True, exist_ok=True)
        fil.write_text(f"<!-- Kilde: https://microdata.no/manual/{sti[:-3]} -->\n\n{tekst}", encoding="utf-8")


class TestEndringer(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        lag(self.tmp / "forrige", "60",
            [("A", "A", "2000-01-01", "2023-12-31"), ("B", "B", "2000-01-01", "2024-12-31"),
             ("C", "C", "2000-01-01", "2024-12-31"), ("D", "D", "2000-01-01", "2024-12-31")],
            [("A", "1", "ja"), ("B", "1", "ja"), ("C", "1", "ja")],
            {"faq.md": "Spørsmål", "guide.md": "Guide", "gammel.md": "Borte"})

    def test_finner_alle_slags_endringer(self):
        lag(self.tmp / "ny", "61",
            [("A", "A", "2000-01-01", "2024-12-31"), ("B", "B ny", "2000-01-01", "2024-12-31"),
             ("C", "C", "2000-01-01", "2024-12-31"), ("E", "E", "2010-01-01", "2024-12-31")],
            [("A", "1", "ja"), ("B", "1", "ja"), ("C", "1", "ja"), ("C", "2", "nei")],
            {"faq.md": "Spørsmål\n\n  ", "guide.md": "Ny guide", "ny.md": "Ny"})
        tekst = "\n".join(em.oversikt(self.tmp / "forrige", self.tmp / "ny"))
        self.assertIn("no.ssb.fdb:** versjon 60 → 61", tekst)
        self.assertIn("Nye variabler (1):** `E`", tekst)
        self.assertIn("Fjernede variabler (1):** `D`", tekst)
        self.assertIn("Endret dekning (`fra`/`til`) (1):** `A`", tekst)
        self.assertIn("Endret kodeliste (1):** `C`", tekst)
        self.assertIn("type (1):** `B`", tekst)
        self.assertIn("Nye sider (1):** [ny](https://microdata.no/manual/ny)", tekst)
        self.assertIn("Fjernede sider (1):** [gammel](https://microdata.no/manual/gammel)", tekst)
        self.assertIn("Endrede sider (1):** [guide]", tekst)  # faq.md har bare fått mellomrom

    def test_ingen_endringer_gir_ingen_utskrift(self):
        lag(self.tmp / "ny", "60",
            [("A", "A", "2000-01-01", "2023-12-31"), ("B", "B", "2000-01-01", "2024-12-31"),
             ("C", "C", "2000-01-01", "2024-12-31"), ("D", "D", "2000-01-01", "2024-12-31")],
            [("C", "1", "ja"), ("B", "1", "ja"), ("A", "1", "ja")],  # rekkefølgen teller ikke
            {"faq.md": "Spørsmål", "guide.md": "Guide", "gammel.md": "Borte"})
        self.assertEqual(em.oversikt(self.tmp / "forrige", self.tmp / "ny"), [])

    def test_uten_forrige_uttrekk_skrives_ingenting(self):
        lag(self.tmp / "ny", "61", [("A", "A", "2000-01-01", "2024-12-31")], [], {})
        r = subprocess.run([sys.executable, "-I", str(SKRIPT), str(self.tmp / "finnes_ikke"), str(self.tmp / "ny")],
                           capture_output=True, encoding="utf-8")
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_lange_lister_kortes_ned(self):
        navn = [f"V{i:03}" for i in range(em.MAKS + 5)]
        self.assertTrue(em.liste(navn).endswith(" og 5 til"))


if __name__ == "__main__":
    unittest.main()
