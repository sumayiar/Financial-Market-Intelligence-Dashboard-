from __future__ import annotations

import csv
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .api_client import MacroIndicatorRecord, MarketPriceRecord, SectorPerformanceRecord
from .config import Settings


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _sql_path(settings: Settings, name: str) -> Path:
    return settings.project_root / "sql" / name


@contextmanager
def get_connection(settings: Settings):
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(settings.database_path)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


def initialize_database(settings: Settings) -> None:
    schema_sql = _sql_path(settings, "schema.sql").read_text(encoding="utf-8")
    views_sql = _sql_path(settings, "views.sql").read_text(encoding="utf-8")

    with get_connection(settings) as connection:
        connection.executescript(schema_sql)
        connection.executescript(views_sql)
        connection.commit()


def log_refresh_start(settings: Settings, pipeline_mode: str, details: str) -> int:
    started_at = utc_now()
    with get_connection(settings) as connection:
        cursor = connection.execute(
            """
            INSERT INTO refresh_log (pipeline_mode, status, started_at, details)
            VALUES (?, ?, ?, ?)
            """,
            (pipeline_mode, "RUNNING", started_at, details),
        )
        connection.commit()
        return int(cursor.lastrowid)


def log_refresh_complete(settings: Settings, refresh_id: int, status: str, details: str) -> None:
    completed_at = utc_now()
    with get_connection(settings) as connection:
        connection.execute(
            """
            UPDATE refresh_log
            SET status = ?, completed_at = ?, details = ?
            WHERE refresh_id = ?
            """,
            (status, completed_at, details, refresh_id),
        )
        connection.commit()


def upsert_market_prices(settings: Settings, records: list[MarketPriceRecord]) -> None:
    if not records:
        return

    ingested_at = utc_now()
    with get_connection(settings) as connection:
        connection.executemany(
            """
            INSERT INTO market_prices (
                symbol,
                trade_date,
                open_price,
                high_price,
                low_price,
                close_price,
                adjusted_close,
                volume,
                source,
                ingested_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(symbol, trade_date) DO UPDATE SET
                open_price = excluded.open_price,
                high_price = excluded.high_price,
                low_price = excluded.low_price,
                close_price = excluded.close_price,
                adjusted_close = excluded.adjusted_close,
                volume = excluded.volume,
                source = excluded.source,
                ingested_at = excluded.ingested_at
            """,
            [
                (
                    record.symbol,
                    record.trade_date,
                    record.open_price,
                    record.high_price,
                    record.low_price,
                    record.close_price,
                    record.adjusted_close,
                    record.volume,
                    record.source,
                    ingested_at,
                )
                for record in records
            ],
        )
        connection.commit()


def upsert_macro_indicators(settings: Settings, records: list[MacroIndicatorRecord]) -> None:
    if not records:
        return

    ingested_at = utc_now()
    with get_connection(settings) as connection:
        connection.executemany(
            """
            INSERT INTO macro_indicators (
                indicator_id,
                indicator_name,
                observation_date,
                value,
                units,
                frequency,
                source,
                ingested_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(indicator_id, observation_date) DO UPDATE SET
                indicator_name = excluded.indicator_name,
                value = excluded.value,
                units = excluded.units,
                frequency = excluded.frequency,
                source = excluded.source,
                ingested_at = excluded.ingested_at
            """,
            [
                (
                    record.indicator_id,
                    record.indicator_name,
                    record.observation_date,
                    record.value,
                    record.units,
                    record.frequency,
                    record.source,
                    ingested_at,
                )
                for record in records
            ],
        )
        connection.commit()


def upsert_sector_performance(settings: Settings, records: list[SectorPerformanceRecord]) -> None:
    if not records:
        return

    ingested_at = utc_now()
    with get_connection(settings) as connection:
        connection.executemany(
            """
            INSERT INTO sector_performance (
                sector_name,
                snapshot_time,
                performance_pct,
                source,
                ingested_at
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(sector_name, snapshot_time) DO UPDATE SET
                performance_pct = excluded.performance_pct,
                source = excluded.source,
                ingested_at = excluded.ingested_at
            """,
            [
                (
                    record.sector_name,
                    record.snapshot_time,
                    record.performance_pct,
                    record.source,
                    ingested_at,
                )
                for record in records
            ],
        )
        connection.commit()


def export_query_to_csv(settings: Settings, query: str, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with get_connection(settings) as connection:
        cursor = connection.execute(query)
        rows = cursor.fetchall()
        fieldnames = [column[0] for column in cursor.description or []]

    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(row))

    return output_path


def export_powerbi_assets(settings: Settings) -> list[Path]:
    exports = {
        "fact_market_prices.csv": """
            SELECT
                symbol,
                trade_date,
                open_price,
                high_price,
                low_price,
                close_price,
                adjusted_close,
                volume,
                source
            FROM market_prices
            ORDER BY trade_date, symbol
        """,
        "latest_market_snapshot.csv": """
            SELECT *
            FROM vw_latest_market_snapshot
            ORDER BY daily_return_pct DESC, symbol
        """,
        "symbol_performance.csv": """
            SELECT *
            FROM vw_symbol_performance
            ORDER BY period_return_pct DESC, symbol
        """,
        "macro_snapshot.csv": """
            SELECT *
            FROM vw_macro_snapshot
            ORDER BY indicator_id
        """,
        "sector_leaders.csv": """
            SELECT *
            FROM vw_sector_leaders
            ORDER BY performance_pct DESC, sector_name
        """,
    }

    created_files: list[Path] = []
    for file_name, query in exports.items():
        created_files.append(export_query_to_csv(settings, query, settings.export_dir / file_name))

    return created_files
