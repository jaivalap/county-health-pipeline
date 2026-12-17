# Data sources

Rules for every source:

1. Raw files are downloaded by a script into `data/raw/` and never committed.
2. Before using a new release, check its license on the publisher's page and record the
   release, data year, URL and access date in [decisions.md](decisions.md).
3. Cite the source wherever its numbers appear.

## CDC PLACES: Local Data for Better Health, county data

- Page: https://data.cdc.gov/d/swc5-untb
- Methodology: https://www.cdc.gov/places
- Terms: the data.gov catalog entry for the 2025 county release (metadata dated Dec 2025)
  marks it public domain. The 2024 release has its own catalog entry with the ODbL license.
  The dataset id `swc5-untb` held the 2025 release at that time; it may hold a newer release
  now. Check the page on the day you download.
- Notes: PLACES values are model-based small-area estimates, not direct survey counts. Read
  the methodology before treating them as outcomes in a model with demographic covariates.
- Status: download script written; live download not yet run.

## CDC/ATSDR Social Vulnerability Index (SVI)

- Page: https://www.atsdr.cdc.gov/place-health/php/svi/svi-data-documentation-download.html
- Terms: CDC's document archive marks SVI public domain. CDC gives a suggested citation on
  the download page (year, U.S. or state file, access date).
- Notes: CDC cautions against comparing SVI releases from different years.
- Status: planned.

## HRSA Health Professional Shortage Areas (HPSA)

- Page: https://data.hrsa.gov/data/download
- Terms: the data.gov listing for HRSA's shortage-designation data marks it public domain
  (CC0), and HRSA's data-sources page lists no usage limitations for HPSA data.
- Status: planned. Designations can be geographic, population-based or facility-based, so the
  rule for turning them into a county-level flag has to be written down first.

## U.S. Census Bureau, American Community Survey (via the Census Data API)

- Terms: https://www.census.gov/data/developers/terms-of-service.html
- Requirement: any app that uses the API must display: "This product uses the Census Bureau
  Data API but is not endorsed or certified by the Census Bureau." It also may not use the
  Census Bureau name to imply endorsement.
- Status: planned.

## Texas county FIPS list

- Source: Texas DSHS, "Texas County Numbers and Public Health Regions",
  https://dshs.texas.gov/chs/info/info_txco.shtm
- Rule used: FIPS = 48000 + (county number x 2) - 1, for county numbers 1 to 254.
