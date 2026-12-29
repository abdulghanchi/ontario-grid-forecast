"""Load demand and weather: python -m gridcast.ingest --start 2022 --end 2026"""

import argparse
from datetime import date, timedelta

from gridcast import db, sources, transform


def main() -> None:
    this_year = date.today().year
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=this_year - 4)
    parser.add_argument("--end", type=int, default=this_year)
    args = parser.parse_args()
    if args.start > args.end:
        parser.error("--start must not be after --end")

    engine = db.get_engine()
    db.metadata.create_all(engine)

    for year in range(args.start, args.end + 1):
        demand = transform.parse_demand(sources.download_demand(year))
        missing = transform.find_missing_hours(demand)
        count = db.upsert(engine, db.demand, demand)
        print(f"demand {year}: {count} hours saved, {len(missing)} missing")

        # EST years end at 05:00 UTC on January 1, so fetch one day into the next year.
        last_day = min(date(year + 1, 1, 1), date.today() - timedelta(days=1))
        payload = sources.download_weather(date(year, 1, 1), last_day)
        count = db.upsert(engine, db.weather, transform.parse_weather(payload))
        print(f"weather {year}: {count} hours saved")


if __name__ == "__main__":
    main()
