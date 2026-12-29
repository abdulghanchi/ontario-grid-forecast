# Ontario Grid Forecaster

Forecasts Ontario's hourly electricity demand 24 hours ahead.

**Status:** in progress. Building the data pipeline.

## Run it

Needs Python 3.11+ and Docker.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest

docker compose up -d
python -m gridcast.ingest --start 2022 --end 2026
```

## Roadmap

- [ ] Data pipeline: hourly demand and Toronto weather in PostgreSQL
- [ ] Forecast: same-hour-last-week baseline, gradient boosting, PyTorch
- [ ] API and React dashboard
- [ ] Daily automatic updates

## Data

- Demand: [IESO public reports](https://reports-public.ieso.ca/public/Demand/)
- Weather: [Open-Meteo](https://open-meteo.com/), CC BY 4.0
