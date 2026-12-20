#!/usr/bin/env python3
"""Utled priser uten avgifter fra priser som er oppgitt med avgifter.

Bruk (kjør fra repoets rot):

  # Energiledd (øre/kWh). Kilden oppgir 48,91 inkl. mva og avgifter, Sør-Norge:
  python3 .../utled_avgifter.py energiledd --pris 48,91 --dato 2026-10-01 --sone sor \\
      --inkl-mva --inkl-avgifter

  # Kilden oppgir 29,34 inkl. mva, men avgiftene står som egne linjer:
  python3 .../utled_avgifter.py energiledd --pris 29,34 --dato 2026-09-01 --sone sor --inkl-mva

  # Fastledd (kr/mnd i kilden -> kr/år i YAML), Nord-Norge så ingen mva:
  python3 .../utled_avgifter.py fastledd --pris 508 916 1324 --sone nord_norge

Satsene leses fra references/satser.yml. Dette skriptet gjentar dem ikke.

  # Fastledd der samme trinn også står ekskl. mva (næring, Enova 800 kr/år inkludert) i en annen tabell:
  python3 .../utled_avgifter.py fastledd --pris 348 435 --inkl-mva --sone sor \\
      --mot-eks 345 415 --mot-eks-enova

Utfallet for hver verdi er ett av:
  REN        Et rundt tall (heltall eller .5) gir nøyaktig samme publiserte pris tilbake.
  UAVRUNDET  Bare en verdi med 1-3 desimaler gir samme pris tilbake. Bruk den, og si fra.
             (Tre desimaler gjelder bare energiledd, for eksempel Arvas 24,024 øre/kWh.)
  INGEN      Ingen verdi gir samme pris tilbake. STOPP, ikke gjett.
  FELLES     (bare med --mot-eks) Verdien ligger i vinduet der begge kildekolonnene stemmer. Vinduet
             skrives ut som felles=[fra, til) i kr/år.
Er en verdi merket ADVARSEL=KANT, ligger den nøyaktig på avrundingskanten (f.eks. 278 kr/mnd × 1,25
= 347,5 som rundes opp til 348). Den virkelige verdien er da sannsynligvis nærmere den rå (278,4).
Sjekk mot en annen kolonne (--mot-eks) før du bruker den.
"""

import argparse
import sys
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import yaml

SATSER = Path(__file__).resolve().parent.parent / "references" / "satser.yml"


def d(verdi: str) -> Decimal:
    """Les et tall med norsk eller engelsk desimaltegn, uten å miste desimaler."""
    return Decimal(str(verdi).strip().replace(" ", "").replace(" ", "").replace(",", "."))


def desimaler(verdi: str) -> int:
    """Antall desimaler kilden oppga. '48,91' gir 2, '508' gir 0."""
    ren = str(verdi).strip().replace(",", ".")
    return len(ren.split(".")[1]) if "." in ren else 0


def rund(x: Decimal, n: int) -> Decimal:
    return x.quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)


def last_satser(sti: Path) -> dict:
    with open(sti, encoding="utf-8") as f:
        return yaml.safe_load(f)


def forbruksavgift(satser: dict, dato: date) -> Decimal:
    """Sats som gjelder på datoen: den nyeste raden med fra <= dato."""
    gyldige = [r for r in satser["forbruksavgift"]["satser"] if date.fromisoformat(r["fra"]) <= dato]
    if not gyldige:
        sys.exit(f"STOPP: ingen forbruksavgift i satser.yml for {dato}. Be brukeren oppgi den.")
    return d(max(gyldige, key=lambda r: r["fra"])["ore_per_kwh"])


def mva_faktor(satser: dict, sone: str, inkl_mva: bool) -> Decimal:
    if inkl_mva and satser["soner"][sone]["mva"]:
        return Decimal(1) + d(satser["mva"]["sats"])
    return Decimal(1)


def avvik_sjekk(satser: dict, maks_alder_dager: int = 90):
    """Advar hvis satsene ikke er verifisert nylig. Satsene kan endres, se satser.yml."""
    sist = date.fromisoformat(satser["sist_verifisert"])
    alder = (date.today() - sist).days
    if alder > maks_alder_dager:
        print(
            f"ADVARSEL: satser.yml er sist verifisert {sist} ({alder} dager siden). "
            "Be brukeren bekrefte elavgiften mot Skatteetaten.",
            file=sys.stderr,
        )


def velg_kandidat(
    rå: Decimal, mål: Decimal, n: int, fremover, maks_desimaler: int = 2
) -> tuple[Decimal | None, str]:
    """Prøv de grovest mulige verdiene først: heltall, halve, deretter 1..maks_desimaler."""
    kandidater = [(rund(rå, 0), "REN"), (rund(rå * 2, 0) / 2, "REN")]
    kandidater.extend((rund(rå, dec), "UAVRUNDET") for dec in range(1, maks_desimaler + 1))
    for kandidat, klasse in kandidater:
        if rund(fremover(kandidat), n) == rund(mål, n):
            return kandidat, klasse
    return None, "INGEN"


def paa_kanten(kandidat: Decimal, mål: Decimal, n: int, fremover) -> bool:
    """True hvis kandidaten gir prisen tilbake bare fordi fremoverregningen havner nøyaktig
    på avrundingskanten (±0,5 i siste publiserte desimal)."""
    halv = Decimal(1).scaleb(-n) / 2
    return abs(fremover(kandidat) - mål) == halv


def utled_energiledd(args, satser: dict) -> list[dict]:
    dato = date.fromisoformat(args.dato)
    sone = args.sone
    if sone not in satser["soner"]:
        sys.exit(f"Ukjent sone {sone}. Gyldige: {', '.join(satser['soner'])}")
    avvik_sjekk(satser)

    avgifter = Decimal(0)
    if args.inkl_avgifter:
        if satser["soner"][sone]["forbruksavgift"]:
            avgifter += forbruksavgift(satser, dato)
        # Enova per kWh gjelder husholdning. Næring betaler kr/år, som ikke er en del av øre/kWh.
        if args.gruppe == "husholdning":
            avgifter += d(satser["enova"]["husholdning_ore_per_kwh"])

    faktor = mva_faktor(satser, sone, args.inkl_mva)

    resultater = []
    for publisert in args.pris:
        n = desimaler(publisert)
        pris = d(publisert)
        rå = pris / faktor - avgifter
        # Energiledd kan ha opptil tre desimaler når kilden selv oppgir tre desimaler (f.eks. Arva: 24,024).
        valgt, utfall = velg_kandidat(rå, pris, n, lambda k: (k + avgifter) * faktor, maks_desimaler=3 if n >= 3 else 2)

        resultater.append({
            "publisert": publisert,
            "avgifter_ore": str(avgifter),
            "mva_faktor": str(faktor),
            "rå_utledet": str(rund(rå, 4)),
            "verdi": None if valgt is None else float(valgt),
            "utfall": utfall,
            "kontroll": (
                None if valgt is None
                else f"({valgt} + {avgifter}) x {faktor} = {rund((valgt + avgifter) * faktor, n)}"
            ),
        })
    return resultater


def felles_vindu(pris: str, eks: str, faktor: Decimal, enova_mnd: Decimal) -> tuple[Decimal, Decimal]:
    """Vinduet (kr/år, [fra, til)) der både pris (inkl. mva) og eks (ekskl. mva, med Enova)
    stemmer innenfor kildens avrunding. Begge kolonner er avrundet til siste publiserte desimal."""
    halv_a = Decimal(1).scaleb(-desimaler(pris)) / 2
    halv_b = Decimal(1).scaleb(-desimaler(eks)) / 2
    fra = max((d(pris) - halv_a) / faktor, d(eks) - halv_b - enova_mnd)
    til = min((d(pris) + halv_a) / faktor, d(eks) + halv_b - enova_mnd)
    return fra * 12, til * 12


def rundeste_i_vindu(fra: Decimal, til: Decimal) -> Decimal | None:
    """Den runde årsverdien i [fra, til): først hele 10, så hele 5, så hele kroner (nærmest midten),
    så én desimal (nærmest midten)."""
    midt = (fra + til) / 2
    for steg in (Decimal(10), Decimal(5), Decimal(1), Decimal("0.1")):
        første = (fra / steg).to_integral_value(rounding="ROUND_CEILING") * steg
        kandidater = []
        k = første
        while k < til:
            kandidater.append(k)
            k += steg
        if kandidater:
            return min(kandidater, key=lambda x: abs(x - midt))
    return None


def utled_fastledd(args, satser: dict) -> list[dict]:
    sone = args.sone
    if sone not in satser["soner"]:
        sys.exit(f"Ukjent sone {sone}. Gyldige: {', '.join(satser['soner'])}")
    faktor = mva_faktor(satser, sone, args.inkl_mva)
    enova_per_ar = d(satser["enova"]["naring_kr_per_ar"]) if args.trekk_enova_naring else Decimal(0)
    mot_eks = args.mot_eks or []
    if mot_eks and len(mot_eks) != len(args.pris):
        sys.exit("--mot-eks må ha like mange verdier som --pris (samme trinn, samme rekkefølge).")
    mot_enova_mnd = d(satser["enova"]["naring_kr_per_ar"]) / 12 if args.mot_eks_enova else Decimal(0)

    resultater = []
    for i, publisert in enumerate(args.pris):
        n = desimaler(publisert)
        pris = d(publisert)
        # Avrundingssjekken kjøres i kr/mnd (kildens enhet) før × 12, for å unngå avrundingsstøy.
        ra_mnd = pris / faktor - enova_per_ar / 12
        fremover = lambda k: (k + enova_per_ar / 12) * faktor  # noqa: E731
        valgt, utfall = velg_kandidat(ra_mnd, pris, n, fremover)
        kant = valgt is not None and paa_kanten(valgt, pris, n, fremover)

        res = {
            "publisert_kr_mnd": publisert,
            "verdi_kr_ar": None if valgt is None else float(valgt * 12),
            "utfall": utfall,
            "kontroll": (
                None if valgt is None
                else f"(({valgt} kr/mnd) + {enova_per_ar}/12) x {faktor} = "
                     f"{rund(fremover(valgt), n)} kr/mnd"
            ),
            "ADVARSEL": "KANT: verdien ligger på avrundingskanten, rå verdi er "
                        f"{rund(ra_mnd, 3)} kr/mnd. Sjekk med --mot-eks" if kant else None,
        }

        if mot_eks:
            fra, til = felles_vindu(publisert, mot_eks[i], faktor, mot_enova_mnd)
            res["mot_eks"] = mot_eks[i]
            if fra >= til:
                res.update(utfall="INGEN", felles=f"tomt vindu [{rund(fra, 2)}, {rund(til, 2)})",
                           verdi_kr_ar=None, kontroll=None, ADVARSEL=None)
            else:
                felles = rundeste_i_vindu(fra, til)
                res.update(utfall="FELLES", felles=f"[{rund(fra, 2)}, {rund(til, 2)})",
                           verdi_kr_ar=float(felles), ADVARSEL=None,
                           kontroll=f"privat {publisert} og eks {mot_eks[i]} stemmer begge med {felles} kr/år")
        resultater.append(res)
    return resultater


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--satser", type=Path, default=SATSER, help="Sti til satser.yml")
    sub = p.add_subparsers(dest="kommando", required=True)

    e = sub.add_parser("energiledd", help="øre/kWh med avgifter -> uten avgifter")
    e.add_argument("--pris", nargs="+", required=True, help="Publisert(e) pris(er) i øre/kWh")
    e.add_argument("--dato", required=True, help="Første gyldighetsdato, YYYY-MM-DD")
    e.add_argument("--sone", required=True)
    e.add_argument("--inkl-mva", action="store_true", help="Prisen er oppgitt inkl. mva")
    e.add_argument(
        "--inkl-avgifter", action="store_true",
        help="Prisen inkluderer elavgift og Enova (øre/kWh). Utelat hvis avgiftene står som egne linjer.",
    )
    e.add_argument("--gruppe", choices=["husholdning", "liten_naring"], default="husholdning")

    f = sub.add_parser("fastledd", help="kr/mnd -> kr/år (og fjern mva og evt. Enova)")
    f.add_argument("--pris", nargs="+", required=True, help="Publisert(e) pris(er) i kr/mnd")
    f.add_argument("--sone", required=True)
    f.add_argument("--inkl-mva", action="store_true", help="Prisene er oppgitt inkl. mva")
    f.add_argument(
        "--trekk-enova-naring", action="store_true",
        help="Næringens Enova (kr/år) ligger inne i fastleddet. Trekk den fra.",
    )

    f.add_argument(
        "--mot-eks", nargs="+",
        help="Samme trinn ekskl. mva fra en annen kolonne (f.eks. næring), i samme rekkefølge som --pris. "
             "Gir et felles vindu og en verdi som stemmer med begge.",
    )
    f.add_argument(
        "--mot-eks-enova", action="store_true",
        help="--mot-eks-tallene inkluderer næringens Enova (800 kr/år) i fastleddet.",
    )

    args = p.parse_args()
    satser = last_satser(args.satser)
    resultater = utled_energiledd(args, satser) if args.kommando == "energiledd" else utled_fastledd(args, satser)

    for r in resultater:
        print(" | ".join(f"{k}={v}" for k, v in r.items() if v is not None))

    if any(r["utfall"] == "INGEN" for r in resultater):
        print("\nSTOPP: minst én verdi lot seg ikke utlede rent. Ikke gjett en verdi.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
