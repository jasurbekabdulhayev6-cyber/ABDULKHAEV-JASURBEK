# Question 5 (Financial 1) — 7-Step Analysis: Operating Margin and Returns

## 1. Question
Do Health Care common stocks with higher operating margins (`OPM`) deliver stronger subsequent 3-year returns than low-margin peers?

## 2. Prior Research
- **Novy-Marx, R. (2013).** *The other side of value: The gross profitability premium.* Journal of Financial Economics, 108(1), 1–28.
- Shows profitable firms outperform unprofitable peers; we test both `OPM` and Novy-Marx's gross profitability (`GPA = GrossProfit / TotalAssets`).

## 3. Definitions, Calculation Method & Formulas
- Operating margin: $`\mathrm{OPM} = \mathrm{OperatingIncome} / \mathrm{Revenue}`$.
- Gross profitability: $`\mathrm{GPA} = \mathrm{GrossProfit} / \mathrm{TotalAssets}`$.
- 3-year return: $`R_{3Y} = (P_{\mathrm{end}} / P_{\mathrm{start}}) - 1`$, winsorized at 1%–99%.

## 4. Data & Cleaning
- Universe: NASDAQ Health Care common stocks (**885** tickers); valid `OPM` + 3Y return pairs: **880**.

## 5. Results
- **Low OPM:** +0.1% (n=294)
- **Mid OPM:** +45.7% (n=420)
- **High OPM:** +109.8% (n=166)
- Charts: `figures/q5_returns_by_opm_tertile.png`, `figures/q5_returns_by_gpa_tertile.png`.

## 6. Comparison with Prior Research
- Evaluates whether the Novy-Marx (2013) profitability premium holds inside the high-dispersion NASDAQ Health Care sector.

## 7. Sensitivity & Limitations
- Uses current `yfinance` margin snapshots rather than strictly lagged historical filing dates; survivorship bias applies.