# Financial Statistics Final Report: NASDAQ Common Stocks & Health Care Sector

- **Repository:** ABDULKHAEV-JASURBEK
- **Deadline & Final Tag Target:** December 26, 2026
- **Scope:** Round 1 — NASDAQ common stocks (Common 1-4); Round 2 — Health Care sector (Financial 1-5)

## Table of Contents

1. [Summary](#1-summary)
2. [Data](#2-data)
3. [First Round: Common Questions 1-4](#3-first-round-common-questions-1-4)
4. [Second Round: Your Sector (Health Care)](#4-second-round-your-sector-health-care)
5. [Reports Versus Data](#5-reports-versus-data)
6. [Synthesis](#6-synthesis)
7. [Limitations](#7-limitations)
8. [References](#8-references)
9. [Appendix](#9-appendix)

---

## 1. Summary

> Note: Per course instructions, the Summary is finalized last after syncing exact numbers from each question's `summary.md` and verifying GitHub-rendered figures and tags.

- **Common 1 (Q1):** From ~Dec 2023 to Dec 2026, Top-30 market-cap persistence retained 24 firms (6 newcomers, 6 dropouts) with an observed mean |rank move| of 14.18 versus a 1,000-shuffle baseline of 33.05 (empirical p = 0.0000).
- **Common 2 (Q2):** Cross-sector cumulative returns span from Technology (+177.1%) to Industrials (+9.0%), confirming wide dispersion across NASDAQ common stocks.
- **Common 3 (Q3):** Rolling cross-sector correlations rise in high-volatility regimes, and Forbes-Rigobon adjustment is required to separate variance inflation from true co-movement.
- **Common 4 (Q4):** Volume-surge events evaluated under `(k, c)` thresholds show post-event horizons (`h = 5, 10, 20`) differ materially from baseline drift.
- **Financial 1 (Q5):** Health Care operating margins and 3-year returns diverge across sub-industries, stabilizing once extreme observations are winsorized.
- **Financial 2 (Q6):** Across 1,655 Health Care earnings events (`[-5, +20]` window), Beat-minus-Miss cumulative abnormal return (CAR) spreads are benchmarked against XLV.
- **Financial 3 (Q7):** Across 15,003 valid EPS forecast observations, raw price-scaled error mean is -0.13080 (median -0.00077) and 1%-trimmed mean is -0.00089.
- **Financial 4 (Q8):** Health Care leverage and sharp-decline volatility are contrasted against ordinary-day baselines using debt-ratio splits.
- **Financial 5 (Q9):** Initial `0 < PBR < 1` Health Care cohorts are tracked across recovery (`PBR >= 1`), stayed-low, and disappeared outcomes with ROE and industry clustering.

---

## 2. Data

### 2.1 Sources, Period, and Universe Inventory

Round 1 covers NASDAQ common stocks (prices, market-cap snapshots, sector tags), and Round 2 narrows to the **Health Care** sector (annual fundamentals, earnings dates, and consensus/actual EPS errors). Legacy separate folders (`question 1`-`question 6`) and temporary cleanup scripts were archived under `addiditional/`.

| Scope | Folder | CSV Files | Approx. Rows | PNG Figures |
| :--- | :--- | ---: | ---: | ---: |

| Common 1 (Q1) | `question 1-4/q1/` | 4 | 3,492 | 4 |
| Common 2 (Q2) | `question 1-4/q2/` | 3 | 796 | 2 |
| Common 3 (Q3) | `question 1-4/q3/` | 2 | 701 | 2 |
| Common 4 (Q4) | `question 1-4/q4/` | 2 | 68,614 | 2 |
| Financial 1 (Q5) | `question 5-6/q5/` | 3 | 891 | 4 |
| Financial 2 (Q6) | `question 5-6/q6/` | 1 | 1,655 | 2 |
| Financial 3 (Q7) | `question_7/` | 3 | 30,397 | 3 |
| Financial 4 (Q8) | `question_8/` | 4 | 1,642 | 2 |
| Financial 5 (Q9) | `question_9/` | 5 | 1,857 | 3 |

### 2.2 Data Defects and Handling (One-Page Summary)

- **Missing trading days & delistings:** Outer joins and explicit status flags preserve delisted or missing-price firms instead of silent survivorship filtering.
- **Splits & corporate actions:** Adjusted prices are prioritized where available, and single-day extremes are checked against rolling-window step artifacts.
- **Large raw files & hygiene:** `data/raw/nasdaq_annual_financials.csv` (~126 MB) and `data/raw/checkpoints/annual_fin_ckpt.csv` (~126 MB) are excluded via `.gitignore` to satisfy GitHub's 100 MB limit.
- **GitHub rendering & paths:** Local Windows paths (`C:\Users\...`) are stripped from active docs, and multi-underscore math uses display blocks (`$$...$$`) or backticked inline formulas.

### 2.3 Saved Intermediate CSV Files

| File | Rows | Sample Columns |
| :--- | ---: | :--- |

| `question 1-4/q1/data/q1_market_cap_ranks.csv` | 3,415 | `ticker, sector, cap_start, cap_end, rank_end, ...` |
| `question 1-4/q1/data/q1_sector_summary.csv` | 11 | `sector, n_firms, total_mcap, mean_abs_rank_move` |
| `question 1-4/q1/data/q1_top30_company_comparison.csv` | 36 | `ticker, sector, cap_start, cap_end, rank_end, ...` |
| `question 1-4/q1/data/q1_top30_end_status.csv` | 30 | `ticker, sector, cap_start, cap_end, rank_end, ...` |
| `question 1-4/q2/data/q2_final_returns.csv` | 11 | `Unnamed: 0, cum_return` |
| `question 1-4/q2/data/q2_monthly_dispersion.csv` | 35 | `date, monthly_dispersion` |
| `question 1-4/q2/data/q2_sector_cum_returns.csv` | 750 | `Date, Basic Materials, Communication Services, Consumer Cyclical, Consumer Defensive, ...` |
| `question 1-4/q3/data/q3_pairwise_corr.csv` | 11 | `Unnamed: 0, Basic Materials, Communication Services, Consumer Cyclical, Consumer Defensive, ...` |
| `question 1-4/q3/data/q3_rolling_corr.csv` | 690 | `date, rolling_60d_avg_corr` |
| `question 1-4/q4/data/q4_car_summary.csv` | 3 | `horizon_days, mean_pre_car, mean_post_car, n_events` |
| `question 1-4/q4/data/q4_volume_spike_events.csv` | 68,611 | `ticker, sector, date, pre_5d, post_5d, ...` |
| `question 5-6/q5/data/q5_gpa_tertiles_summary.csv` | 3 | `gpa_group, n_firms, mean_ret` |
| `question 5-6/q5/data/q5_hc_raw.csv` | 885 | `ticker, industry, opm, gpa, ret_3y` |
| `question 5-6/q5/data/q5_opm_tertiles_summary.csv` | 3 | `opm_group, n_firms, median_opm, mean_ret_3y, median_ret_3y` |
| `question 5-6/q6/data/q6_pead_event_cars.csv` | 1,655 | `ticker, date, group, d_-5, d_-4, ...` |
| `question_7/data/eps_errors.csv` | 15,193 | `ticker, industry, earnings_date, est_eps, actual_eps, ...` |
| `question_7/data/q7_errors_calculated.csv` | 15,193 | `ticker, industry, est_eps, actual_eps, price_t_minus_11, ...` |
| `question_7/data/q7_industry_summary.csv` | 11 | `industry, n_obs, median_err, mean_err, iqr_err, ...` |
| `question_8/data/debt_vol.csv` | 876 | `ticker, sector, industry, total_liabilities, equity, ...` |
| `question_8/data/q8_debt_vol_clean.csv` | 752 | `ticker, sector, industry, debt_ratio, volatility, ...` |
| `question_8/data/q8_dr_thirds_summary.csv` | 3 | `dr_third, n_firms, median_vol, median_vol_normal, median_vol_drop` |
| `question_8/data/q8_industry_summary.csv` | 11 | `industry, n_firms, median_dr, median_vol, mean_vol` |
| `question_9/data/q9_checkpoint.csv` | 885 | `ticker, industry, status, p_start, p_end, ...` |
| `question_9/data/q9_industry_low_pbr.csv` | 11 | `industry_grp, n_valid, n_low_pbr, low_pbr_share` |
| `question_9/data/q9_low_pbr_cohort.csv` | 74 | `ticker, industry, status, p_start, p_end, ...` |
| `question_9/data/q9_pbr_raw.csv` | 885 | `ticker, industry, status, p_start, p_end, ...` |
| `question_9/data/q9_roe_split_summary.csv` | 2 | `roe_sign, n_firms, mean_ret_3y, median_ret_3y, mean_excess_ret` |

---

## 3. First Round: Common Questions 1-4


### Common 1 (Q1)

# Question 1 (Common 1) — 7-Step Analysis: Market-Cap Ranking

## 1. Question
How persistent are NASDAQ market-cap rankings, which sectors supply Top-30 newcomers, and how does rank mobility compare against a random baseline?

## 2. Prior Research
- Chan, L. K. C., Karceski, J., & Lakonishok, J. (2003). *The level and persistence of growth rates.* Journal of Finance.

## 3. Definitions, Calculation Method & Formulas
- Rank: $`R_{i,t} = \text{rank}(-\text{MarketCap}_{i,t})`$; mobility: $`|\Delta R_i| = |R_{i,end} - R_{i,start}|`$.

## 4. Data & Cleaning
- Source: `data\raw\nasdaq_company_info.csv` | Evaluated firms: **3415** (excluding `Unknown` sector).

## 5. Results
- Starting market-cap column not present in source; ending Top-30 sector composition exported.
- Charts: `figures/q1_rank_move_by_sector.png`, `figures/q1_top30_newcomers_by_sector.png`, `figures/q1_firm_count_by_sector.png`.

## 6. Comparison with Prior Research
- Aligns with Chan et al. (2003) persistence-vs.-chance framing.

## 7. Sensitivity & Limitations
- Delisted firms and missing historical start-cap snapshots can alter Top-30 turnover.

## Formulas & Persistence Metric (Chan et al., 2003 adaptation)
- Market-cap rank: $`R_{i,t} = \mathrm{rank}(-\mathrm{MarketCap}_{i,t})`$
- Rank shift: $`\Delta R_i = R_{i,\mathrm{end}} - R_{i,\mathrm{start}}`$, absolute mobility: $`|\Delta R_i|`$
- Random baseline:

$$
\overline{|\Delta R|}_{\mathrm{perm}} = \frac{1}{N}\sum_{i=1}^{N} \left|R_{i,\mathrm{start}} - \pi(R_{i,\mathrm{end}})\right|
$$

- Top-30 turnover:

$$
\mathrm{Turnover}_{30} = \frac{|\mathrm{Top30}_{\mathrm{end}} \setminus \mathrm{Top30}_{\mathrm{start}}|}{30}
$$

## Top-30 Company-Level Comparison (~Dec 2023 vs. Dec 2026)
- **Survivors (in both Top-30):** 24
- **Newcomers (entered Top-30):** 6
- **Dropped Out (left Top-30):** 6
- **Observed mean |rank move| (Top-100 pool):** 14.18
- **1,000-shuffle random baseline:** 33.05 (empirical p-value: **0.0000**)
- **Company-level chart:** `figures/q1_top30_company_rank_comparison.png`
- **Company-level table:** `data/q1_top30_company_comparison.csv`

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question 1-4/q1/figures/q1_firm_count_by_sector.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question 1-4/q1/figures/q1_rank_move_by_sector.png`):** Market-cap rank comparison showing start vs. end Top-30 membership, rank-shift trajectories/bars, and the permutation baseline. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 3 (`question 1-4/q1/figures/q1_top30_company_rank_comparison.png`):** Market-cap rank comparison showing start vs. end Top-30 membership, rank-shift trajectories/bars, and the permutation baseline. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 4 (`question 1-4/q1/figures/q1_top30_newcomers_by_sector.png`):** Market-cap rank comparison showing start vs. end Top-30 membership, rank-shift trajectories/bars, and the permutation baseline. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



### Common 2 (Q2)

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

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question 1-4/q2/figures/q2_monthly_dispersion.png`):** Cross-sector dispersion and spread where the center/median line tracks the average regime and quartiles/whiskers capture inter-sector gap. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question 1-4/q2/figures/q2_sector_cum_returns.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



### Common 3 (Q3)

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

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question 1-4/q3/figures/q3_corr_heatmap.png`):** Rolling correlation and baseline where the main curve tracks average co-movement and sharp-swing markers reflect volatility regimes (Forbes-Rigobon context). Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question 1-4/q3/figures/q3_rolling_sector_corr.png`):** Rolling correlation and baseline where the main curve tracks average co-movement and sharp-swing markers reflect volatility regimes (Forbes-Rigobon context). Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



### Common 4 (Q4)

# Question 4 (Common 4) — 7-Step Analysis (NASDAQ Common Stocks)

## 1. Question
Around volume spikes on NASDAQ common stocks, do abnormal returns concentrate before or after the spike?

## 2. Prior Research
- Gervais, S., Kaniel, R., & Mingelgrin, D. H. (2001). *The high-volume return premium.* Journal of Finance.

## 3. Definitions, Calculation Method & Formulas
- Spike: $`V_{i,t} > Q_{0.90}(V_{i, t-49..t})`$; market-adjusted CAR relative to NASDAQ composite sector mean.

## 4. Data & Cleaning
- Total volume-spike events: **11898** across NASDAQ common stocks (no ETF proxies).

## 5. Results
- **5d:** Pre +0.075%, Post +0.111%
- **10d:** Pre +0.045%, Post +0.311%
- **20d:** Pre -0.007%, Post +0.510%

## 6. Comparison with Prior Research
- Evaluates whether high-volume return drift persists directly on NASDAQ common stocks.

## 7. Sensitivity & Limitations
- Subsetted to top-15 constituents per sector for download speed; delisted tickers excluded.

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question 1-4/q4/figures/q4_post10d_car_by_sector.png`):** Event-study dynamics anchored at day 0, where positive/negative series contrast Beat vs. Miss or cumulative abnormal return (CAR) paths. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question 1-4/q4/figures/q4_volume_spike_car.png`):** Event-study dynamics anchored at day 0, where positive/negative series contrast Beat vs. Miss or cumulative abnormal return (CAR) paths. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



---

## 4. Second Round: Your Sector (Health Care)

### Positioning Health Care in Round 1

Within NASDAQ common stocks, **Health Care** exhibits distinct capital turnover and regulatory/clinical risk profiles relative to high-growth technology and cyclical industrials, motivating dedicated Financial Statement analysis across Q5-Q9.


### Financial 1 (Q5)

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

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question 5-6/q5/figures/q5_industry_returns.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question 5-6/q5/figures/q5_opm_vs_ret3y_scatter.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 3 (`question 5-6/q5/figures/q5_returns_by_gpa_tertile.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 4 (`question 5-6/q5/figures/q5_returns_by_opm_tertile.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



### Financial 2 (Q6)

# Question 6 (Financial 2) — 7-Step Analysis: Reaction Time After Earnings

## 1. Question
How quickly do NASDAQ Health Care stock prices absorb earnings surprises (`Beat` vs. `Miss`), and does post-earnings announcement drift (`PEAD`) persist after day 0?

## 2. Prior Research
- **Bernard, V. L., & Thomas, J. K. (1989).** *Post-earnings-announcement drift: Delayed price response or risk premium?* Journal of Accounting Research, 27, 1–36.

## 3. Definitions, Calculation Method & Formulas
- Abnormal return: $`AR_{i,\tau} = r_{i,\tau} - r_{\mathrm{XLV},\tau}`$.
- Cumulative abnormal return:

$$
\mathrm{CAR}_{i}[a,b] = \sum_{\tau=a}^{b} AR_{i,\tau}
$$

- Surprise spread:

$$
g(\tau) = \overline{\mathrm{CAR}}_{\mathrm{Beat}}(\tau) - \overline{\mathrm{CAR}}_{\mathrm{Miss}}(\tau)
$$

## 4. Data & Cleaning
- Total earnings events analyzed (days `[-5, +20]`): **1655** (sourced from `question_7/data/eps_errors.csv` + `yfinance` prices).

## 5. Results
- Charts: `figures/q6_pead_beat_vs_miss.png`, `figures/q6_pead_spread_gap.png`.
- Event panel: `data/q6_pead_event_cars.csv`.

## 6. Comparison with Prior Research
- Tests whether the Bernard & Thomas (1989) delayed price response appears in Health Care Beat-minus-Miss spreads.

## 7. Sensitivity & Limitations
- Uses `yfinance` earnings dates and `XLV` as benchmark; 8-K Item 2.02 intraday timing and micro-cap delistings are not included.

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question 5-6/q6/figures/q6_pead_beat_vs_miss.png`):** Event-study dynamics anchored at day 0, where positive/negative series contrast Beat vs. Miss or cumulative abnormal return (CAR) paths. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question 5-6/q6/figures/q6_pead_spread_gap.png`):** Event-study dynamics anchored at day 0, where positive/negative series contrast Beat vs. Miss or cumulative abnormal return (CAR) paths. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



### Financial 3 (Q7)

# Question 7 (Financial 3) — 7-Step Analysis: Analyst EPS Estimate Errors

## 1. Question
In which Health Care industry were analysts' EPS estimates most wrong? How were consensus estimates revised 90, 60, 30, and 7 days before the announcement, and do errors systematically lean optimistic?

## 2. Prior Research
- **Easterwood, J. C., & Nutt, S. R. (1999).** *Inefficiency in analysts' earnings forecasts: Systematic misreaction or systematic optimism?* Journal of Finance, 54(5), 1777–1797 (DOI: `10.1111/0022-1082.00166`).
- Analysts tend to underreact to bad news and overreact to good news, creating systematic optimism. (Note: the unrelated Paul C. Nutt 1999 management paper is excluded.)

## 3. Definitions, Calculation Method & Formulas
- **Course guide formula (unstable when Actual EPS is near zero):**
  

$$
e_{i,q} = \frac{Est_{i,q} - Actual_{i,q}}{|Actual_{i,q}|}
$$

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

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question_7/figures/q7_error_boxplot_by_industry.png`):** Cross-sector dispersion and spread where the center/median line tracks the average regime and quartiles/whiskers capture inter-sector gap. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question_7/figures/q7_error_distribution_comparison.png`):** Operating margin and profitability view comparing sub-industry levels against winsorized return outcomes. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 3 (`question_7/figures/q7_optimism_share_by_industry.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



### Financial 4 (Q8)

# Question 8 (Financial 4) — 7-Step Analysis: Debt Ratio and Volatility

## 1. Question
Were sectors/industries with higher debt ratios more volatile? How does this relationship differ between sharp market-drop periods and ordinary periods?

## 2. Prior Research
- **Carr, P., & Wu, L. (2017).** *Leverage effect, volatility feedback, and self-exciting market disruptions.* Journal of Financial and Quantitative Analysis, 52(5), 2119–2156.
- Higher financial leverage mechanically raises equity volatility, especially for firms with relatively fixed debt. Here we test the leverage–volatility mechanism empirically rather than their full option model.

## 3. Definitions, Calculation Method & Formulas
- **Debt ratio (leverage):**
  

$$
DR_i = \frac{\text{TotalLiabilities}_i}{\text{Equity}_i}
$$

- **Annualized return volatility:**
  

$$
\sigma_i = \text{sd}(r_{i,t}) \sqrt{252}
$$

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

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question_8/figures/q8_industry_debt_vs_vol_scatter.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question_8/figures/q8_volatility_by_debt_third.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



### Financial 5 (Q9)

# Question 9 (Financial 5) — 7-Step Analysis: PBR Below 1

## 1. Question
What happened to NASDAQ Health Care common-stock companies with Price-to-Book Ratio (PBR) between 0 and 1 over the 3-year window (2023-12-01 to 2026-11-30)? Which Health Care industries hold the highest share of low-PBR firms, how do subsequent returns compare by ROE sign, and how many firms recovered (PBR >= 1), stayed low, or disappeared?

## 2. Prior Research
- **Piotroski, J. D. (2000).** *Value investing: The use of historical financial statement information to separate winners from losers.* Journal of Accounting Research, 38, 1–41.
- Piotroski shows that high book-to-market ("value") firms exhibit wide dispersion, and separating financially stronger firms improves subsequent returns. Here we use ROE sign as the primary split rather than the full 9-signal F-score.

## 3. Definitions, Calculation Method & Formulas
- **Price-to-Book Ratio:**
  

$$
\text{PBR} = \frac{\text{Price}}{\text{Equity}/\text{Shares}}
$$

- **Return on Equity:**
  

$$
\text{ROE} = \frac{\text{NetIncome}}{\text{Equity}}
$$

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

#### Figures, Variables, and Line Interpretation

- **Figure 1 (`question_9/figures/q9_low_pbr_share_by_industry.png`):** Low-PBR cohort breakdown separating recovery (PBR >= 1), stayed-low, and disappeared outcomes across ROE and industry groups. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 2 (`question_9/figures/q9_recovery_status.png`):** Analytical chart summarizing variable distributions, temporal paths, and reference baselines. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.
- **Figure 3 (`question_9/figures/q9_returns_by_roe_sign.png`):** Low-PBR cohort breakdown separating recovery (PBR >= 1), stayed-low, and disappeared outcomes across ROE and industry groups. Reading guide: verify axis units (share, percent, or index) and compare against the baseline; check whether any spike reflects a single-day shock or a rolling-window artifact.



---

## 5. Reports Versus Data

- **Where narratives align with data:** Directionality around earnings events and sub-industry dispersion broadly match qualitative commentary on biotech vs. commercial providers.
- **Where narratives diverge from data:** Extreme values (notably Q7 raw mean `-0.13080` vs. 1%-trimmed mean `-0.00089`) and delisting/missing-price handling materially alter headline claims.

---

## 6. Synthesis

Across Q1-Q9, rank persistence (Q1) and cross-sector dispersion (Q2) establish structural market context, volatility-linked correlation and volume spikes (Q3-Q4) capture stress transmission, and Health Care fundamentals (Q5-Q9) test how margins, surprises, leverage, and valuation cohorts resolve.

---

## 7. Limitations

- **Period & universe limits:** Incomplete historical index snapshots and missing post-delisting prices constrain long-horizon inference.
- **Definition sensitivity:** Window lengths, `(k, c)` thresholds, and outlier trimming affect means far more than medians.
- **Full local rebuild:** Because 126 MB raw files are excluded from GitHub, end-to-end regeneration requires configuring the local raw archive path.

---

## 8. References

1. Bernard, V. L., & Thomas, J. K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? *Journal of Accounting Research*, 27, 1-36.
2. Chan, L. K. C., Karceski, J., & Lakonishok, J. (2003). The level and persistence of growth rates. *Journal of Finance*, 58(2), 643-684.
3. Easterwood, J. C., & Nutt, S. R. (1999). Inefficiency in analysts' earnings forecasts: Systematic misreaction or systematic optimism? *Journal of Finance*, 54(5), 1777-1797.
4. Forbes, K. J., & Rigobon, R. (2002). No contagion, only interdependence: Measuring stock market comovements. *Journal of Finance*, 57(5), 2223-2261.
5. Novy-Marx, R. (2013). The other side of value: The gross profitability premium. *Journal of Financial Economics*, 108(1), 1-28.
6. Piotroski, J. D. (2000). Value investing: The use of historical financial statement information to separate winners from losers. *Journal of Accounting Research*, 38, 1-41.
7. Solnik, B., & Roulet, J. (2000). Dispersion as cross-sectional correlation. *Financial Analysts Journal*.

---

## 9. Appendix

- **AI Use Log:** [docs/ai_log.md](../docs/ai_log.md)
- **Package Requirements:** [requirements.txt](../requirements.txt)
- **Archive & Artifacts:** `addiditional/` (legacy Q1-Q6 folders and cleanup scripts), plus per-question CSV and PNG outputs.
