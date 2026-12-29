import pandas as pd

from gridcast.transform import find_missing_hours, parse_demand, parse_weather

HEADER = (
    "\\\\Hourly Demand Report,,,\n"
    "\\\\Created at 2026-12-29 07:30:14,,,\n"
    "\\\\For 2026,,,\n"
    "Date,Hour,Market Demand,Ontario Demand\n"
)


def utc(text):
    return pd.Timestamp(text, tz="UTC")


def test_columns_and_values():
    df = parse_demand(HEADER + "2026-01-01,1,19489,16526\n")
    assert list(df.columns) == ["ts_utc", "ontario_mw", "market_mw"]
    assert df.loc[0, "ontario_mw"] == 16526
    assert df.loc[0, "market_mw"] == 19489


def test_hour_1_starts_at_midnight_est():
    df = parse_demand(HEADER + "2026-01-01,1,19489,16526\n")
    assert df.loc[0, "ts_utc"] == utc("2026-01-01 05:00")


def test_hour_24_starts_at_11pm_est():
    df = parse_demand(HEADER + "2026-01-01,24,19000,16000\n")
    assert df.loc[0, "ts_utc"] == utc("2026-01-02 04:00")


def test_summer_does_not_use_daylight_time():
    df = parse_demand(HEADER + "2026-07-14,1,19000,16000\n")
    assert df.loc[0, "ts_utc"] == utc("2026-07-14 05:00")


def test_duplicates_keep_last_and_rows_are_sorted():
    rows = "2026-01-01,2,1,20\n2026-01-01,1,1,10\n2026-01-01,2,1,25\n"
    df = parse_demand(HEADER + rows)
    assert list(df["ontario_mw"]) == [10, 25]
    assert df["ts_utc"].is_monotonic_increasing


def test_finds_missing_hour():
    df = parse_demand(HEADER + "2026-01-01,1,1,10\n2026-01-01,2,1,10\n2026-01-01,4,1,10\n")
    assert list(find_missing_hours(df)) == [utc("2026-01-01 07:00")]


def test_no_missing_hours():
    df = parse_demand(HEADER + "2026-01-01,1,1,10\n2026-01-01,2,1,10\n")
    assert len(find_missing_hours(df)) == 0


def test_weather_drops_empty_hours():
    payload = {
        "hourly": {
            "time": ["2026-01-01T00:00", "2026-01-01T01:00"],
            "temperature_2m": [-3.5, None],
        }
    }
    df = parse_weather(payload)
    assert len(df) == 1
    assert df.loc[0, "ts_utc"] == utc("2026-01-01 00:00")
