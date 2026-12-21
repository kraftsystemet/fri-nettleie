# Repo og PR

Gjelder bare når du har tilgang til repoet (filer og git). Uten verktøy, se «Levering» i `SKILL.md`.

## Modus velges av brukeren

| Modus | Hva du gjør | Når |
|---|---|---|
| **Lokalt (standard)** | Lag gren, endre filen, valider, vis diffen. Stopp. | Alltid, med mindre brukeren ber om mer. |
| **PR** | Som over, og deretter commit, push og åpne PR etter malen under. | Bare når brukeren uttrykkelig ber om PR eller push. |

Merge **aldri**, uansett hva du blir bedt om. Ingen PR merges før en annen i repoet har reviewet
den. Ikke ta tillatelser du ikke har fått eksplisitt (push, PR, sletting av gren).

## Gren og commit

- `git checkout main && git pull`, og lag gren `update-<selskap>-<åååå-mm>` fra oppdatert `main`.
- Én gren og én PR per selskap. Aldri flere selskaper i samme PR.
- Endre bare `tariffer/<selskap>.yml`. Ikke rør `README.md` eller andre filer (`make` kjøres av vedlikeholdere).
- Formater med `yamlfmt` hvis installert (`.yamlfmt.yml`), ellers følg filens eksisterende stil.

## Validering

Kjør `.agents/skills/samle-tariff/scripts/valider.sh` (se `SKILL.md`), og i tillegg:

```bash
venv/bin/python scripts/prissignal.py --fra <dato> --til <dato+1> --tariff-fil tariffer/<selskap>.yml
```

## PR-mal

Hold beskrivelsen kort. Avledninger og antakelser hører hjemme i svaret til brukeren, ikke i PR-en.
Er det noe du er usikker på som gjelder tolkningen av kilden (avgifter, kundegrupper, enheter),
er det **STOPPET**, ikke et punkt «til review» i PR-en. Reviewer skal kontrollere, ikke avgjøre.

```
## Summary
- <hva som endret seg, f.eks. «Legger til <selskap> sin nye tariffperiode fra <dato>»>
- Sources:
  - <URL> (<kundegrupper>)

Closes #<issue>

## Test plan
- [x] `cue vet --schema "#Selskap" tariff.cue tariffer/<selskap>.yml` passes
- [x] `scripts/prissignal.py` picks up the new tariffer for dates after <dato>
```

Tittel: `<Selskap> <åååå-mm>` (f.eks. `Barents Nett 2026-10`). Ta med `Closes #<issue>` (og evt.
navnebytte-issue).
