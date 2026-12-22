# Question 3 (Common 3) — 7-Step Analysis: Do Sectors Move Together?

## 1. Question
How strongly do sectors co-move on average, and does correlation truly increase on sharp market days after adjusting for volatility?

## 2. Prior Research
- **Forbes, K. J., & Rigobon, R. (2002).** *No contagion, only interdependence.* Journal of Finance, 57(5), 2223–2261.
- Demonstrates that raw correlations rise mechanically during high-volatility episodes.

## 3. Definitions, Calculation Method & Formulas
- Sharp days: top 10% of $|R_{m,t}|$ using Nasdaq Composite (`^IXIC`).
- Volatility-adjusted correlation: $ho^* = ho / \sqrt{1 + \delta(1-ho^2)}$, where $\delta = 	ext{Var}(R_m|	ext{sharp})/	ext{Var}(R_m|	ext{calm}) - 1$.

## 4. Data & Cleaning
- Daily aligned returns: **750** trading days across 11 sector ETFs + `^IXIC`.

## 5. Results
- **Calm-day avg pairwise corr:** 0.2965
- **Sharp-day raw avg corr:** 0.6481
- **Forbes-Rigobon adjusted sharp-day corr:** 0.2189

## 6. Comparison with Prior Research
- Comparing raw vs. adjusted correlations tests whether sharp-day spikes reflect true contagion or simply higher market variance.

## 7. Sensitivity & Limitations
- Uses 11 liquid Sector ETF proxies and a fixed 60-day rolling window.