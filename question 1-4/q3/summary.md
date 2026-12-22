# Question 3 (Common 3) — 7-Step Analysis (NASDAQ Common Stocks)

## 1. Question
Do NASDAQ sectors move together, and does sharp-day correlation remain elevated after volatility adjustment?

## 2. Prior Research
- Forbes, K. J., & Rigobon, R. (2002). *No contagion, only interdependence.* Journal of Finance.

## 3. Definitions, Calculation Method & Formulas
- Forbes-Rigobon adjustment: $`\rho^* = \rho / \sqrt{1 + \delta(1-\rho^2)}`$ on NASDAQ sector return series.

## 4. Data & Cleaning
- Computed from NASDAQ common-stock sector panels (no ETF proxies).

## 5. Results
- **Calm-day avg corr:** 0.1368 | **Sharp raw:** 0.6188 | **Forbes-Rigobon adj:** 0.1841

## 6. Comparison with Prior Research
- Tests mechanical volatility inflation vs. genuine co-movement on NASDAQ stocks.

## 7. Sensitivity & Limitations
- Equal/cap-weighted sector composites depend on constituent coverage.
