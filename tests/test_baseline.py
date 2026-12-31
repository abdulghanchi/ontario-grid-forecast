import pandas as pd
import pytest

from gridcast.baseline import last_week_forecast, mape


def test_forecast_uses_same_hour_last_week():
    hours = pd.date_range("2026-01-01", periods=200, freq="h", tz="UTC")
    demand = pd.Series(range(200), index=hours)
    forecast = last_week_forecast(demand)
    assert forecast.iloc[170] == demand.iloc[2]


def test_mape():
    actual = pd.Series([100, 200])
    forecast = pd.Series([90, 220])
    assert mape(actual, forecast) == pytest.approx(10)