from __future__ import annotations

from .api_client import MacroIndicatorRecord, MarketPriceRecord, SectorPerformanceRecord


SAMPLE_DATES = [
    "2026-03-09",
    "2026-03-10",
    "2026-03-11",
    "2026-03-12",
    "2026-03-13",
    "2026-03-16",
    "2026-03-17",
    "2026-03-18",
    "2026-03-19",
    "2026-03-20",
]

SAMPLE_CLOSE_SERIES = {
    "AAPL": [214.8, 216.1, 215.6, 218.2, 219.5, 221.0, 220.4, 222.3, 223.1, 224.0],
    "MSFT": [418.5, 420.9, 422.3, 423.0, 425.8, 427.4, 429.2, 431.6, 430.5, 433.1],
    "NVDA": [872.0, 879.5, 883.2, 890.7, 896.1, 901.8, 910.4, 918.2, 915.6, 924.3],
    "SPY": [521.2, 523.8, 524.6, 526.1, 527.4, 529.2, 530.1, 531.8, 532.5, 533.7],
}

SAMPLE_VOLUMES = {
    "AAPL": [58400321, 60124510, 57784212, 61233800, 59441120, 62100412, 60322991, 61411501, 59844022, 62201513],
    "MSFT": [24899211, 25233114, 24490110, 25922401, 26144002, 26590014, 25883210, 27114560, 26310004, 27622018],
    "NVDA": [40233412, 41102998, 42055110, 43544221, 44019018, 45233010, 46122411, 47433520, 46510880, 48220111],
    "SPY": [71110200, 72388410, 73000551, 74111902, 73922988, 75144210, 74420910, 75899212, 75311440, 76655102],
}

SAMPLE_MACRO_SERIES = {
    "GDP": {
        "name": "Gross Domestic Product",
        "units": "Billions of Dollars",
        "frequency": "Quarterly",
        "observations": [
            ("2025-03-31", 28990.2),
            ("2025-06-30", 29124.8),
            ("2025-09-30", 29330.7),
            ("2025-12-31", 29518.6),
        ],
    },
    "CPIAUCSL": {
        "name": "Consumer Price Index",
        "units": "Index 1982-1984=100",
        "frequency": "Monthly",
        "observations": [
            ("2025-10-01", 319.4),
            ("2025-11-01", 320.0),
            ("2025-12-01", 320.6),
            ("2026-01-01", 321.4),
            ("2026-02-01", 322.0),
            ("2026-03-01", 322.8),
        ],
    },
    "UNRATE": {
        "name": "Unemployment Rate",
        "units": "Percent",
        "frequency": "Monthly",
        "observations": [
            ("2025-10-01", 4.2),
            ("2025-11-01", 4.1),
            ("2025-12-01", 4.1),
            ("2026-01-01", 4.0),
            ("2026-02-01", 4.0),
            ("2026-03-01", 3.9),
        ],
    },
}

SAMPLE_SECTOR_PERFORMANCE = {
    "Technology": 2.4,
    "Communication Services": 1.8,
    "Financials": 1.3,
    "Healthcare": 0.9,
    "Industrials": 0.6,
    "Energy": -0.3,
    "Utilities": -0.7,
}


def get_sample_market_price_records(symbols: tuple[str, ...] | list[str] | None = None) -> list[MarketPriceRecord]:
    selected_symbols = tuple(symbols or SAMPLE_CLOSE_SERIES.keys())
    records: list[MarketPriceRecord] = []

    for symbol in selected_symbols:
        close_prices = SAMPLE_CLOSE_SERIES.get(symbol, [])
        volumes = SAMPLE_VOLUMES.get(symbol, [])
        if not close_prices or not volumes:
            continue

        previous_close = round(close_prices[0] * 0.995, 2)
        for trade_date, close_price, volume in zip(SAMPLE_DATES, close_prices, volumes):
            open_price = round(previous_close * 0.998, 2)
            high_price = round(max(open_price, close_price) * 1.01, 2)
            low_price = round(min(open_price, close_price) * 0.99, 2)
            records.append(
                MarketPriceRecord(
                    symbol=symbol,
                    trade_date=trade_date,
                    open_price=open_price,
                    high_price=high_price,
                    low_price=low_price,
                    close_price=close_price,
                    adjusted_close=close_price,
                    volume=volume,
                    source="Sample Dataset",
                )
            )
            previous_close = close_price

    return records


def get_sample_macro_indicator_records(series_ids: tuple[str, ...] | list[str] | None = None) -> list[MacroIndicatorRecord]:
    selected_series = tuple(series_ids or SAMPLE_MACRO_SERIES.keys())
    records: list[MacroIndicatorRecord] = []

    for series_id in selected_series:
        series = SAMPLE_MACRO_SERIES.get(series_id)
        if not series:
            continue

        for observation_date, value in series["observations"]:
            records.append(
                MacroIndicatorRecord(
                    indicator_id=series_id,
                    indicator_name=series["name"],
                    observation_date=observation_date,
                    value=float(value),
                    units=series["units"],
                    frequency=series["frequency"],
                    source="Sample Dataset",
                )
            )

    return records


def get_sample_sector_performance_records() -> list[SectorPerformanceRecord]:
    snapshot_time = "2026-03-24T14:30:00+00:00"
    return [
        SectorPerformanceRecord(
            sector_name=sector_name,
            snapshot_time=snapshot_time,
            performance_pct=performance_pct,
            source="Sample Dataset",
        )
        for sector_name, performance_pct in SAMPLE_SECTOR_PERFORMANCE.items()
    ]
