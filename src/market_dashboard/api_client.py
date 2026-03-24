from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


ALPHA_VANTAGE_BASE_URL = "https://www.alphavantage.co/query"
FRED_OBSERVATIONS_URL = "https://api.stlouisfed.org/fred/series/observations"


class ApiResponseError(RuntimeError):
    """Raised when an upstream API returns an invalid or unusable payload."""


@dataclass(frozen=True)
class MarketPriceRecord:
    symbol: str
    trade_date: str
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    adjusted_close: float
    volume: int
    source: str


@dataclass(frozen=True)
class MacroIndicatorRecord:
    indicator_id: str
    indicator_name: str
    observation_date: str
    value: float
    units: str
    frequency: str
    source: str


@dataclass(frozen=True)
class SectorPerformanceRecord:
    sector_name: str
    snapshot_time: str
    performance_pct: float
    source: str


class AlphaVantageClient:
    def __init__(self, api_key: str, timeout_seconds: int = 30) -> None:
        if not api_key:
            raise ValueError("ALPHA_VANTAGE_API_KEY is required for live market refreshes.")

        self.api_key = api_key
        self.timeout_seconds = timeout_seconds

    def _get(self, params: dict[str, str]) -> dict:
        query_string = urlencode(params)
        request_url = f"{ALPHA_VANTAGE_BASE_URL}?{query_string}"
        try:
            with urlopen(request_url, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise ApiResponseError(f"Alpha Vantage request failed: {exc}") from exc
        except URLError as exc:
            raise ApiResponseError(f"Alpha Vantage request failed: {exc}") from exc

        if "Error Message" in payload:
            raise ApiResponseError(payload["Error Message"])
        if "Note" in payload:
            raise ApiResponseError(payload["Note"])

        return payload

    def fetch_daily_prices(self, symbol: str) -> list[MarketPriceRecord]:
        payload = self._get(
            {
                "function": "TIME_SERIES_DAILY_ADJUSTED",
                "symbol": symbol,
                "outputsize": "compact",
                "apikey": self.api_key,
            }
        )
        time_series = payload.get("Time Series (Daily)", {})
        if not time_series:
            raise ApiResponseError(f"No daily price history returned for {symbol}.")

        records: list[MarketPriceRecord] = []
        for trade_date, values in sorted(time_series.items()):
            records.append(
                MarketPriceRecord(
                    symbol=symbol,
                    trade_date=trade_date,
                    open_price=float(values["1. open"]),
                    high_price=float(values["2. high"]),
                    low_price=float(values["3. low"]),
                    close_price=float(values["4. close"]),
                    adjusted_close=float(values["5. adjusted close"]),
                    volume=int(float(values["6. volume"])),
                    source="Alpha Vantage",
                )
            )

        return records

    def fetch_sector_performance(self) -> list[SectorPerformanceRecord]:
        payload = self._get({"function": "SECTOR", "apikey": self.api_key})
        sector_block = payload.get("Rank A: Real-Time Performance") or payload.get(
            "Rank B: 1 Day Performance",
            {},
        )
        if not sector_block:
            return []

        snapshot_time = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        records: list[SectorPerformanceRecord] = []
        for sector_name, raw_value in sector_block.items():
            cleaned_value = str(raw_value).replace("%", "").strip()
            if not cleaned_value:
                continue
            records.append(
                SectorPerformanceRecord(
                    sector_name=sector_name,
                    snapshot_time=snapshot_time,
                    performance_pct=float(cleaned_value),
                    source="Alpha Vantage",
                )
            )
        return records


class FredClient:
    def __init__(self, api_key: str, timeout_seconds: int = 30) -> None:
        if not api_key:
            raise ValueError("FRED_API_KEY is required for live macro refreshes.")

        self.api_key = api_key
        self.timeout_seconds = timeout_seconds

    def fetch_series(
        self,
        series_id: str,
        series_name: str,
        limit: int = 24,
        units: str = "",
    ) -> list[MacroIndicatorRecord]:
        query_string = urlencode(
            {
                "series_id": series_id,
                "api_key": self.api_key,
                "file_type": "json",
                "sort_order": "desc",
                "limit": limit,
            }
        )
        request_url = f"{FRED_OBSERVATIONS_URL}?{query_string}"

        try:
            with urlopen(request_url, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise ApiResponseError(f"FRED request failed: {exc}") from exc
        except URLError as exc:
            raise ApiResponseError(f"FRED request failed: {exc}") from exc

        observations = payload.get("observations", [])
        if not observations:
            raise ApiResponseError(f"No observations returned for FRED series {series_id}.")

        records: list[MacroIndicatorRecord] = []
        for item in reversed(observations):
            raw_value = item.get("value", "")
            if raw_value in {"", "."}:
                continue

            records.append(
                MacroIndicatorRecord(
                    indicator_id=series_id,
                    indicator_name=series_name,
                    observation_date=item["date"],
                    value=float(raw_value),
                    units=units,
                    frequency=item.get("frequency", payload.get("frequency_short", "Unknown")),
                    source="FRED",
                )
            )

        return records
