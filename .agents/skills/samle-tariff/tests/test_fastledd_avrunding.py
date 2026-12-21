"""Regresjonstest: avrunding i fastleddet når samme trinn står både inkl. og ekskl. mva.

Linja 2027 oppgir privat inkl. mva (348 kr/mnd) og næring ekskl. mva med Enova (345 kr/mnd).
Før valgte utled_avgifter.py den rundeste kr/mnd-verdien (278 → 3336 kr/år), som ligger på
avrundingskanten (278 × 1,25 = 347,5) og gir ulike verdier for privat og næring. Se PR #523.

Kjør fra repoets rot:

  venv/bin/python -m unittest discover -s .agents/skills/samle-tariff/tests -v
"""

import importlib.util
import unittest
from argparse import Namespace
from decimal import Decimal
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL / "scripts"
SATSER = SKILL / "references" / "satser.yml"

PRIVAT = ["348", "435", "522", "871", "1045", "1219", "1741", "1915", "2089", "2612"]
NARING = ["345", "415", "485", "763", "902", "1042", "1459", "1599", "1738", "2156"]


def last_modul(navn: str):
    spec = importlib.util.spec_from_file_location(navn, SCRIPTS / f"{navn}.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def fastledd(pris, mot_eks=None, mot_eks_enova=False):
    m = last_modul("utled_avgifter")
    args = Namespace(
        pris=pris, sone="sor", inkl_mva=True, trekk_enova_naring=False,
        mot_eks=mot_eks, mot_eks_enova=mot_eks_enova,
    )
    return m.utled_fastledd(args, m.last_satser(SATSER))


class Avrundingskant(unittest.TestCase):
    def test_278_ganger_1_25_er_kant(self):
        r = fastledd(["348"])[0]
        self.assertEqual(r["verdi_kr_ar"], 3336.0)
        self.assertIn("KANT", r["ADVARSEL"])

    def test_vanlig_verdi_har_ingen_advarsel(self):
        r = fastledd(["435"])[0]
        self.assertEqual(r["verdi_kr_ar"], 4176.0)
        self.assertIsNone(r["ADVARSEL"])


class FellesVindu(unittest.TestCase):
    def test_linja_privat_og_naring_gir_felles_verdi(self):
        r = fastledd(PRIVAT, NARING, mot_eks_enova=True)
        self.assertTrue(all(x["utfall"] == "FELLES" for x in r))
        # Samme verdi skal gi begge publiserte tall tilbake (privat inkl. mva, næring ekskl. mva + Enova).
        for x, p, n in zip(r, PRIVAT, NARING):
            ar = Decimal(str(x["verdi_kr_ar"]))
            self.assertEqual((ar / 12 * Decimal("1.25")).quantize(Decimal(1), rounding="ROUND_HALF_UP"), Decimal(p), p)
            self.assertEqual((ar / 12 + Decimal(800) / 12).quantize(Decimal(1), rounding="ROUND_HALF_UP"), Decimal(n), n)

    def test_forste_trinn_blir_3340_ikke_3336(self):
        r = fastledd(PRIVAT[:4], NARING[:4], mot_eks_enova=True)
        self.assertEqual([x["verdi_kr_ar"] for x in r], [3340.0, 4180.0, 5015.0, 8360.0])

    def test_motsigelse_gir_ingen(self):
        r = fastledd(["348"], ["300"], mot_eks_enova=True)[0]
        self.assertEqual(r["utfall"], "INGEN")
        self.assertIsNone(r["verdi_kr_ar"])

    def test_ulik_lengde_stopper(self):
        with self.assertRaises(SystemExit):
            fastledd(["348", "435"], ["345"], mot_eks_enova=True)


if __name__ == "__main__":
    unittest.main()
