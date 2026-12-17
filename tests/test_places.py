import pandas as pd
import pytest

from county_health.fips import texas_county_fips
from county_health.sources import places


def fake_places(fips=("48001", "48003", "48005")) -> pd.DataFrame:
    """Made-up rows shaped like the PLACES county table. The values are not real estimates."""
    rows = []
    for i, code in enumerate(fips):
        for measure, category in (("CHECKUP", "PREVENT"), ("DIABETES", "HLTHOUT")):
            for value_type in ("CrdPrv", "AgeAdjPrv"):
                value = 50.0 + i + (0.5 if value_type == "AgeAdjPrv" else 0.0)
                rows.append(
                    {
                        "year": "2023",
                        "stateabbr": "TX",
                        "locationname": f"County {i}",
                        "locationid": code,
                        "category": category.title(),
                        "categoryid": category,
                        "measure": measure.title(),
                        "measureid": measure,
                        "datavaluetypeid": value_type,
                        "data_value": value,
                        "low_confidence_limit": value - 1,
                        "high_confidence_limit": value + 1,
                        "totalpopulation": 1000 * (i + 1),
                    }
                )
    return pd.DataFrame(rows)


def test_validate_reports_coverage_per_measure():
    expected = {"48001", "48003", "48005", "48007"}
    coverage = places.validate_places(fake_places(), expected)
    assert len(coverage) == 4  # 2 measures x 2 value types
    assert (coverage["counties"] == 3).all()
    assert (coverage["missing"] == 1).all()


def test_validate_rejects_missing_columns():
    with pytest.raises(ValueError, match="missing columns"):
        places.validate_places(fake_places().drop(columns=["measureid"]))


def test_validate_rejects_duplicate_rows():
    df = fake_places()
    with pytest.raises(ValueError, match="repeat"):
        places.validate_places(pd.concat([df, df.head(1)]))


def test_to_wide_gives_one_row_per_county():
    wide = places.to_wide(fake_places(), value_type="CrdPrv", category="PREVENT")
    assert list(wide.columns) == ["fips", "CHECKUP"]
    assert list(wide["fips"]) == ["48001", "48003", "48005"]
    assert list(wide["CHECKUP"]) == [50.0, 51.0, 52.0]


def test_to_wide_rejects_empty_selection():
    with pytest.raises(ValueError, match="No rows"):
        places.to_wide(fake_places(), category="NOT_A_CATEGORY")


def test_fetch_rejects_bad_state_abbr():
    with pytest.raises(ValueError):
        places.fetch_places_county("Texas")


@pytest.mark.network
def test_live_download_covers_all_texas_counties():
    """Downloads real data. Run on purpose with:  pytest -m network"""
    df = places.fetch_places_county("TX")
    coverage = places.validate_places(df, set(texas_county_fips()))
    assert not coverage.empty
    assert (coverage["unexpected"] == 0).all()
    assert (coverage["counties"] == 254).any()
