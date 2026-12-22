# Question 2 (Common 2) — 7-Step Analysis (NASDAQ Common Stocks)

## 1. Question
How wide is the cumulative return gap across NASDAQ sectors, and how does monthly dispersion evolve?

## 2. Prior Research
- Solnik, B., & Roulet, J. (2000). *Dispersion as cross-sectional correlation.* Financial Analysts Journal.

## 3. Definitions, Calculation Method & Formulas
- Cap-weighted NASDAQ sector returns from constituent common stocks (no ETF proxies).
- Monthly dispersion:

$$
\sigma_t = \mathrm{sd}_{s}(r_{s,t})
$$



## 4. Data & Cleaning
- Built directly from NASDAQ common stocks in `data/raw/` (top 15 by market cap per sector with available price history).

## 5. Results
- **Best sector:** Technology (+177.1%)
- **Worst sector:** Industrials (+9.0%)
- **Final gap:** 168.1 pp | **Trend slope:** 0.1015 pp/month

## 6. Comparison with Prior Research
- Aligns with Solnik & Roulet (2000) dispersion dynamics on NASDAQ constituents.

## 7. Sensitivity & Limitations
- Uses top-15 constituents per sector for fetch reliability; full-universe weights may shift exact levels.
