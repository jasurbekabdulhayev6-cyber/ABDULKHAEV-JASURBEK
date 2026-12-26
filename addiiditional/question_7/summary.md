# Question 7 (Financial 3) — 7-Step Analysis: Analyst EPS Estimate Errors

## 1. Question
In which Health Care industry were analysts' EPS estimates most wrong? How were consensus estimates revised 90, 60, 30, and 7 days before the announcement, and do errors systematically lean optimistic?

## 2. Prior Research
- **Easterwood, J. C., & Nutt, S. R. (1999).** *Inefficiency in analysts' earnings forecasts: Systematic misreaction or systematic optimism?* Journal of Finance, 54(5), 1777–1797 (DOI: `10.1111/0022-1082.00166`).
- Analysts tend to underreact to bad news and overreact to good news, creating systematic optimism. (Note: the unrelated Paul C. Nutt 1999 management paper is excluded.)

## 3. Definitions, Calculation Method & Formulas
- **Course guide formula (unstable when Actual EPS is near zero):**
  $$e_{i,q} = \frac{Est_{i,q} - Actual_{i,q}}{|Actual_{i,q}|}$$
- Main price-scaled formula:

$$
e^{P}_{i,q} = \frac{\mathrm{Est}_{i,q} - \mathrm{Actual}_{i,q}}{P_{i,t^*-11}}
$$
- **Optimism / Lean test:** Share of positive errors ($`Est > Actual`$) tested against 50% using a two-sided binomial test.

## 4. Data & Cleaning
- Source file: `question_7\data\eps_errors.csv`
- Valid observations (excluding `Unknown` industry): **15003**
- Main metric used: `e_price_scaled`

## 5. Results
- **Highest median error industry:** Pharmaceutical Retailers (0.00426)
- **Lowest median error industry:** Healthcare Plans (-0.00224)
- **Optimistic share ($`Est > Actual`$):** 40.6% (6089/15003), binomial test vs 50%: **p = 0.0000**
- **Consensus path:** Revision columns (`est_90d`, `est_60d`, `est_30d`, `est_7d`) were not found in the input CSV; consensus path plot skipped.
- Outputs: `figures/q7_error_boxplot_by_industry.png`, `data/q7_industry_summary.csv`, `data/q7_errors_calculated.csv`.

## 6. Comparison with Prior Research
- Under Easterwood & Nutt (1999), a share of positive errors above 50% indicates optimism (analysts overestimate earnings).

## 7. Sensitivity & Limitations
- **Raw `e_price_scaled`:** mean = -0.13080, median = -0.00077
- **1%-trimmed `e_price_scaled`:** mean = -0.00089, median = -0.00077
- **Raw `e_abs_actual`:** mean = -0.46212, median = -0.04110
- **1%-trimmed `e_abs_actual`:** mean = -0.18361, median = -0.04104
- Alpha Vantage free tier (25 requests/day) was expanded to the full Health Care common stock universe (yfinance earnings-dates coverage and missing-price exclusions still apply).
