# Kundegrupper

Vi samler inn tre kundegrupper: `husholdning`, `fritid` (hytter/fritidshus) og `liten_næring`
(lavspent næring under 100 000 kWh/år). Andre næringssegmenter (over 100 000 kWh, høyspent,
effekttariffer med effektledd) ignoreres.

## Regel: når skal `liten_næring` med?

Ta `liten_næring` med i samme tariff som `husholdning` (og `fritid`, hvis samme priser) når ett av disse gjelder:

1. **Kilden sier det uttrykkelig** (f.eks. «samme priser for privat- og næringskunder under 100 000 kWh»).
2. **Kilden oppgir egne priser for liten næring**, og prisene er like etter normalisering (se under).

Oppgir kilden egne priser for liten næring som *avviker* fra husholdning, lag en egen tariff med
`kundegrupper: [liten_næring]`.

Sier kilden ingenting om næring og har ingen egne næringspriser: ikke legg til `liten_næring`.
Har forrige periode en kundegruppe som kilden fortsatt dekker, ikke fjern den uten grunn (er den
avviklet, si fra i rapporten).

## Normalisering før sammenligning

Sammenlign uten avgifter ([avgifter.md](avgifter.md)) og i samme enhet (kr/år for fastledd).
Vanlige falske forskjeller (satser i [satser.yml](satser.yml)):

- **Enova i fastleddet:** Næring betaler Enova som årsbeløp, privat per kWh. Ligger Enova inne i
  næringsfastleddet, trekk det fra (`--trekk-enova-naring`) før sammenligning.
- **Mva:** Næringspriser oppgis ofte eks. mva og privatpriser i Nord-Norge har ikke mva. Regn begge
  til uten avgifter.
- **Redusert elavgift** for enkelte næringskoder hører ikke hjemme i tariffen.
- **Avrunding i kilden:** Avvik på inntil ±0,5 kr/mnd (±6 kr/år) per kildekolonne regnes som avrunding,
  ikke reell forskjell. Kjør begge kolonnene sammen med `utled_avgifter.py fastledd --mot-eks`
  ([avgifter.md](avgifter.md)) og bruk `FELLES`-verdien i den sammenslåtte tariffen. Stemmer ikke
  kolonnene med én felles verdi (`INGEN`), eller går det ikke an å bruke `--mot-eks`, og avviket er
  over 6 kr/år: lag egne tariffer per kundegruppe.

## Når prisene er like

Én tariff med alle relevante grupper (`husholdning`, `fritid`, `liten_næring`). Har næring flere
trinn øverst enn husholdning, tas alle trinnene med.

## Rapportering

Oppgi i svaret hvilken av de to reglene som ga `liten_næring`, og hvilke justeringer som ble gjort
før sammenligning.
