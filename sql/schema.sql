PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS market_prices (
    symbol TEXT NOT NULL,
    trade_date TEXT NOT NULL,
    open_price REAL NOT NULL,
    high_price REAL NOT NULL,
    low_price REAL NOT NULL,
    close_price REAL NOT NULL,
    adjusted_close REAL NOT NULL,
    volume INTEGER NOT NULL,
    source TEXT NOT NULL,
    ingested_at TEXT NOT NULL,
    PRIMARY KEY (symbol, trade_date)
);

CREATE TABLE IF NOT EXISTS macro_indicators (
    indicator_id TEXT NOT NULL,
    indicator_name TEXT NOT NULL,
    observation_date TEXT NOT NULL,
    value REAL NOT NULL,
    units TEXT NOT NULL,
    frequency TEXT NOT NULL,
    source TEXT NOT NULL,
    ingested_at TEXT NOT NULL,
    PRIMARY KEY (indicator_id, observation_date)
);

CREATE TABLE IF NOT EXISTS sector_performance (
    sector_name TEXT NOT NULL,
    snapshot_time TEXT NOT NULL,
    performance_pct REAL NOT NULL,
    source TEXT NOT NULL,
    ingested_at TEXT NOT NULL,
    PRIMARY KEY (sector_name, snapshot_time)
);

CREATE TABLE IF NOT EXISTS refresh_log (
    refresh_id INTEGER PRIMARY KEY AUTOINCREMENT,
    pipeline_mode TEXT NOT NULL,
    status TEXT NOT NULL,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    details TEXT
);

CREATE INDEX IF NOT EXISTS idx_market_prices_symbol_date
    ON market_prices (symbol, trade_date DESC);

CREATE INDEX IF NOT EXISTS idx_macro_indicators_id_date
    ON macro_indicators (indicator_id, observation_date DESC);

CREATE INDEX IF NOT EXISTS idx_sector_performance_snapshot
    ON sector_performance (snapshot_time DESC, sector_name);
