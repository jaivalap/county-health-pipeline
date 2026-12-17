# county-health-pipeline

A small Python package that downloads public county-level health data, checks that each table
covers the right counties, and joins the tables on the 5-digit county FIPS code. Texas is the
first worked example.

> **Status: early setup (Dec 2026).** So far only the CDC PLACES download and the FIPS checks
> exist. The offline tests pass; the live PLACES download has not been run yet. Nothing below
> is a finding.

## First analysis question

**Among Texas counties, are primary-care Health Professional Shortage Area (HPSA) designations
associated with lower use of preventive care, as estimated by CDC PLACES, after accounting for
social vulnerability and demographics?**

This is a county-level (ecological) association, not a causal claim. See
[docs/analysis_plan.md](docs/analysis_plan.md) for the decisions to make before running any model.

## Data sources

| Source | Used for | Terms (checked Dec 16, 2026) | In pipeline |
|--------|----------|------------------------------|-------------|
| [CDC PLACES, county data](https://data.cdc.gov/d/swc5-untb) | Preventive-care outcomes | Public domain for the 2025 release; confirm on the dataset page when you download | Yes |
| [CDC/ATSDR Social Vulnerability Index](https://www.atsdr.cdc.gov/place-health/php/svi/svi-data-documentation-download.html) | Covariates | Public domain; cite with CDC's suggested citation | Planned |
| [HRSA HPSA designations](https://data.hrsa.gov/data/download) | Exposure | Public domain (CC0) | Planned |
| [Census ACS via the Census Data API](https://www.census.gov/data/developers/terms-of-service.html) | Covariates | API terms require the notice below | Planned |

Raw downloads go in `data/raw/` and are **never committed**. Anyone can rebuild them with the
scripts. Details, citations and access dates: [docs/data_sources.md](docs/data_sources.md).

*Once the ACS step is added: This product uses the Census Bureau Data API but is not endorsed or
certified by the Census Bureau.*

## Setup (macOS)

```bash
cd county-health-pipeline
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

```bash
pytest                    # offline tests (made-up data, no downloads)
pytest -m network         # live test: downloads Texas PLACES data
python -m county_health.sources.places --state TX --out data/raw/places_county_tx.csv
ruff check .              # lint
```

## Repository layout

```
src/county_health/fips.py            FIPS normalizing and county-coverage checks
src/county_health/sources/places.py  CDC PLACES download, checks, reshape
tests/                               pytest tests (offline by default)
docs/                                data sources, decision log, analysis plan
sas/                                 planned SAS cross-check of the main model
data/raw/, data/processed/           local only, gitignored
```

## Tentative timeline

Targets, not promises. Update this table in a `docs(readme)` commit whenever it changes.

| Dates | Goal | Done when |
|-------|------|-----------|
| Dec 16-20, 2026 | Initial commit; run tests and the live PLACES download on a Mac | `pytest -m network` passes; PLACES release and license recorded in the decision log |
| Dec 21, 2026 - Jan 3, 2027 | Holiday buffer; SVI county download and checks | SVI covers all 254 counties, with tests |
| Jan 4-10, 2027 | HPSA download; write down how designations map to a county flag *before* coding it | Rule written in the decision log; tests pass |
| Jan 11-17, 2027 | ACS download; build one joined county table | Coverage report for every source |
| Jan 18-24, 2027 | Finalize the analysis plan (outcome, covariates, model) before fitting anything | Plan committed |
| Jan 25 - Feb 14, 2027 | Analysis 1: descriptive tables, then regression and robustness checks | Results reproducible from one command |
| Feb 15-28, 2027 | Optional SAS cross-check of the main model; documentation pass | Python and SAS coefficients agree |
| Mar 1-15, 2027 | Write-up; tag v0.1.0 | Write-up states limitations alongside results |

## Commit convention

`type(scope): summary`, for example `feat(svi): add county download`.
Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`.

## License

Code: MIT (see [LICENSE](LICENSE)). The data belongs to its publishers and is not included in
this repository.
