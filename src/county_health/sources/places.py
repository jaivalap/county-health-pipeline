"""CDC PLACES county estimates: download one state's rows, check them, and reshape them.

Dataset: "PLACES: Local Data for Better Health, County Data" on data.cdc.gov, id swc5-untb.
In the Dec 2025 data.gov catalog this id held the 2025 release (marked public domain), while
the 2024 release had moved to a different id under the ODbL license. Check which release and
license the dataset page shows on the day you download, and record it in docs/decisions.md.

Run:  python -m county_health.sources.places --state TX --out data/raw/places_county_tx.csv
"""

from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path

import pandas as pd
import requests

from county_health.fips import check_coverage, normalize_fips, texas_county_fips

DATASET_ID = "swc5-untb"
RESOURCE_URL = f"https://data.cdc.gov/resource/{DATASET_ID}.csv"
ROW_LIMIT = 100_000  # One state is far below this; hitting it means the result was cut off.

# Column names as listed for this dataset; validate_places() fails if any are missing.
REQUIRED_COLUMNS = (
    "year",
    "stateabbr",
    "locationname",
    "locationid",
    "category",
    "categoryid",
    "measure",
    "measureid",
    "datavaluetypeid",
    "data_value",
    "low_confidence_limit",
    "high_confidence_limit",
    "totalpopulation",
)


def fetch_places_county(state_abbr: str = "TX", timeout: int = 120) -> pd.DataFrame:
    """Download every PLACES county row for one state (long format: county x measure x type)."""
    if not re.fullmatch(r"[A-Z]{2}", state_abbr):
        raise ValueError(f"state_abbr must be two capital letters, got {state_abbr!r}")
    params = {"$where": f"stateabbr = '{state_abbr}'", "$limit": ROW_LIMIT}
    response = requests.get(RESOURCE_URL, params=params, timeout=timeout)
    response.raise_for_status()
    df = pd.read_csv(io.StringIO(response.text), dtype={"locationid": "string", "year": "string"})
    if len(df) >= ROW_LIMIT:
        raise RuntimeError(f"Got {len(df)} rows, the request limit; the download may be cut off.")
    return df


def validate_places(df: pd.DataFrame, expected_fips: set[str] | None = None) -> pd.DataFrame:
    """Check a PLACES table and return one row per measure with its county coverage.

    Raises ValueError if required columns are missing or a county has two values for the
    same measure and value type.
    """
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"PLACES table is missing columns: {missing_cols}")

    df = df.assign(locationid=normalize_fips(df["locationid"]))
    keys = ["locationid", "measureid", "datavaluetypeid"]
    dupes = df[df.duplicated(keys, keep=False)]
    if not dupes.empty:
        raise ValueError(f"{len(dupes)} rows repeat a county/measure/value-type combination")

    rows = []
    for (category, measure, value_type), group in df.groupby(
        ["categoryid", "measureid", "datavaluetypeid"], sort=True
    ):
        report = check_coverage(group["locationid"], expected_fips)
        rows.append(
            {
                "categoryid": category,
                "measureid": measure,
                "datavaluetypeid": value_type,
                "counties": report.n_unique,
                "missing": len(report.missing),
                "unexpected": len(report.unexpected),
                "non_null_values": int(group["data_value"].notna().sum()),
            }
        )
    return pd.DataFrame(rows)


def to_wide(
    df: pd.DataFrame, value_type: str = "CrdPrv", category: str | None = None
) -> pd.DataFrame:
    """Reshape to one row per county and one column per measure (values from data_value).

    value_type is "CrdPrv" (crude prevalence) or "AgeAdjPrv" (age-adjusted prevalence).
    category filters to one category id, e.g. "PREVENT".
    """
    subset = df[df["datavaluetypeid"] == value_type]
    if category is not None:
        subset = subset[subset["categoryid"] == category]
    if subset.empty:
        raise ValueError(f"No rows for value_type={value_type!r}, category={category!r}")
    subset = subset.assign(locationid=normalize_fips(subset["locationid"]))
    wide = subset.pivot(index="locationid", columns="measureid", values="data_value")
    wide.columns.name = None
    return wide.rename_axis("fips").reset_index()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download PLACES county data for one state.")
    parser.add_argument("--state", default="TX", help="Two-letter state abbreviation")
    parser.add_argument("--out", type=Path, default=Path("data/raw/places_county_tx.csv"))
    args = parser.parse_args(argv)

    df = fetch_places_county(args.state)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)

    expected = texas_county_fips() if args.state == "TX" else None
    coverage = validate_places(df, expected)
    print(f"Saved {len(df)} rows to {args.out}")
    print(f"Years in file: {sorted(df['year'].dropna().unique())}")
    print(f"Measures: {coverage['measureid'].nunique()}")
    incomplete = coverage[(coverage["missing"] > 0) | (coverage["unexpected"] > 0)]
    if incomplete.empty:
        print("Every measure covers the expected counties.")
    else:
        print("Measures with coverage gaps:")
        print(incomplete.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
