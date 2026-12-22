# Common 2 — 7-Step Analysis: Return Gap Between Sectors

## 1. Question
Did the gap in returns between NASDAQ sectors widen or narrow over the analysis window? Which sectors earned the highest and lowest returns, and which sectors account for most of the final return gap?

## 2. Prior Research
- **Solnik, B., & Roulet, J. (2000).** *Dispersion as cross-sectional correlation.* Financial Analysts Journal, 56(1), 54–61.
- Solnik & Roulet (2000) measure the cross-sectional standard deviation of monthly returns across 15 national markets (1971–1998) and fit a time trend. Dispersion averaged about **4.5% per month** and declined slowly. Here, **NASDAQ sectors** replace countries.

## 3. Definitions, Calculation Method & Formulas
- **Cap-weighted sector return:**
  $$R_{s,t} = \sum_{i \in s} w_{i,t-1} r_{i,t}$$
  *Period proxy used from `common1_market_cap_panel.csv` (because full daily/monthly panel is not stored in this CSV):* $r_i = \frac{P_{i,\text{end}}}{P_{i,\text{start}}} - 1$ using 20-day averaged prices, weighted by start market cap $w_i = \text{cap}_{i,\text{start}}$.
- **Cross-sectional dispersion ($K = 11$ sectors):**
  $$D_m = \sqrt{\frac{1}{K} \sum_{s=1}^{K} \left(R_{s,m} - \bar{R}_m\right)^2}$$
- **Time trend (for full 36-month panel):**
  $$D_m = a + b m + \varepsilon_m$$
  (Evaluated with Newey–West HAC standard errors; note weak statistical power with 36 months.)
- **Sector share of final return gap:**
  $$c_s = \frac{\left(CR_s - \overline{CR}\right)^2}{\sum_{j=1}^{K} \left(CR_j - \overline{CR}\right)^2}$$

## 4. Data & Cleaning
- Input: `data/processed/common1_market_cap_panel.csv` (aggregated to `data/processed/common2_sector_summary.csv` and `reports/common2/data/common2_sector_summary.csv`).
- Excluded `Unknown` / missing sectors (**11 sectors retained**).
- Filtered out `NaN`, non-finite, and non-positive start market-cap rows before computing weighted averages.

## 5. Results
- Cross-sector dispersion (period proxy, 11 sectors): **D = 0.5456** (54.56%).
- Outputs saved in `reports/common2/`:
  - `common2_cumulative_returns.png`
  - `common2_dispersion_trend.png`
  - `data/common2_sector_summary.csv` (`n_stocks`, `cap_weighted_ret`, `equal_weighted_ret`, `gap_share`)

## 6. Comparison with Prior Research
- Solnik & Roulet (2000) report an average **monthly** dispersion of **~4.5%** across 15 national markets.
- Our **D = 0.5456 (54.56%)** measures **full-period cumulative** dispersion across 11 NASDAQ sectors rather than single-month dispersion, so it is not directly comparable in magnitude to 4.5%/month, though it shows substantial divergence between sectors over the full window.
- Because `common1_market_cap_panel.csv` contains start/end 20-day snapshots rather than 36 monthly observations, the trend regression $D_m = a + bm + \varepsilon_m$ is descriptive only.

## 7. Sensitivity & Limitations
- Both `cap_weighted_ret` and `equal_weighted_ret` are computed and saved in `data/common2_sector_summary.csv`.
- Full blueprint sensitivity checks (dropping each sector's largest stock, interquartile range, and 1,000-iteration label-permutation 95% band) and formal Newey–West $t$-statistics require the full 36-month daily/monthly price series.
- Current sector labels are applied retroactively and survivorship bias applies (delisted firms omitted).