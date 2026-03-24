# Project Story

## Portfolio Description

Financial Market Intelligence Dashboard is an end-to-end analytics project that combines REST API ingestion, SQL-based transformation, and Power BI reporting to monitor asset performance and macroeconomic signals. The pipeline collects structured data from market and economic data providers, loads it into a relational analytics layer, and exports curated datasets for interactive dashboards.

## Resume Bullets

- Built interactive dashboards in Power BI to analyze financial and market data from external APIs.
- Queried and processed structured data using SQL to extract trends, KPIs, and performance metrics.
- Integrated REST APIs to collect real-time financial data and automate data updates.
- Delivered data-driven insights to support stakeholder decision-making and market analysis.

## Interview Walkthrough

1. The ingestion layer calls Alpha Vantage for equity and sector data and FRED for macroeconomic indicators.
2. The project stores normalized records in SQLite and uses SQL views to calculate reusable KPIs and trend metrics.
3. Curated CSV exports feed Power BI dashboards for business users who want fast, interactive analysis.
4. A sample-data mode makes the project easy to demo without relying on live API keys during interviews or portfolio reviews.
