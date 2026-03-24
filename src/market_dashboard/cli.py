from __future__ import annotations

import argparse

from .config import get_settings
from .database import export_powerbi_assets, initialize_database
from .pipeline import PipelineSummary, bootstrap_project, refresh_market_data


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Financial Market Intelligence Dashboard pipeline runner."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init-db", help="Create the SQLite schema and analytics views.")

    refresh_parser = subparsers.add_parser(
        "refresh-data",
        help="Refresh market and macro data from APIs or bundled sample data.",
    )
    refresh_parser.add_argument("--symbols", nargs="*", help="Ticker symbols to ingest.")
    refresh_parser.add_argument(
        "--macro-series",
        nargs="*",
        help="FRED series IDs to ingest, such as GDP CPIAUCSL UNRATE.",
    )
    refresh_parser.add_argument(
        "--use-sample-data",
        action="store_true",
        help="Load the bundled sample dataset instead of calling external APIs.",
    )

    subparsers.add_parser(
        "export-powerbi",
        help="Export Power BI-ready CSV files from the SQLite analytics layer.",
    )

    bootstrap_parser = subparsers.add_parser(
        "bootstrap",
        help="Initialize the database, refresh data, and export Power BI assets.",
    )
    bootstrap_parser.add_argument("--symbols", nargs="*", help="Ticker symbols to ingest.")
    bootstrap_parser.add_argument(
        "--macro-series",
        nargs="*",
        help="FRED series IDs to ingest, such as GDP CPIAUCSL UNRATE.",
    )
    bootstrap_parser.add_argument(
        "--use-sample-data",
        action="store_true",
        help="Load the bundled sample dataset instead of calling external APIs.",
    )

    return parser


def _print_summary(summary: PipelineSummary) -> None:
    print("Pipeline completed.")
    print(f"Mode: {summary.mode}")
    print(f"Symbols: {', '.join(summary.symbols)}")
    print(f"Macro series: {', '.join(summary.macro_series)}")
    print(f"Market price rows: {summary.market_price_rows}")
    print(f"Macro rows: {summary.macro_rows}")
    print(f"Sector rows: {summary.sector_rows}")
    if summary.exported_files:
        print("Exported files:")
        for path in summary.exported_files:
            print(f"  - {path}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    settings = get_settings()

    if args.command == "init-db":
        initialize_database(settings)
        print(f"Database initialized at {settings.database_path}")
        return

    if args.command == "refresh-data":
        summary = refresh_market_data(
            settings=settings,
            symbols=args.symbols,
            macro_series=args.macro_series,
            use_sample_data=args.use_sample_data,
        )
        _print_summary(summary)
        return

    if args.command == "export-powerbi":
        created_files = export_powerbi_assets(settings)
        print("Power BI assets exported:")
        for file_path in created_files:
            print(f"  - {file_path}")
        return

    if args.command == "bootstrap":
        summary = bootstrap_project(
            settings=settings,
            symbols=args.symbols,
            macro_series=args.macro_series,
            use_sample_data=args.use_sample_data,
        )
        _print_summary(summary)
        return

    parser.error("Unsupported command.")


if __name__ == "__main__":
    main()
