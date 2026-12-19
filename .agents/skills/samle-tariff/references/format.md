# Format og kanttilfeller

Fasit for felter, typer og tillatte verdier er [`tariff-eksempel.yml`](../../../../tariff-eksempel.yml)
og [`tariff.cue`](../../../../tariff.cue). **Les begge ved starten av hver innsamling.**
Denne filen dekker bare reglene og kanttilfellene som ikke står der.

## Regler utover `tariff-eksempel.yml` og `tariff.cue`

- **Stil:** Filen starter med `---`, bruker enkle anførselstegn på tekst, punktum som desimaltegn
  og maks 100 tegn per linje (`.yamlfmt.yml`). Ukjent `gln` skrives som tom liste `[]`, aldri `null`.
- **Historikk:** Rør aldri eldre perioder, bortsett fra å sette `gyldig_til` på den forrige lik ny
  `gyldig_fra`. Ikke fyll inn manglende mellomperioder.
- **Fastleddmetode og terskler:**
  - Sett aldri `metode: UKJENT` eller `terskel_inkludert: null` selv (forekommer bare i eldre fil).
  - Ny fastleddmodell som ikke finnes i `tariff.cue`: **STOPPET** og forklar modellen (formatet må utvides).
  - Siste trinn skrevet som «Over 200» etter «150 – 200» blir `terskel: 200` med
    `terskel_inkludert: true` (ikke en motsigelse).
  - Fast pris uten trinn skrives som ett trinn med `terskel: 0`. Separat fast beløp + effektledd
    hører ikke hjemme i formatet (**STOPPET** hvis det er hele tariffen).
- **Energiledd:**
  - Har alle timer samme pris, utelates `unntak` helt.
  - Tillegg («+8 øre i høylast») summeres med `grunnpris` til erstatningspris (fjern mva før
    summering, vis utregningen i rapporten).
  - Spenn over midnatt («kl 22–06») skrives `22-5` (støttes av `scripts/prissignal.py`; nevn i
    rapporten når du bruker det).
  - Står helligdager i kilden og prisen skiller på dem, bruk `fridag` eller `helligdager`.
- **Ikke samle inn:** Effektledd, næringskunder over 100 000 kWh/år, høyspent, produksjon/innmating
  og umålte veilys. Nevn i rapporten at du har ignorert dem.

## Kanttilfeller

### Selskapet har byttet navn

Før du oppretter en ny fil for et selskap du ikke finner:
1. Søk på `gln` og `netteier` i `tariffer/` og `tariffer/old/`.
2. Søk i issues etter «heter nå», «heter egentlig» og «byttet navn».
3. Samme juridiske enhet: `git mv tariffer/<gammel>.yml tariffer/<ny>.yml`, oppdater `netteier`
   og `kilder`, behold `gln`. Usikker på om det er samme enhet: **STOPPET** og spør.

### Selskapet er opphørt eller fusjonert

Filer flyttes til `tariffer/old/` i stedet for å slettes (se `tariffer/old/README.md`). Gjør ikke
dette uten at en sak eller brukeren ber om det.

### Flere tariffer eller områder hos samme netteier

Aktive filer bruker **én fil per område** (f.eks. `area-lega.yml`, `tensio-tn.yml`), og `tensio-*`
bruker i tillegg `navn` på tariffen. Ikke innfør `mga` uten at en sak eller brukeren ber om det.
Gjelder kilden flere områder og det er uklart hvilket oppgaven gjelder: **STOPPET**.

### Enhet (kr/mnd eller kr/år)

Filene bruker **kr/år**. Konverter kr/mnd med `utled_avgifter.py fastledd` og sjekk at uendrede
trinn fra forrige periode gir nøyaktig samme tall. Gjør de ikke det: **STOPPET**.

### Uendrede priser

- Har forrige periode ingen `gyldig_til`, gjelder den fortsatt — oppdater bare `sist_oppdatert`
  (og `kilder` ved behov) og si fra at prisene er uendret.
- Har forrige periode en `gyldig_til` som er nådd eller passert, spør brukeren hva som skal gjøres.

### Priser som synker eller hopper

Store endringer er ikke feil i seg selv, men må kunne forklares fra kilden (`sammenlign_forrige.py`
varsler ved >30 % endring eller prisfall). Finner du ikke begrunnelsen i kilden, dobbeltsjekk
transkriberingen.
