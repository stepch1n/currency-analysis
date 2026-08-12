# USD / EUR / RUB Exchange Rate Analysis (NBRB)

A Python project that pulls historical BYN exchange rates for USD, EUR, and RUB
from the National Bank of the Republic of Belarus (NBRB) public API, stores
them in SQLite, and analyzes trends, volatility, and correlation between
currencies.

## Tech stack

- **Python** — data collection and processing
- **requests** — API calls
- **SQLite** — local storage
- **pandas** — analysis (rolling stats, correlation)
- **matplotlib** — visualization

## What it does

1. Fetches daily exchange rates (Aug 2023 – Aug 2025) for USD, EUR, and RUB
   against BYN via NBRB's public REST API (`api.nbrb.by`).
2. Normalizes RUB (quoted by the source per 100 rubles) to a per-1 basis, so
   all three currencies are comparable in the same units.
3. Stores the data in SQLite, in a single table keyed on `(currency, date)`.
4. Aggregates monthly average rates per currency with SQL (`GROUP BY`).
5. Computes a 30-day rolling average and rolling volatility (standard
   deviation) per currency with pandas.
6. Visualizes:
   - a single-currency chart — raw rate vs. its 30-day rolling average
   - a multi-currency comparison chart — all three currencies normalized to
     an index starting at 100, so they're comparable despite different price
     scales
7. Computes pairwise correlation between currencies — both on raw price
   levels and on daily % returns, to check whether the correlation is driven
   by a shared long-term trend rather than genuine day-to-day co-movement.

## Key findings

- USD/BYN peaked around **3.6** in December 2024, then declined to **~2.9**
  by mid-2025.
- RUB/BYN rose steadily across the ~2-year window, diverging from USD's
  rise-then-fall pattern.
- USD–EUR correlation: **0.72** (levels) / **0.69** (daily returns) —
  moderately strong co-movement.
- USD–RUB correlation: **-0.77** (levels) / **-0.69** (daily returns) —
  negative, and only partly a trend artifact; the relationship holds up
  after removing the trend.
- EUR–RUB correlation: **-0.52** (levels) / **-0.55** (daily returns).

## How to run

```bash
pip install requests pandas matplotlib
python currency_analysis.py
```

Charts open in separate windows; the console prints monthly averages and
correlation results.

## Possible extensions

- Add more currencies
- Extend the date range
- Simple trend forecasting

Data source: [National Bank of the Republic of Belarus](https://www.nbrb.by)
