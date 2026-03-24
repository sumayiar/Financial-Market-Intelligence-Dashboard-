from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


@dataclass(frozen=True)
class Settings:
    project_root: Path = PROJECT_ROOT
    database_path: Path = PROJECT_ROOT / "data" / "processed" / "market_dashboard.db"
    export_dir: Path = PROJECT_ROOT / "exports"
    default_symbols: tuple[str, ...] = ("AAPL", "MSFT", "NVDA", "SPY")
    default_macro_series: dict[str, str] = field(
        default_factory=lambda: {
            "GDP": "Gross Domestic Product",
            "CPIAUCSL": "Consumer Price Index",
            "UNRATE": "Unemployment Rate",
        }
    )
    alpha_vantage_api_key: str = ""
    fred_api_key: str = ""


def get_settings() -> Settings:
    _load_env_file(PROJECT_ROOT / ".env")

    return Settings(
        alpha_vantage_api_key=os.getenv("ALPHA_VANTAGE_API_KEY", ""),
        fred_api_key=os.getenv("FRED_API_KEY", ""),
    )
