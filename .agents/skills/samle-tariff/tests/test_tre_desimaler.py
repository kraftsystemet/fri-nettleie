"""Regresjonstest: energiledd med tre desimaler i kilden (Arva 2027: 24,024 og 12,064 øre/kWh).

Før ble disse avvist av både utled_avgifter.py (INGEN) og verifiser_kilde.py (MANGLER),
fordi bare 1-2 desimaler ble prøvd. Se issue #500 og PR #497.

Kjør fra repoets rot:

  venv/bin/python -m unittest discover -s .agents/skills/samle-tariff/tests -v
"""

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL / "scripts"
SATSER = SKILL / "references" / "satser.yml"

ARVA_2027 = """\
---
netteier: 'Arva AS'
gln: ['7080005051859']
sist_oppdatert: '2026-12-14'
kilder: ['https://arva.no/ny-nettleie/Priser']
tariffer:
  - kundegrupper: [husholdning, fritid, liten_næring]
    fastledd:
      metode: TRE_DØGNMAX_MND
      terskel_inkludert: true
      terskler:
        - {terskel: 0, pris: 1056}
        - {terskel: 2, pris: 2508}
    energiledd:
      grunnpris: 12.064
      unntak:
        - {navn: Høylast, timer: 6-21, pris: 24.024}
    gyldig_fra: '2027-01-01'
"""

KILDE = """\
Mindre enn 2 kW | 88 kr | dag 24,024 øre - natt 12,064 øre
Fra 2 til 5 kW | 209 kr | dag 24,024 øre - natt 12,064 øre
"""


def last_modul(navn: str):
    spec = importlib.util.spec_from_file_location(navn, SCRIPTS / f"{navn}.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


class UtledAvgifter(unittest.TestCase):
    def test_energiledd_med_tre_desimaler_utledes(self):
        m = last_modul("utled_avgifter")
        args = Namespace(
            pris=["24,024", "12,064"], dato="2027-01-01", sone="nord_norge",
            inkl_mva=False, inkl_avgifter=False, gruppe="husholdning",
        )
        resultater = m.utled_energiledd(args, m.last_satser(SATSER))
        self.assertEqual([r["verdi"] for r in resultater], [24.024, 12.064])
        self.assertEqual({r["utfall"] for r in resultater}, {"UAVRUNDET"})

    def test_grovere_verdi_vinner_fortsatt(self):
        """Et rundt tall skal fortsatt gi REN, ikke en tre-desimalers kandidat."""
        m = last_modul("utled_avgifter")
        args = Namespace(
            pris=["24,00"], dato="2027-01-01", sone="nord_norge",
            inkl_mva=False, inkl_avgifter=False, gruppe="husholdning",
        )
        (r,) = m.utled_energiledd(args, m.last_satser(SATSER))
        self.assertEqual((r["verdi"], r["utfall"]), (24.0, "REN"))


class VerifiserKilde(unittest.TestCase):
    def kjør(self, kilde: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            yml, md = Path(tmp) / "arva.yml", Path(tmp) / "kilde.md"
            yml.write_text(ARVA_2027, encoding="utf-8")
            md.write_text(kilde, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPTS / "verifiser_kilde.py"), str(yml),
                 "--kilde", str(md), "--fra", "2027-01-01", "--sone", "nord_norge"],
                capture_output=True, text=True,
            )

    def test_tre_desimaler_har_belegg(self):
        r = self.kjør(KILDE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("4 av 4 priser har belegg", r.stdout)

    def test_pris_som_ikke_står_i_kilden_feiler_fortsatt(self):
        """Sperren mot oppdiktede tall skal ikke svekkes: 31,5 i kilden belegger ikke 24,024."""
        r = self.kjør(KILDE.replace("24,024", "31,5"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("MANGLER  energiledd.unntak[Høylast] = 24.024", r.stdout)


if __name__ == "__main__":
    unittest.main()
