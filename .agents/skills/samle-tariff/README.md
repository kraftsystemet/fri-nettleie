# samle-tariff

Agent Skill for å samle inn og oppdatere nettleietariffer i `tariffer/*.yml`.

Hovedprinsippet er null gjetting:

- **To utfall:** `KOMPLETT` eller `STOPPET` — aldri delvise utkast.
- **Mekanisk kildekontroll:** `verifiser_kilde.py` sjekker at hvert pristall i den nye perioden
  kan spores til et ordrett kildeutdrag.
- **Skriptet avgiftsberegning:** `utled_avgifter.py` fjerner mva og avgifter med avrundingssjekk
  basert på [references/satser.yml](references/satser.yml).

## Innhold

```
.agents/skills/samle-tariff/
├── SKILL.md                  arbeidsflyt (start her)
├── references/
│   ├── usikkerhet.md         kilder, transkribering, stoppkriterier og svarformat
│   ├── avgifter.md           avgiftssoner, utledning og avrundingssjekk
│   ├── kundegrupper.md       når liten_næring skal med
│   ├── format.md             tilleggsregler utover tariff-eksempel.yml og kanttilfeller
│   ├── repo-og-pr.md         gren, modus (lokalt/PR), validering og PR-mal
│   └── satser.yml            gjeldende avgiftssatser (eneste sted de står)
├── scripts/
│   ├── utled_avgifter.py     fjerner avgifter med avrundingssjekk
│   ├── verifiser_kilde.py    sjekker at prisene har belegg i kilden
│   ├── sjekk_kolonner.py     sjekker at inkl.- og eks.-kolonner stemmer med hverandre
│   ├── sammenlign_forrige.py plausibilitet mot forrige periode
│   └── valider.sh            kjører alt over pluss cue vet og check_*-skript
└── tests/                    enhetstester for skriptene
```

## Bruk

Du trenger repoet lokalt, `make venv` (PyYAML m.m.) og `cue`.

**Med agent (anbefalt):**

1. Skillen ligger i `.agents/skills/samle-tariff/` (og `.claude/skills/samle-tariff` for Claude
   Code). Bruker agenten din ingen av disse: «Les `.agents/skills/samle-tariff/SKILL.md` og følg den».
2. Gi oppgaven med issue, dato og kilde, f.eks.: «Samle nye priser fra 2026-11-01 for Romsdalsnett
   (issue #435).» Hvis prisene ligger i en PDF eller et bilde agenten ikke kan lese, lim inn teksten.
3. Agenten jobber lokalt som standard (gren, endring, `valider.sh`, diff) og pusher/åpner PR bare
   når du ber om det.
4. Sjekk tabellen og antakelsene mot kilden før du åpner PR etter malen i
   [repo-og-pr.md](references/repo-og-pr.md).

**For hånd (fra repoets rot):**

```bash
S=.agents/skills/samle-tariff/scripts

# Energiledd inkl. mva og avgifter (Sør-Norge)
venv/bin/python $S/utled_avgifter.py energiledd \
  --pris 48,91 42,66 --dato 2026-10-01 --sone sor --inkl-mva --inkl-avgifter

# Fastledd kr/mnd -> kr/år inkl. mva
venv/bin/python $S/utled_avgifter.py fastledd --pris 305 367 --sone sor --inkl-mva

# Stemmer inkl.- og eks.-kolonnene i kilden? (INKL:EKS)
venv/bin/python $S/sjekk_kolonner.py --sone sor --par 293,8:235

# Alle kontrollene på den ferdige filen (kilde-utdrag.md legges utenfor repoet)
$S/valider.sh tariffer/<selskap>.yml --kilde kilde-utdrag.md --fra 2026-11-01 --sone sor
```

**Husk:** `verifiser_kilde.py` fanger oppdiktede pristall, men ikke feil i transkribering av bilder,
og sjekker ikke terskler eller datoer. Kontroller disse selv.

## Tester og evals

Selvtest for skriptene (uten API-nøkkel) og full eval-dokumentasjon ligger i
[`evals/llm-innsamling/README.md`](../../../evals/llm-innsamling/README.md):

```bash
venv/bin/python evals/llm-innsamling/selvtest.py
venv/bin/python -m unittest discover -s .agents/skills/samle-tariff/tests -v
```
