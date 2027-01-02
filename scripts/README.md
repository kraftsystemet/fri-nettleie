# Scripts

Scripts for validation, quality assurance, reference data fetching, and documentation/HTML generation in `fri-nettleie`.

## Execution & Prerequisites

- **Working directory:** All scripts must be run from the repository root.
- **Python environment:** Run `make venv` to create `./venv` with dependencies from `requirements-dev.txt` (invoke scripts with `./venv/bin/python scripts/<script>.py`).
- **API cache:** Scripts that import `cache` cache HTTP requests for 32 hours in `~/.cache/kraftsystemet-fri-nettleie`. Clear the cache with `make clear-cache` when fresh API data is needed.
- **Recommended `make` targets:** `make status`, `make bygg`, `make refdata`, `make nve-data`, `make kilder`, `make clear-cache`.

## Validation & Quality Assurance

All scripts in this section are **read-only** (no file modifications) and print findings to `stdout`/`stderr`.

| Script | Purpose | Inputs / Dependencies |
| --- | --- | --- |
| `check_coverage.py` | Reports missing or non-existing GLNs compared to eSett. | `tariffer/*.yml`, `.statusignore`, `referanse-data/esett/metering_grid_areas.json` |
| `check_overlap_and_gap.py` | Detects overlapping or missing (gap) `gyldig_fra`/`gyldig_til` date ranges per customer group (`husholdning`, `fritid`, `liten_næring`). | `tariffer/*.yml` |
| `check_increasing_levels.py` | Verifies that capacity thresholds (`terskel`) strictly increase and prices (`pris`) do not decrease in `fastledd.terskler`. | `tariffer/*.yml` |
| `check_consessionare.py` | Cross-checks active eSett DSOs against Elhub grid owners, NVE concessionaires, and NVE tariff data. | Elhub/eSett/NVE APIs (cached), `.statusignore` |
| `qa_nve.py` | Fuzzy-compares household tariffs (active 14 days from today) against NVE reference data (±1 øre tolerance on energy charges). | `tariffer/*.yml`, `referanse-data/elhub/grid_owners.json`, `referanse-data/nve/tariffer/privat/*.yml` |

## Documentation & Generation

| Script | Purpose | Usage | Output / Side Effects |
| --- | --- | --- | --- |
| `status.py` | Generates an updated `README.md` with the status table between `<!-- statusstart` and `<!-- statusstop`. | `./venv/bin/python scripts/status.py \| sponge README.md` (`make status`) | Prints to `stdout` (does not edit files in place) |
| `template.py` | Renders HTML pages per grid owner and an overview page from `scripts/templates/*.j2.html`. | `./venv/bin/python scripts/template.py` (`make bygg`) | Overwrites `docs/tariffer/*.html` and `docs/tariffer/index.html` |
| `generate_llms_txt.py` | Generates a compact LLM context file containing active tariffs and interpretation rules. | `./venv/bin/python scripts/generate_llms_txt.py [YYYY-MM-DD] [--dry-run]` | Writes `docs/llm/llms.txt` (or `stdout` with `--dry-run`) |

## Reference Data Fetching

All scripts in this section fetch data from external APIs and write/overwrite files under `referanse-data/`.

| Script | Purpose | Usage / Dependencies | Output |
| --- | --- | --- | --- |
| `get_grid_owner_data.py` | Downloads grid owner metadata (name, GLN, org number) from the Elhub API. | `make refdata` | `referanse-data/elhub/grid_owners.json` |
| `get_metering_point_count.py` | Downloads household metering point counts per grid owner and price area from the Elhub API. | `./venv/bin/python scripts/get_metering_point_count.py` | `referanse-data/elhub/grid_owner_mp_count.json`, `price_area_mp_count.json` |
| `get_mga_data.py` | Downloads Norwegian Metering Grid Areas (MGAs) enriched with DSO codes from the eSett API. | `make refdata` | `referanse-data/esett/metering_grid_areas.json` |
| `get_nve_price_data.py` | Fetches simplified NVE tariffs for upcoming weekday, Friday, and Sunday dates (14+ days ahead). | `./venv/bin/python scripts/get_nve_price_data.py <private\|industry> <output_dir>` (`make nve-data`) | `<output_dir>/*.yml` and `<output_dir>/README.md` |
| `get_consessionaire.sh` | Fetches concessionaire attributes from NVE's ArcGIS MapServer. | Requires `curl`, `jq` | `referanse-data/nve/consessionaires.json` |
| `get_consessionaire_county.sh` | Extracts unique concessionaire-to-county mappings from NVE's monthly tariff data. | Requires `curl`, `clickhouse local`, `jq` | `referanse-data/nve/konsesjonar_fylke.json`, `konsesjonar.json` |

## Collection & Developer Utilities

| Script | Purpose | Usage / Dependencies | Output / Side Effects |
| --- | --- | --- | --- |
| `collect.sh` | Encodes a tariff YAML file as base64 JSON and prints a pre-filled link to the web collector (`innsamler`). | `./scripts/collect.sh <tariff.yml>` (requires `yq`, `jq`, `base64`) | Prints URL to `stdout` |
| `prissignal.py` | Simulates hour-by-hour energy charges (`energiledd`, Europe/Oslo) including exceptions and Norwegian public holidays. | `./venv/bin/python scripts/prissignal.py --fra <ISO> --til <ISO> --tariff-fil <tariff.yml>` | Prints hourly prices to `stdout` |
| `kilder.sh` | Diffs `kilder` URLs in `tariffer/*.yml` against a local `changedetection.io` instance and adds missing URLs. | `./scripts/kilder.sh` (`make kilder`; requires `yq`, `jq`, and `changedetection.io` on `localhost:5000`) | Sends `POST` to `localhost:5000/api/v1/watch` |

## Internal Helper Modules & Templates

Not invoked directly; imported or used by the scripts above:

- **`cache/`** – Configures `requests-cache` (32-hour filesystem cache) on import.
- **`elhub/`** – API client for Elhub (grid owners and metering point counts).
- **`esett/`** – API client for eSett (Norwegian DSOs and MGAs).
- **`nve/`** – API client for NVE's tariff API and ArcGIS concessionaire data.
- **`templates/`** – Jinja2 templates (`netteier.j2.html`, `oversikt.j2.html`) used by `template.py`.
