# Question 7 (Financial 3) — 7-Step Analysis: Analyst EPS Estimate Errors

## 1. Question
In which Health Care industry were analysts' EPS estimates most wrong? How were consensus estimates revised 90, 60, 30, and 7 days before the announcement, and do errors systematically lean optimistic?

## 2. Prior Research
- **Easterwood, J. C., & Nutt, S. R. (1999).** *Inefficiency in analysts' earnings forecasts: Systematic misreaction or systematic optimism?* Journal of Finance, 54(5), 1777–1797 (DOI: `10.1111/0022-1082.00166`).
- Analysts tend to underreact to bad news and overreact to good news, creating systematic optimism. (Note: the unrelated Paul C. Nutt 1999 management paper is excluded.)

## 3. Definitions, Calculation Method & Formulas
- **Course guide formula (unstable when Actual EPS is near zero):**
  $$e_{i,q} = \frac{Est_{i,q} - Actual_{i,q}}{|Actual_{i,q}|}$$
- **Main price-scaled formula:**
  $$e^{P}_{i,q} = \frac{Est_{i,q} - Actual_{i,q}}{P_{i,t^*-11}}$$
- **Optimism / Lean test:** Share of positive errors ($Est > Actual$) tested against 50% using a two-sided binomial test.

## 4. Data & Cleaning
- Source file: `question_7\data\eps_errors.csv`
- Valid observations (excluding `Unknown` industry): **2197**
- Main metric used: `e_price_scaled`

## 5. Results
- **Highest median error industry:** Medical Care Facilities (-0.00020)
- **Lowest median error industry:** Drug Manufacturers - Specialty & Generic (-0.00188)
- **Optimistic share ($Est > Actual$):** 34.6% (761/2197), binomial test vs 50%: **p = 0.0000**
- **Consensus path:** Revision columns (`est_90d`, `est_60d`, `est_30d`, `est_7d`) were not found in the input CSV; consensus path plot skipped.
- Outputs: `figures/q7_error_boxplot_by_industry.png`, `data/q7_industry_summary.csv`, `data/q7_errors_calculated.csv`.

## 6. Comparison with Prior Research
- Under Easterwood & Nutt (1999), a share of positive errors above 50% indicates optimism (analysts overestimate earnings).

## 7. Sensitivity & Limitations
- **Raw `e_price_scaled`:** mean = 0.00187, median = -0.00055
- **1%-trimmed `e_price_scaled`:** mean = -0.00070, median = -0.00055
- **Raw `e_abs_actual`:** mean = -0.19093, median = -0.05405
- **1%-trimmed `e_abs_actual`:** mean = -0.09377, median = -0.05405
- Alpha Vantage free tier (25 requests/day) limits revision histories to the largest 100 Health Care firms (large-firm bias).