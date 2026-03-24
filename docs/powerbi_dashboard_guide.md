# Power BI Dashboard Guide

This project prepares SQL-curated exports so Power BI can focus on visualization instead of data wrangling.

## Recommended Data Sources

Import these CSV files from `exports/` into Power BI:

- `fact_market_prices.csv`
- `latest_market_snapshot.csv`
- `symbol_performance.csv`
- `macro_snapshot.csv`
- `sector_leaders.csv`

If you prefer a direct database connection, you can also connect Power BI to `data/processed/market_dashboard.db` through an SQLite-compatible ODBC driver.

## Suggested Report Pages

### 1. Market Overview

- KPI cards: latest close, daily return, 20-day moving average
- Clustered bar chart: daily return by symbol
- Table: latest snapshot with volume and price change
- Slicers: symbol and trade date

### 2. Trend Explorer

- Line chart: `close_price` by `trade_date`
- Area chart: `volume` by `trade_date`
- Drill-through: symbol-specific trend detail

### 3. Macro Context

- KPI cards: latest GDP, CPI, and unemployment rate
- Table or matrix: previous value vs. current value
- Bar chart: absolute macro changes

### 4. Sector Rotation

- Ranked bar chart: sector performance
- Highlight card: top-performing sector
- Conditional formatting in a table for positive and negative momentum

## Example DAX Measures

```DAX
Average Close Price = AVERAGE('fact_market_prices'[close_price])

Total Volume = SUM('fact_market_prices'[volume])

Best Daily Return =
MAX('latest_market_snapshot'[daily_return_pct])

Top Sector Return =
MAX('sector_leaders'[performance_pct])
```

## Stakeholder Storyline

- Show which tracked symbols are outperforming today.
- Compare short-term performance against the broader ETF benchmark.
- Add macro context to explain whether price movement aligns with inflation, GDP, or labor trends.
- Use sector performance to highlight risk-on versus defensive positioning.
