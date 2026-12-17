"""County FIPS helpers: normalizing codes and checking that a table covers the counties it should.

Every source in this project is joined on the 5-digit county FIPS code, so these checks run
before any join.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

import pandas as pd

TEXAS_STATE_FIPS = "48"
TEXAS_COUNTY_COUNT = 254


def texas_county_fips() -> frozenset[str]:
    """Return the 254 Texas county FIPS codes.

    Texas DSHS publishes the rule FIPS = 48000 + (county_number * 2) - 1 for county numbers
    1 to 254, which gives the odd codes 48001 to 48507. Source: DSHS, "Texas County Numbers
    and Public Health Regions" (https://dshs.texas.gov/chs/info/info_txco.shtm).
    """
    return frozenset(str(48000 + 2 * n - 1) for n in range(1, TEXAS_COUNTY_COUNT + 1))


def normalize_fips(values: pd.Series) -> pd.Series:
    """Return county FIPS codes as 5-character strings, e.g. 1001 -> "01001".

    Accepts ints, strings, or floats read from CSV (48001.0). Raises ValueError if any value
    is missing or is not 1 to 5 digits, so bad codes fail loudly instead of silently
    dropping out of a join.
    """
    s = values.astype("string").str.strip().str.replace(r"\.0+$", "", regex=True)
    valid = s.str.fullmatch(r"\d{1,5}").fillna(False).astype(bool)
    if not valid.all():
        bad = sorted(set(values[~valid].astype("string").fillna("<missing>")))
        raise ValueError(f"{(~valid).sum()} value(s) are not county FIPS codes: {bad[:10]}")
    return s.str.zfill(5)


@dataclass
class CoverageReport:
    """What a table's FIPS column covers compared with the counties it should cover."""

    n_rows: int
    n_unique: int
    missing: list[str] = field(default_factory=list)
    unexpected: list[str] = field(default_factory=list)
    duplicated: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not (self.missing or self.unexpected or self.duplicated)

    def summary(self) -> str:
        parts = [f"{self.n_rows} rows, {self.n_unique} unique counties"]
        for label, codes in (
            ("missing", self.missing),
            ("unexpected", self.unexpected),
            ("duplicated", self.duplicated),
        ):
            if codes:
                parts.append(f"{len(codes)} {label} (e.g. {', '.join(codes[:5])})")
        return "; ".join(parts) + (" -> OK" if self.ok else " -> PROBLEMS")


def check_coverage(
    fips: pd.Series,
    expected: Iterable[str] | None = None,
    allow_duplicates: bool = False,
) -> CoverageReport:
    """Compare a column of FIPS codes against the expected set of counties.

    With expected=None, only duplicates are checked. Set allow_duplicates=True for long
    tables (several rows per county, e.g. one per measure).
    """
    codes = normalize_fips(fips)
    unique = set(codes)
    report = CoverageReport(n_rows=len(codes), n_unique=len(unique))
    if expected is not None:
        expected = set(expected)
        report.missing = sorted(expected - unique)
        report.unexpected = sorted(unique - expected)
    if not allow_duplicates:
        report.duplicated = sorted(set(codes[codes.duplicated()]))
    return report
