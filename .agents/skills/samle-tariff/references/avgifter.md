# Avgifter: alle priser skal være uten avgifter

Prisene i datasettet er nettleie **uten** mva, elavgift (forbruksavgift) og Enova.
Gjeldende satser står bare i [satser.yml](satser.yml) — bruk skriptene, aldri satser fra hukommelsen.

## Steg

1. **Finn sonen** til netteierens konsesjonsområde (ikke der du selv er):

   | Sone | Område | Elavgift | Mva |
   |---|---|---|---|
   | `tiltakssonen` | Finnmark og Nord-Troms | nei | nei |
   | `nord_norge` | Resten av Troms og Nordland | ja | nei |
   | `sor` | Sør for Nordland | ja | ja |

   Usikker på sonen: **STOPPET** og spør.

2. **Finn ut hva kilden har med.** Mva og avgifter (elavgift + Enova) er to uavhengige spørsmål:

   | Kilden oppgir energileddet | Flagg til `utled_avgifter.py` |
   |---|---|
   | inkl. mva og avgifter | `--inkl-mva --inkl-avgifter` |
   | inkl. mva, avgiftene står som egne linjer | `--inkl-mva` |
   | ekskl. mva, men inkl. avgifter | `--inkl-avgifter` |
   | ekskl. mva og avgifter | ingen flagg |

   Ikke trekk fra avgiftene to ganger når de står som egne linjer. Er det uklart hva kilden har med:
   **STOPPET**. Tabelloverskrifter («eks. avgifter») kan noen ganger avvike fra tallene — kontroller
   mot en pris som er oppgitt begge veier.

   **Står avgiftene som egen tabell eller egne linjer** («Offentlige avgifter», «Forbruksavgift»,
   «Energifondet»), og energileddet har kolonnene «inkl. mva / ekskl. mva»? Da er energileddet
   **ekskl. mva og avgifter**, og tallet i eks.-kolonnen brukes direkte, uten fradrag. Gå ikke ut
   fra at avgiftene er med bare fordi de står på samme side. Står det ikke uttrykkelig at de er
   inkludert, er de ikke det.

   **Forrige periode er fasit for hvordan netteieren oppgir prisene.** Er forrige periodes
   energiledd lik kildens eks.-tall direkte, gjelder samme tolkning nå. Kommer du til en annen
   tolkning enn forrige periode, er det **STOPPET**. Forklar det aldri med at forrige periode
   «ser feil ut»; det er ikke din jobb å avgjøre i denne saken.

   **Oppgir kilden både inkl. og eks. avgifter for samme kundegruppe:** bruk eks.-tallet direkte,
   og kjør `sjekk_kolonner.py` på alle parene (`INKL:EKS`). Ved avvik motsier kilden seg selv → **STOPPET**:

   ```bash
   venv/bin/python .agents/skills/samle-tariff/scripts/sjekk_kolonner.py \
     --sone sor --par 237,5:190 293,8:235 2062,5:2450
   # For energiledd inkl. avgifter: legg til --inkl-avgifter --dato <YYYY-MM-DD> [--gruppe liten_naring]
   ```

   Gjelder det husholdning mot næring (to separate tabeller), avgjør [kundegrupper.md](kundegrupper.md).

3. **Regn ut med skriptet, aldri i hodet** (oppgi prisene nøyaktig med kildens desimaler):

   ```bash
   # Energiledd øre/kWh inkl. mva og avgifter
   venv/bin/python .agents/skills/samle-tariff/scripts/utled_avgifter.py \
     energiledd --pris 48,91 42,66 --dato 2026-10-01 --sone sor --inkl-mva --inkl-avgifter

   # Energiledd øre/kWh inkl. mva, avgifter som egne linjer
   venv/bin/python .agents/skills/samle-tariff/scripts/utled_avgifter.py \
     energiledd --pris 29,34 --dato 2026-09-01 --sone sor --inkl-mva

   # Fastledd: kr/mnd -> kr/år (kjør alltid skriptet, også når du bare ganger med 12)
   venv/bin/python .agents/skills/samle-tariff/scripts/utled_avgifter.py \
     fastledd --pris 508 916 1324 --sone nord_norge
   ```

4. **Les utfallet:**
   - `REN`: et rundt tall reproduserer kildens pris eksakt. Bruk det.
   - `UAVRUNDET`: bare en verdi med desimaler gir prisen tilbake. Bruk den og nevn den under «Justerte verdier».
   - `INGEN`: ingen verdi gir prisen tilbake → **STOPPET**.

## Fallgruver

- **Avrundingsstøy:** Kilder avrunder til 1–3 desimaler. Skriptet sjekker de groveste verdiene først
  i kildens enhet (kr/mnd for fastledd, før × 12) så du unngår støy som `26,03` i stedet for `26`.
- **Enova for næring** er et fast årsbeløp (se `satser.yml`), ikke øre/kWh. Noen netteiere legger
  det inn i fastleddet — bruk `--trekk-enova-naring` ved næringsfastledd.
- **Redusert elavgift** for enkelte næringskoder (se `satser.yml`) hører ikke hjemme i tariffen.
- **Dato:** Elavgiften endrer seg mellom perioder. Bruk alltid `--dato` lik periodens `gyldig_fra`, ikke dagens dato.
