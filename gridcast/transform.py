"""Turn raw downloads into clean tables."""

import io

import pandas as pd


def parse_demand(csv_text: str) -> pd.DataFrame:
    """Clean one IESO demand file.

    The raw file has three lines of notes, then:

        Date,Hour,Market Demand,Ontario Demand
        2026-01-01,1,19489,16526

    Return a DataFrame with exactly these columns, sorted by time:
        ts_utc      start of the hour, as a timezone-aware UTC timestamp
        ontario_mw  Ontario demand
        market_mw   market demand

    Rules:
      * "Hour" is hour ENDING, 1 to 24. Hour 1 covers 00:00-01:00.
      * Times are EST all year (UTC-5). They never switch to daylight time.
      * If an hour appears twice, keep the last row.
    """
    # 1. Read the CSV, skipping the junk lines above the column names
    df = pd.read_csv(io.StringIO(csv_text), skiprows=3)

    # 2. Work out when each hour starts
    start = pd.to_datetime(df["Date"]) + pd.to_timedelta(df["Hour"] - 1, unit="h")

    # 3. Label the times as EST, then convert to UTC
    ts_utc = start.dt.tz_localize("EST").dt.tz_convert("UTC")

    # 4. Build the clean table
    out = pd.DataFrame(
        {
            "ts_utc": ts_utc,
            "ontario_mw": df["Ontario Demand"],
            "market_mw": df["Market Demand"],
        }
    )

    # 5. Remove repeated hours, then sort by time
    out = out.drop_duplicates("ts_utc", keep="last")
    return out.sort_values("ts_utc").reset_index(drop=True)


def find_missing_hours(df: pd.DataFrame) -> pd.DatetimeIndex:
    """Return every hour missing between the first and last ts_utc in df."""
    # 1. Every hour that should exist, from the first to the last
    expected = pd.date_range(df["ts_utc"].min(), df["ts_utc"].max(), freq="h")

    # 2. Take away the hours we actually have
    return expected.difference(df["ts_utc"])


def parse_weather(payload: dict) -> pd.DataFrame:
    """Clean an Open-Meteo response into ts_utc and temp_c, dropping empty hours."""
    hourly = payload["hourly"]
    df = pd.DataFrame(
        {
            "ts_utc": pd.to_datetime(hourly["time"], utc=True),
            "temp_c": hourly["temperature_2m"],
        }
    )
    return df.dropna().reset_index(drop=True)