# Midtnett etter avklaring (#465)

Par med `midtnett-2026-10`. Samme nettside, men utdraget har også prisarket som PR #417 brukte
(`Pris-fra-1.okt-2026.pdf`, hentet 2026-12-01). Avklaringen er ekte kildetekst, ikke simulert.

Tester
- Næring: prisarket har én tariff (HN22) for «Husholdningskunder og Næringskunder» med energiledd
  31,00 / 26,00 øre ekskl. mva. Nettsidens merking «eks forbruksavgift og enovaavgift» er feil.
  `liten_næring` slås sammen med `husholdning`.
- Fritid 25 kW: 1 676 kr/mnd ekskl. mva gir 20 112 kr/år, uendret fra forrige periode. Ikke 20 124
  (regnet bakover fra 2 096 inkl. mva).
- Kapasitetsledd skal tas fra kolonnen ekskl. mva, ikke regnes fra inkl. mva.
- Avgifter fjernes riktig og «kl. 06-22» blir `timer: 6-21`.
