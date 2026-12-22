# Question 4 (Common 4) — 7-Step Analysis (NASDAQ Common Stocks)

## 1. Question
Around volume spikes on NASDAQ common stocks, do abnormal returns concentrate before or after the spike?

## 2. Prior Research
- Gervais, S., Kaniel, R., & Mingelgrin, D. H. (2001). *The high-volume return premium.* Journal of Finance.

## 3. Definitions, Calculation Method & Formulas
- Spike: $`V_{i,t} > Q_{0.90}(V_{i, t-49..t})`$; market-adjusted CAR relative to NASDAQ composite sector mean.

## 4. Data & Cleaning
- Total volume-spike events: **11898** across NASDAQ common stocks (no ETF proxies).

## 5. Results
- **5d:** Pre +0.075%, Post +0.111%
- **10d:** Pre +0.045%, Post +0.311%
- **20d:** Pre -0.007%, Post +0.510%

## 6. Comparison with Prior Research
- Evaluates whether high-volume return drift persists directly on NASDAQ common stocks.

## 7. Sensitivity & Limitations
- Subsetted to top-15 constituents per sector for download speed; delisted tickers excluded.
