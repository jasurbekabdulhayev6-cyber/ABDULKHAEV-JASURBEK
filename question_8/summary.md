# Question 8 (Financial 4) — 7-Step Analysis: Debt Ratio and Volatility

## 1. Question
Were sectors/industries with higher debt ratios more volatile? How does this relationship differ between sharp market-drop periods and ordinary periods?

## 2. Prior Research
- **Carr, P., & Wu, L. (2017).** *Leverage effect, volatility feedback, and self-exciting market disruptions.* Journal of Financial and Quantitative Analysis, 52(5), 2119–2156.
- Higher financial leverage mechanically raises equity volatility, especially for firms with relatively fixed debt. Here we test the leverage–volatility mechanism empirically rather than their full option model.

## 3. Definitions, Calculation Method & Formulas
- **Debt ratio (leverage):**
  $$DR_i = \frac{\text{TotalLiabilities}_i}{\text{Equity}_i}$$
- **Annualized return volatility:**
  $$\sigma_i = \text{sd}(r_{i,t}) \sqrt{252}$$
- **Negative equity exclusion:** Firms with non-positive equity ($`Equity \le 0`$) or negative debt ratio are excluded and reported.

## 4. Data & Cleaning
- Source file: `question_8\data\debt_vol.csv`
- Valid firms retained (excluding `Unknown` industry and negative/missing DR): **752**
- Excluded negative-equity / negative-DR entries: **121**
- Overall median annualized volatility (baseline): **0.8998**

## 5. Results
- **Highest median DR industry:** Medical Distribution (DR=1.947, Vol=1.278)
- **Pearson correlation (DR vs. Vol):** r = -0.0052 (p = 0.8865)
- **Spearman rank correlation (DR vs. Vol):** rho = -0.0703 (p = 0.0539)
- Outputs: `figures/q8_volatility_by_debt_third.png`, `figures/q8_industry_debt_vs_vol_scatter.png`, `data/q8_industry_summary.csv`, `data/q8_dr_thirds_summary.csv`.

## 6. Comparison with Prior Research
- Under Carr & Wu (2017), a positive relationship between leverage (`DR`) and equity volatility (`sigma`) is expected.
- Observed cross-sectional rank correlation (Spearman) is **rho = -0.0703** (p = 0.0539).

## 7. Sensitivity & Limitations
- Both **Pearson** and **Spearman** correlations are reported above to check robustness against extreme leverage outliers.
- If sharp-drop period volatility columns (`vol_drop`) are not present in the source CSV, panel decomposition requires pulling daily `^IXIC` peak-to-trough >=10% drawdown dates.