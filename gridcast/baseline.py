"""Simple forecast that any model has to beat."""

import pandas as pd

from gridcast import db


def load_demand() -> pd.Series:
    """Load Ontario demand from the database, one value per hour."""
    df = pd.read_sql("SELECT ts_utc, ontario_mw FROM demand ORDER BY ts_utc", db.get_engine())
    df["ts_utc"] = pd.to_datetime(df["ts_utc"], utc=True)
    # asfreq adds a row for any missing hour and leaves its value empty
    return df.set_index("ts_utc")["ontario_mw"].asfreq("h")


def last_week_forecast(demand: pd.Series) -> pd.Series:
    """Predict that each hour matches the same hour one week earlier."""
    return demand.shift(168)


def mape(actual: pd.Series, forecast: pd.Series) -> float:
    """Average error as a percentage of actual demand."""
    error = (actual - forecast).abs()
    return (error / actual).mean() * 100


def main() -> None:
    demand = load_demand()
    forecast = last_week_forecast(demand)
    score = mape(demand.loc["2026"], forecast.loc["2026"])
    print(f"Same hour last week, 2026: {score:.2f}% average error")


if __name__ == "__main__":
    main()