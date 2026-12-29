"""Database tables and saving."""

import os

import pandas as pd
from sqlalchemy import Column, DateTime, Engine, Float, MetaData, Table, create_engine
from sqlalchemy.dialects.postgresql import insert

DEFAULT_URL = "postgresql+psycopg://grid:grid@localhost:5432/grid"

metadata = MetaData()

demand = Table(
    "demand",
    metadata,
    Column("ts_utc", DateTime(timezone=True), primary_key=True),
    Column("ontario_mw", Float, nullable=False),
    Column("market_mw", Float, nullable=False),
)

weather = Table(
    "weather",
    metadata,
    Column("ts_utc", DateTime(timezone=True), primary_key=True),
    Column("temp_c", Float, nullable=False),
)


def get_engine() -> Engine:
    return create_engine(os.environ.get("DATABASE_URL", DEFAULT_URL))


def upsert(engine: Engine, table: Table, df: pd.DataFrame, batch: int = 5000) -> int:
    """Insert rows, updating any hour that already exists. Safe to run repeatedly."""
    rows = df.to_dict("records")
    statement = insert(table)
    statement = statement.on_conflict_do_update(
        index_elements=["ts_utc"],
        set_={c.name: statement.excluded[c.name] for c in table.columns if not c.primary_key},
    )
    with engine.begin() as connection:
        for i in range(0, len(rows), batch):
            connection.execute(statement, rows[i : i + batch])
    return len(rows)
