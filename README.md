# Financial Market Intelligence Dashboard

A portfolio-ready analytics project that ingests financial market data from external REST APIs, stores it in a SQL-friendly warehouse layer, and prepares curated datasets for interactive dashboards in Power BI.

## Project Highlights

- Built an automated market data pipeline around external REST APIs for daily price history, sector performance, and macroeconomic indicators.
- Queried and processed structured data with SQL to surface KPIs, price trends, sector rotation, and macro performance metrics.
- Prepared Power BI-ready exports that support stakeholder reporting, interactive slicers, and executive-level dashboards.
- Included a sample-data mode so the project can be demonstrated instantly without API credentials.

## Architecture

1. `src/market_dashboard/api_client.py` pulls market data from Alpha Vantage and macro data from FRED.
2. `src/market_dashboard/pipeline.py` orchestrates refreshes, sample data loading, and exports.
3. `sql/schema.sql` and `sql/views.sql` define the warehouse model and reusable analytics views.
4. `exports/` receives CSV files that Power BI can import directly.

## Tech Stack

- Python 3.9+
- SQLite
- SQL window functions for trend and KPI calculations
- REST APIs: Alpha Vantage and FRED
- Power BI for dashboarding

## Quick Start

### 1. Install dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 2. Run the demo pipeline with sample data

```bash
python3 -m src.market_dashboard.cli bootstrap --use-sample-data
```

This creates:

- `data/processed/market_dashboard.db`
- Power BI-ready CSV exports in `exports/`

### 3. Run against live APIs

Copy `.env.example` to `.env`, add your API keys, and then run:

```bash
python3 -m src.market_dashboard.cli bootstrap
```

## CLI Commands

```bash
python3 -m src.market_dashboard.cli init-db
python3 -m src.market_dashboard.cli refresh-data --use-sample-data
python3 -m src.market_dashboard.cli export-powerbi
python3 -m src.market_dashboard.cli bootstrap --symbols AAPL MSFT NVDA SPY --macro-series GDP CPIAUCSL UNRATE
```

## Output Files For Power BI

- `exports/fact_market_prices.csv`
- `exports/latest_market_snapshot.csv`
- `exports/symbol_performance.csv`
- `exports/macro_snapshot.csv`
- `exports/sector_leaders.csv`

These files support KPI cards, trend charts, ranking tables, and sector/macroeconomic analysis pages in Power BI.

## Suggested Dashboard Pages

1. **Market Overview**: latest close, daily return, volume, and 20-day moving average by symbol.
2. **Trend Explorer**: line charts and slicers for symbol performance over time.
3. **Macro Context**: latest GDP, CPI, and unemployment readings with deltas.
4. **Sector Rotation**: ranked sector performance cards and a bar chart for market leadership.

## Repository Structure

```text
.
├── README.md
├── docs/
│   ├── powerbi_dashboard_guide.md
│   └── project_story.md
├── sql/
│   ├── analytics_queries.sql
│   ├── schema.sql
│   └── views.sql
└── src/
    └── market_dashboard/
        ├── api_client.py
        ├── cli.py
        ├── config.py
        ├── database.py
        ├── pipeline.py
        └── sample_data.py
```

## Resume-Ready Summary

- Built interactive dashboards in Power BI to analyze financial and market data from external APIs.
- Queried and processed structured data using SQL to extract trends, KPIs, and performance metrics.
- Integrated REST APIs to collect real-time financial data and automate data updates.
- Delivered data-driven insights to support stakeholder decision-making and market analysis.
