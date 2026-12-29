"""Download raw data. Nothing here cleans or changes it."""

from datetime import date

import requests

DEMAND_URL = "https://reports-public.ieso.ca/public/Demand/PUB_Demand_{year}.csv"
WEATHER_URL = "https://archive-api.open-meteo.com/v1/archive"
TORONTO = {"latitude": 43.70, "longitude": -79.42}


def download_demand(year: int) -> str:
    """Return one year of IESO hourly demand as raw CSV text."""
    response = requests.get(DEMAND_URL.format(year=year), timeout=60)
    response.raise_for_status()
    return response.text


def download_weather(start: date, end: date) -> dict:
    """Return hourly Toronto temperatures from Open-Meteo, with times in UTC."""
    response = requests.get(
        WEATHER_URL,
        params={
            **TORONTO,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "hourly": "temperature_2m",
            "timezone": "GMT",
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()
