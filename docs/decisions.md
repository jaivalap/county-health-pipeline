# Decision log

One entry per choice that changes results. Newest at the bottom. Mark anything not yet
checked as **TODO** rather than guessing.

## D-001: Expected Texas counties come from the DSHS FIPS rule (Dec 16, 2026)

`texas_county_fips()` builds the 254 codes from the DSHS rule (see data_sources.md).
TODO: cross-check against the Census county list once the ACS step exists.

## D-002: Raw data is never committed (Dec 16, 2026)

Everything in `data/raw/` and `data/processed/` is rebuilt by scripts. This keeps the repo
small and avoids redistributing files whose terms may change between releases.

## D-003: PLACES dataset and release

Dataset id `swc5-untb` on data.cdc.gov.
TODO on first download: record the release name, the `year` values in the file, the license
shown on the dataset page, and the access date.

## D-004: Crude or age-adjusted PLACES values

TODO: decide before modeling. The data has both (`CrdPrv`, `AgeAdjPrv`).

## D-005: How HPSA designations become a county variable

TODO: decide before writing the HPSA step (whole county designated? any part? population or
facility designations included?).
