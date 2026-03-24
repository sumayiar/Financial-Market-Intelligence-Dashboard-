-- 1. Latest symbol scorecard for Power BI KPI cards or stakeholder summaries.
SELECT *
FROM vw_latest_market_snapshot
ORDER BY daily_return_pct DESC;

-- 2. Rank symbols by trailing performance to identify short-term momentum leaders.
SELECT *
FROM vw_symbol_performance
ORDER BY trailing_5d_return_pct DESC;

-- 3. Measure average absolute daily price movement as a simple volatility proxy.
WITH daily_returns AS (
    SELECT
        symbol,
        trade_date,
        ROUND(
            CASE
                WHEN LAG(close_price) OVER (PARTITION BY symbol ORDER BY trade_date) IS NULL THEN NULL
                WHEN LAG(close_price) OVER (PARTITION BY symbol ORDER BY trade_date) = 0 THEN NULL
                ELSE (
                    (
                        close_price - LAG(close_price) OVER (PARTITION BY symbol ORDER BY trade_date)
                    ) / LAG(close_price) OVER (PARTITION BY symbol ORDER BY trade_date)
                ) * 100
            END,
            4
        ) AS daily_return_pct
    FROM market_prices
)
SELECT
    symbol,
    ROUND(AVG(ABS(daily_return_pct)), 2) AS avg_absolute_daily_return_pct
FROM daily_returns
WHERE daily_return_pct IS NOT NULL
GROUP BY symbol
ORDER BY avg_absolute_daily_return_pct DESC;

-- 4. Latest macro changes to add economic context to market decisions.
SELECT
    indicator_name,
    latest_observation_date,
    latest_value,
    previous_value,
    absolute_change,
    units
FROM vw_macro_snapshot
ORDER BY indicator_name;

-- 5. Current sector leaders for market rotation analysis.
SELECT
    sector_name,
    performance_pct
FROM vw_sector_leaders
ORDER BY performance_pct DESC;
