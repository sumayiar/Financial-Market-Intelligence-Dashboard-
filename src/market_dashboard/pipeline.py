from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .api_client import AlphaVantageClient, FredClient
from .config import Settings
from .database import (
    export_powerbi_assets,
    initialize_database,
    log_refresh_complete,
    log_refresh_start,
    upsert_macro_indicators,
    upsert_market_prices,
    upsert_sector_performance,
)
from .sample_data import (
    get_sample_macro_indicator_records,
    get_sample_market_price_records,
    get_sample_sector_performance_records,
)


@dataclass(frozen=True)
class PipelineSummary:
    mode: str
    symbols: tuple[str, ...]
    macro_series: tuple[str, ...]
    market_price_rows: int
    macro_rows: int
    sector_rows: int
    exported_files: tuple[Path, ...] = ()


def refresh_market_data(
    settings: Settings,
    symbols: list[str] | tuple[str, ...] | None = None,
    macro_series: list[str] | tuple[str, ...] | None = None,
    use_sample_data: bool = False,
) -> PipelineSummary:
    initialize_database(settings)

    selected_symbols = tuple(symbols or settings.default_symbols)
    selected_macro_series = tuple(macro_series or settings.default_macro_series.keys())
    refresh_mode = "sample" if use_sample_data else "live"

    refresh_id = log_refresh_start(
        settings,
        pipeline_mode=refresh_mode,
        details=f"symbols={selected_symbols}; macro_series={selected_macro_series}",
    )

    try:
        if use_sample_data:
            market_price_records = get_sample_market_price_records(selected_symbols)
            macro_records = get_sample_macro_indicator_records(selected_macro_series)
            sector_records = get_sample_sector_performance_records()
        else:
            alpha_vantage_client = AlphaVantageClient(settings.alpha_vantage_api_key)
            fred_client = FredClient(settings.fred_api_key)

            market_price_records = []
            for symbol in selected_symbols:
                market_price_records.extend(alpha_vantage_client.fetch_daily_prices(symbol))

            macro_records = []
            for series_id in selected_macro_series:
                series_name = settings.default_macro_series.get(series_id, series_id)
                macro_records.extend(
                    fred_client.fetch_series(series_id=series_id, series_name=series_name)
                )

            try:
                sector_records = alpha_vantage_client.fetch_sector_performance()
            except Exception:
                sector_records = []

        upsert_market_prices(settings, market_price_records)
        upsert_macro_indicators(settings, macro_records)
        upsert_sector_performance(settings, sector_records)

        summary = PipelineSummary(
            mode=refresh_mode,
            symbols=selected_symbols,
            macro_series=selected_macro_series,
            market_price_rows=len(market_price_records),
            macro_rows=len(macro_records),
            sector_rows=len(sector_records),
        )
        log_refresh_complete(
            settings,
            refresh_id=refresh_id,
            status="SUCCESS",
            details=(
                f"market_price_rows={summary.market_price_rows}; "
                f"macro_rows={summary.macro_rows}; "
                f"sector_rows={summary.sector_rows}"
            ),
        )
        return summary
    except Exception as exc:
        log_refresh_complete(
            settings,
            refresh_id=refresh_id,
            status="FAILED",
            details=str(exc),
        )
        raise


def bootstrap_project(
    settings: Settings,
    symbols: list[str] | tuple[str, ...] | None = None,
    macro_series: list[str] | tuple[str, ...] | None = None,
    use_sample_data: bool = False,
) -> PipelineSummary:
    refresh_summary = refresh_market_data(
        settings=settings,
        symbols=symbols,
        macro_series=macro_series,
        use_sample_data=use_sample_data,
    )
    exported_files = tuple(export_powerbi_assets(settings))

    return PipelineSummary(
        mode=refresh_summary.mode,
        symbols=refresh_summary.symbols,
        macro_series=refresh_summary.macro_series,
        market_price_rows=refresh_summary.market_price_rows,
        macro_rows=refresh_summary.macro_rows,
        sector_rows=refresh_summary.sector_rows,
        exported_files=exported_files,
    )
