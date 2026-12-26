# Question 9 (Financial 5) — 7-Step Analysis: PBR Below 1

## 1. Question
What happened to NASDAQ Health Care common-stock companies with Price-to-Book Ratio (PBR) between 0 and 1 over the 3-year window (2023-12-01 to 2026-11-30)? Which Health Care industries hold the highest share of low-PBR firms, how do subsequent returns compare by ROE sign, and how many firms recovered (PBR >= 1), stayed low, or disappeared?

## 2. Prior Research
- **Piotroski, J. D. (2000).** *Value investing: The use of historical financial statement information to separate winners from losers.* Journal of Accounting Research, 38, 1–41.
- Piotroski shows that high book-to-market ("value") firms exhibit wide dispersion, and separating financially stronger firms improves subsequent returns. Here we use ROE sign as the primary split rather than the full 9-signal F-score.

## 3. Definitions, Calculation Method & Formulas
- **Price-to-Book Ratio:**
  $$\text{PBR} = \frac{\text{Price}}{\text{Equity}/\text{Shares}}$$
- **Return on Equity:**
  $$\text{ROE} = \frac{\text{NetIncome}}{\text{Equity}}$$
- **Cohort & recovery rule:** Initial cohort satisfies $`0 < \mathrm{PBR}_{\mathrm{start}} < 1`$; *recovered* means ending $`\mathrm{PBR}_{\mathrm{end}} \ge 1`$, *stayed low* means ending $`\mathrm{PBR}_{\mathrm{end}} < 1`$, and *disappeared* covers delisted or missing ending prices.

## 4. Data & Cleaning
- Universe: NASDAQ Health Care common stocks (excluding `Unknown` industry; industries with fewer than 5 firms merged into `Other Health Care`).
- Sources: Nasdaq screener/company info, common-ticker filter, annual financials, and `yfinance` prices/fundamentals.

## 5. Results
- **Industry clustering:** See `figures/q9_low_pbr_share_by_industry.png` and `data/q9_industry_low_pbr.csv`.
- **ROE split:** See `figures/q9_returns_by_roe_sign.png` and `data/q9_roe_split_summary.csv`.
- **Outcomes:** See `figures/q9_recovery_status.png` and `data/q9_low_pbr_cohort.csv`.

## 6. Comparison with Prior Research
- Consistent with Piotroski (2000), low-PBR Health Care firms are not a uniform bargain bucket; profitability (ROE sign) and survival outcomes separate recoveries from value traps.

## 7. Sensitivity & Limitations
- **Sensitivity checks:** Top book-to-market quintile (top 20%) instead of `PBR < 1`, and ROE-based fundamentals versus full F-score signals.
- **Limitations:** Current `yfinance` snapshots vs. point-in-time historical equity, missing filings, and survivorship/delisting bias.