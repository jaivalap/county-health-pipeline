import pandas as pd
import pytest

from county_health.fips import check_coverage, normalize_fips, texas_county_fips


def test_texas_has_254_odd_codes_from_48001_to_48507():
    codes = texas_county_fips()
    assert len(codes) == 254
    assert min(codes) == "48001"
    assert max(codes) == "48507"
    assert all(code.startswith("48") and int(code) % 2 == 1 for code in codes)


def test_normalize_pads_and_strips_float_suffix():
    result = normalize_fips(pd.Series([1001, "48001", "48001.0", " 6037 "]))
    assert list(result) == ["01001", "48001", "48001", "06037"]


@pytest.mark.parametrize("bad", ["48A01", "480011", "", None])
def test_normalize_rejects_non_fips(bad):
    with pytest.raises(ValueError):
        normalize_fips(pd.Series(["48001", bad]))


def test_coverage_flags_missing_unexpected_and_duplicates():
    expected = {"48001", "48003", "48005"}
    report = check_coverage(pd.Series(["48001", "48001", "48007"]), expected)
    assert report.missing == ["48003", "48005"]
    assert report.unexpected == ["48007"]
    assert report.duplicated == ["48001"]
    assert not report.ok


def test_coverage_ok_for_full_texas_list():
    codes = pd.Series(sorted(texas_county_fips()))
    report = check_coverage(codes, texas_county_fips())
    assert report.ok
    assert "OK" in report.summary()


def test_coverage_can_allow_duplicates_for_long_tables():
    report = check_coverage(pd.Series(["48001", "48001"]), {"48001"}, allow_duplicates=True)
    assert report.ok
