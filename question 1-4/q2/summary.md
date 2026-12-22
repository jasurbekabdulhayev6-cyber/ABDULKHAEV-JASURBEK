# Question 2 (Common 2) — 7-Step Analysis: Return Gap Between Sectors

## 1. Question
How wide is the cumulative return gap between leading and lagging sectors over 2023-12-01 to 2026-11-30, and is cross-sector monthly dispersion trending up or down?

## 2. Prior Research
- **Solnik, B., & Roulet, J. (2000).** *Dispersion as cross-sectional correlation.* Financial Analysts Journal, 56(1), 54–61.
- We apply their cross-sectional dispersion framework to sectors instead of countries.

## 3. Definitions, Calculation Method & Formulas
- Cumulative return: $CR_{s,t} = (P_{s,t} / P_{s,0}) - 1$.
- Monthly dispersion: $\sigma_t = 	ext{sd}_s(r_{s,t})$ across the 11 sectors.

## 4. Data & Cleaning
- Source: `yfinance` adjusted daily closes for the 11 SPDR Sector ETF proxies (`XLK`, `XLV`, `XLF`, etc.).

## 5. Results
- **Best sector:** Technology (+77.7%)
- **Worst sector:** Real Estate (+27.4%)
- **Final gap:** 50.4 percentage points
- **Dispersion trend slope:** 0.0882 pp/month

## 6. Comparison with Prior Research
- Like Solnik & Roulet (2000), cross-sector dispersion fluctuates over time and links inversely to sector co-movement.

## 7. Sensitivity & Limitations
- Uses 11 liquid Sector ETFs as clean proxies; exact cap-weighted NASDAQ-only sector series may differ.