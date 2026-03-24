DROP VIEW IF EXISTS vw_latest_market_snapshot;

CREATE VIEW vw_latest_market_snapshot AS
WITH ranked_prices AS (
    SELECT
        symbol,
        trade_date,
        close_price,
        volume,
        LAG(close_price) OVER (
            PARTITION BY symbol
            ORDER BY trade_date
        ) AS previous_close_price,
        AVG(close_price) OVER (
            PARTITION BY symbol
            ORDER BY trade_date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ) AS moving_avg_20d,
        ROW_NUMBER() OVER (
            PARTITION BY symbol
            ORDER BY trade_date DESC
        ) AS row_num
    FROM market_prices
)
SELECT
    symbol,
    trade_date AS latest_trade_date,
    ROUND(close_price, 2) AS close_price,
    ROUND(previous_close_price, 2) AS previous_close_price,
    ROUND(close_price - previous_close_price, 2) AS daily_price_change,
    ROUND(
        CASE
            WHEN previous_close_price IS NULL OR previous_close_price = 0 THEN NULL
            ELSE ((close_price - previous_close_price) / previous_close_price) * 100
        END,
        2
    ) AS daily_return_pct,
    volume,
    ROUND(moving_avg_20d, 2) AS moving_avg_20d
FROM ranked_prices
WHERE row_num = 1;

DROP VIEW IF EXISTS vw_symbol_performance;

CREATE VIEW vw_symbol_performance AS
WITH performance_base AS (
    SELECT
        symbol,
        trade_date,
        close_price,
        volume,
        FIRST_VALUE(close_price) OVER (
            PARTITION BY symbol
            ORDER BY trade_date
        ) AS first_close_price,
        LAG(close_price, 5) OVER (
            PARTITION BY symbol
            ORDER BY trade_date
        ) AS close_5d_ago,
        AVG(volume) OVER (
            PARTITION BY symbol
        ) AS avg_volume,
        ROW_NUMBER() OVER (
            PARTITION BY symbol
            ORDER BY trade_date DESC
        ) AS row_num
    FROM market_prices
)
SELECT
    symbol,
    trade_date AS latest_trade_date,
    ROUND(close_price, 2) AS latest_close_price,
    ROUND(first_close_price, 2) AS first_close_price,
    ROUND(
        CASE
            WHEN first_close_price = 0 THEN NULL
            ELSE ((close_price - first_close_price) / first_close_price) * 100
        END,
        2
    ) AS period_return_pct,
    ROUND(
        CASE
            WHEN close_5d_ago IS NULL OR close_5d_ago = 0 THEN NULL
            ELSE ((close_price - close_5d_ago) / close_5d_ago) * 100
        END,
        2
    ) AS trailing_5d_return_pct,
    ROUND(avg_volume, 0) AS avg_volume
FROM performance_base
WHERE row_num = 1;

DROP VIEW IF EXISTS vw_macro_snapshot;

CREATE VIEW vw_macro_snapshot AS
WITH ranked_macro AS (
    SELECT
        indicator_id,
        indicator_name,
        observation_date,
        value,
        units,
        frequency,
        LAG(value) OVER (
            PARTITION BY indicator_id
            ORDER BY observation_date
        ) AS previous_value,
        ROW_NUMBER() OVER (
            PARTITION BY indicator_id
            ORDER BY observation_date DESC
        ) AS row_num
    FROM macro_indicators
)
SELECT
    indicator_id,
    indicator_name,
    observation_date AS latest_observation_date,
    ROUND(value, 2) AS latest_value,
    ROUND(previous_value, 2) AS previous_value,
    ROUND(value - previous_value, 2) AS absolute_change,
    units,
    frequency
FROM ranked_macro
WHERE row_num = 1;

DROP VIEW IF EXISTS vw_sector_leaders;

CREATE VIEW vw_sector_leaders AS
WITH ranked_sector AS (
    SELECT
        sector_name,
        snapshot_time,
        performance_pct,
        ROW_NUMBER() OVER (
            PARTITION BY sector_name
            ORDER BY snapshot_time DESC
        ) AS row_num
    FROM sector_performance
)
SELECT
    sector_name,
    snapshot_time,
    ROUND(performance_pct, 2) AS performance_pct
FROM ranked_sector
WHERE row_num = 1;
