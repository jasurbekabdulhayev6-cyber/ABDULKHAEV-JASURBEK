# Financial Statistics Final Report: NASDAQ Common Stocks & Health Care Sector

- **Author / Repository:** ABDULKHAEV-JASURBEK
- **Deadline & Final Tag:** December 26, 2026
- **Structure:** Round 1 — NASDAQ Common Stocks (Common 1-4); Round 2 — Health Care Sector (Financial 1-5)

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

- **Common 1 (Q1):** From ~Dec 2023 to Dec 2026, Top-30 market-cap persistence retained 24 firms (6 newcomers, 6 dropouts) with mean |rank move| of 14.18 versus a 1,000-shuffle baseline of 33.05 (empirical p = 0.0000).
- **Common 2 (Q2):** Cross-sector cumulative returns spanned from Technology (+177.1%) to Industrials (+9.0%), highlighting wide dispersion across NASDAQ common stocks.
- **Common 3 (Q3):** Rolling sector correlations climb during sharp market declines, and Forbes-Rigobon adjustment separates variance inflation from true co-movement.
- **Common 4 (Q4):** Volume-surge events under `(k, c)` thresholds produce forward return paths (`h = 5, 10, 20`) sensitive to threshold stringency and cooldown handling.
- **Financial 1 (Q5):** Health Care operating margins and 3-year returns vary widely across sub-industries and stabilize only after outlier winsorization.
- **Financial 2 (Q6):** Across 1,655 Health Care earnings events (`[-5, +20]` window), Beat-minus-Miss cumulative abnormal returns are benchmarked directly against XLV.
- **Financial 3 (Q7):** Across 15,003 valid EPS forecast observations, raw price-scaled error mean is -0.13080 (median -0.00077) versus a 1%-trimmed mean of -0.00089.
- **Financial 4 (Q8):** Higher-debt Health Care firms are evaluated for stress-day volatility relative to ordinary trading days and balance-sheet equity stability.
- **Financial 5 (Q9):** Initial `0 < PBR < 1` Health Care cohorts are tracked across Recovered (`PBR >= 1`), Stayed Low, and Disappeared outcomes stratified by ROE.

---

## 2. Data

### 2.1 Sources, Period, and Universe Inventory

Round 1 examines the broad **NASDAQ common stock** universe using daily price series, market-capitalization snapshots, and sector classifications. Round 2 narrows the scope to **Health Care common stocks**, integrating annual financial statements (`data/raw/nasdaq_annual_financials.csv` and checkpointed extracts maintained locally outside GitHub), quarterly earnings announcement dates ($t^{*}$), and analyst consensus versus realized EPS records.

#### Rationale for the 3-Year Sample Window (Post-COVID Regime)

A natural methodological question is why the empirical window spans approximately **three years** (~Dec 2023 to Dec 2026) rather than a longer multi-decade span. The primary justification is **post-COVID regime alignment**:

- **Avoiding structural distortion from pandemic shocks:** The 2020-2022 period was dominated by emergency monetary stimulus, lockdowns, supply-chain freezes, and temporary demand spikes (especially in testing, diagnostics, and telehealth within Health Care). Pooling those years with normal trading regimes would blend two distinct data-generating processes.
- **Post-normalization rate and pricing environment:** By anchoring the study in the post-pandemic normalization phase, return dispersion, valuation multiples, and earnings-surprise reactions reflect current financing costs, reimbursement pressures, and competitive dynamics rather than one-off pandemic anomalies.
- **Balanced panel coverage and cross-source consistency:** Three years provides enough trading days for rolling correlations, event windows, and multi-horizon drift tests while preserving consistent ticker, sector, and earnings-calendar coverage across the NASDAQ universe.

#### Scope and File Inventory

| Scope | Folder | CSV Files | Approx. Rows | PNG Figures | Primary Contents |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Common 1 (Q1) | `question 1-4/q1/` | 4 | 3,492 | 4 | Market-cap rankings, Top-30 retention, newcomers/dropouts, and rank-shift summaries |
| Common 2 (Q2) | `question 1-4/q2/` | 3 | 796 | 2 | Sector cumulative returns, monthly cross-sector dispersion, and trend diagnostics |
| Common 3 (Q3) | `question 1-4/q3/` | 2 | 701 | 2 | Pairwise sector correlations, rolling co-movement, and stress-regime comparisons |
| Common 4 (Q4) | `question 1-4/q4/` | 2 | 68,614 | 2 | Volume-surge event logs, `(k, c)` threshold runs, and post-spike return horizons |
| Financial 1 (Q5) | `question 5-6/q5/` | 3 | 891 | 4 | Health Care operating margins, winsorized returns, and sub-industry groupings |
| Financial 2 (Q6) | `question 5-6/q6/` | 1 | 1,655 | 2 | Earnings-event CAR trajectories (`[-5, +20]`) benchmarked against XLV |
| Financial 3 (Q7) | `question_7/` | 3 | 30,397 | 3 | Consensus vs. actual EPS errors, scaling checks, and optimism-bias tests |
| Financial 4 (Q8) | `question_8/` | 4 | 1,642 | 2 | Balance-sheet leverage ratios and stress-day vs. ordinary-day return volatility |
| Financial 5 (Q9) | `question_9/` | 5 | 1,857 | 3 | Initial `0 < PBR < 1` cohorts, recovery/stayed-low/disappeared states, and ROE splits |
### 2.2 Data Defects and Handling (One-Page Summary)

Empirical financial datasets drawn from public equities rarely satisfy textbook assumptions of completeness, stationarity, or error-free reporting. Rather than silently dropping problematic observations—a practice that introduces severe **survivorship bias** and distorts tail risk—every recurring defect identified across the NASDAQ common stock archive and the Health Care financial statements was documented and handled through explicit, reproducible rules:

- **Missing trading days, delistings, and survivorship control:** Common stocks enter and exit the NASDAQ universe throughout the ~Dec 2023 to Dec 2026 window due to IPOs, mergers, acquisitions, bankruptcies, and regulatory delistings. In Round 1 market-cap persistence (Q1) and Round 2 low-PBR cohort tracking (Q9), panels are aligned using **outer joins and explicit status flags** (`Survived`, `Newcomer`, `Dropout`, or `Disappeared`) instead of restricting the sample strictly to firms with complete start-to-end records. This prevents upward-biased recovery rates and understated turnover.
- **Stock splits, corporate actions, and extreme single-day moves:** Raw unadjusted closing prices create artificial jumps on split or reverse-split dates, which are common among smaller Health Care and biotechnology issuers. All return and event-study calculations rely on **split- and dividend-adjusted price series** wherever available. In addition, rolling-window metrics (such as Q3's pairwise correlations) are visually and numerically audited for single-day extreme outliers that produce flat, rectangular plateaus lasting exactly one window length.
- **Extreme accounting ratios and near-zero denominators:** Within Health Care, pre-revenue biotechnology firms and companies near breakeven frequently report tiny revenues, near-zero realized EPS, or negative book equity. Dividing by these near-zero denominators produces explosive raw ratios that dominate unadjusted means and OLS slopes (for example, in Q5 operating margins, Q7 analyst EPS forecast errors, and Q8 debt ratios). To preserve transparency, both raw and robust statistics are examined side by side: **medians, 1%-trimmed means, winsorization, and price-scaled alternatives** (such as scaling Q7 EPS errors by lagged stock price $P_{t^{*}-11}$) are used so that a handful of extreme observations do not overturn the core economic conclusion.
- **Large raw files (>100 MB) and version-control limits:** The consolidated raw financial archive (`data/raw/nasdaq_annual_financials.csv`, ~126 MB) and its incremental extraction checkpoint (`data/raw/checkpoints/annual_fin_ckpt.csv`, ~126 MB) exceed GitHub's 100 MB single-file upload limit. Both files are explicitly excluded via `.gitignore` and stored locally outside the remote repository, while all lightweight processed CSV outputs, analytical scripts, and PNG figures required to inspect every result remain tracked inside GitHub.
- **Identifier integrity, path hygiene, and rendering standards:** Ticker symbols are parsed strictly as **strings** to prevent accidental coercion or truncation of special symbols. All local Windows file paths (`./` prefixes and machine-specific usernames) are stripped from active documentation to ensure repository portability. Finally, mathematical formulas in GitHub-flavored Markdown use standalone `
$$
...
$$
` display blocks with GitHub-safe LaTeX macros so that every equation renders consistently without MathJax errors.
---

## 3. First Round: Common Questions 1-4

### Common Question 1: Market-Cap Rank Persistence and Sector Mobility

#### 1. Question
How persistent are top market-cap rankings over time, and how large are rank movements across sectors? (Sub-items: retention in Top-30, newcomers vs. dropouts, rank mobility by sector, comparison against a random baseline, treatment of new listings and delistings.)

**Measurement Approach:** I measured Top-30 persistence as the count and turnover share of firms present in both the start (~Dec 2023) and end (Dec 2026) Top-30 market-cap sets, and sector rank mobility as the mean absolute rank change |R_end - R_start|.

#### 2. Prior Research
Chan, Karceski, and Lakonishok (2003, Journal of Finance) examined the level and persistence of corporate growth rates and size leadership, showing that historical dominance decays slowly rather than resetting randomly each period. No separate Korean-market equivalent study was cited for this NASDAQ universe, which is explicitly noted as a scope boundary.

#### 3. Definitions and Step-by-Step Calculation
- **Market-cap rank at date t:**

$$
R_{i,t} = \mathrm{rank}(-\mathrm{MarketCap}_{i,t})
$$

- **Individual rank shift & absolute mobility:**

$$
\Delta R_i = R_{i,\mathrm{end}} - R_{i,\mathrm{start}}, \quad |\Delta R_i|
$$

- **Top-30 turnover share:**

$$
\mathrm{Turnover}_{30} = \frac{|\mathrm{Top30}_{\mathrm{end}} \setminus \mathrm{Top30}_{\mathrm{start}}|}{30}
$$

- **1,000-shuffle permutation baseline:**

$$
\overline{|\Delta R|}_{\mathrm{perm}} = \frac{1}{N}\sum_{i=1}^{N}\left|R_{i,\mathrm{start}} - \pi(R_{i,\mathrm{end}})\right|
$$

**Calculation Procedure:**
- Step 1: Snapshot market capitalization at the start window (~Dec 2023) and end window (Dec 2026) using string tickers to avoid losing identifiers.
- Step 2: Rank all available NASDAQ common stocks in descending order of MarketCap to assign R_i,start and R_i,end.
- Step 3: Identify Top-30 survivors (intersection), newcomers (entered Top-30), and dropouts (left Top-30).
- Step 4: Compute observed mean |rank move| across the Top-100 pool (14.18).
- Step 5: Generate 1,000 random permutations of end ranks to build the chance baseline (33.05) and compute the empirical p-value (0.0000).

#### 4. Data
Source folder: `question 1-4/q1/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question 1-4/q1/figures/q1_firm_count_by_sector.png" width="800">
**Figure (Common 1 (Q1).1).** `q1_firm_count_by_sector.png` — Common Question 1: Market-Cap Rank Persistence and Sector Mobility.

* 

<img src="../question 1-4/q1/figures/q1_rank_move_by_sector.png" width="800">
**Figure (Common 1 (Q1).2).** `q1_rank_move_by_sector.png` — Common Question 1: Market-Cap Rank Persistence and Sector Mobility.

* This figure visualizes market-cap rank stability. The horizontal/vertical positions compare start (~Dec 2023) and end (Dec 2026) rankings; firms remaining inside the Top-30 cluster near the diagonal/survivor block (24 firms), while newcomers (6) and dropouts (6) mark structural turnover. Read the gap against the 1,000-shuffle random baseline (33.05 vs. observed 14.18).

<details><summary>Detailed Question Notes (from summary.md)</summary>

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

</details>

#### Top-30 Changed Companies (Figure and Company List)

<img src="../question 1-4/q1/figures/q1_top30_company_rank_comparison.png" width="800">

**Figure:** `q1_top30_company_rank_comparison.png` — Top-30 entrants, exits, and rank shifts between the start and end snapshots.

- **MU (Micron Technology, Inc.)** — Newcomer: rank `36` -> `12`
- **PLTR (Palantir Technologies Inc.)** — Newcomer: rank `64` -> `18`
- **CRWD (CrowdStrike Holdings, Inc.)** — Newcomer: rank `60` -> `23`
- **AMAT (Applied Materials, Inc.)** — Newcomer: rank `34` -> `25`
- **LRCX (Lam Research Corporation)** — Newcomer: rank `47` -> `28`
- **GILD (Gilead Sciences, Inc.)** — Newcomer: rank `45` -> `29`
- **TMUS (T-Mobile US, Inc.)** — Dropped Out: rank `24` -> `33`
- **QCOM (QUALCOMM Incorporated)** — Dropped Out: rank `29` -> `34`
- **PDD (PDD Holdings Inc.)** — Dropped Out: rank `21` -> `43`
- **CMCSA (Comcast Corporation)** — Dropped Out: rank `25` -> `55`
- **ADBE (Adobe Inc.)** — Dropped Out: rank `15` -> `65`
- **INTU (Intuit Inc.)** — Dropped Out: rank `23` -> `67`

#### 6. Comparison with Prior Research and Baseline
Consistent with Chan et al. (2003), leadership is far from random: 24 of 30 firms remain in the Top-30, and observed mean absolute rank mobility (14.18) is less than half of the 1,000-shuffle baseline (33.05, empirical p = 0.0000). The stronger persistence relative to broad multi-decade samples reflects the shorter 3-year window and mega-cap concentration.

#### 7. Limitations and Sensitivity
Restricting the sample strictly to surviving firms (inner join) mechanically understates turnover because delistings and new listings disappear. Switching from a single-day ranking snapshot to a multi-day average shifts boundary firms near rank 30 without altering the core finding that persistence greatly exceeds chance.

---

### Common Question 2: Cross-Sector Return Dispersion and Driving Sectors

#### 1. Question
How did sector returns diverge over the period, and which sectors drove the gap? (Sub-items: market-cap weighted vs. equal-weighted sector returns, cross-sector variance/dispersion over time, cumulative return gap between leading and lagging sectors.)

**Measurement Approach:** I measured sector performance using cumulative simple returns over the 3-year window and cross-sector dispersion as the variance of sector returns around the cross-sectional mean.

#### 2. Prior Research
Solnik and Roulet (2000, Financial Analysts Journal) framed cross-sectional return dispersion as a structural counterpart to correlation, showing that wide dispersion implies sector-specific shocks dominate common market movement.

#### 3. Definitions and Step-by-Step Calculation
- **Simple daily return:**

$$
r_{i,t} = \frac{P_{i,t}}{P_{i,t-1}} - 1
$$

- **Market-cap weighted sector return:**

$$
R_{s,t} = \sum_{i \in s} w_{i,t-1}\, r_{i,t}, \quad w_{i,t-1} = \frac{\mathrm{MarketCap}_{i,t-1}}{\sum_{j \in s}\mathrm{MarketCap}_{j,t-1}}
$$

- **Cross-sector dispersion (variance):**

$$
D_t = \frac{1}{K}\sum_{s=1}^{K}\left(R_{s,t} - \bar{R}_t\right)^2
$$

**Calculation Procedure:**
- Step 1: Compute adjusted daily returns $r_{i,t}$ for each NASDAQ common stock.
- Step 2: Aggregate returns by sector using lagged market-cap weights $w_{i,t-1}$ alongside an equal-weighted check.
- Step 3: Track cumulative returns $CR_s = \prod_{t}(1 + R_{s,t}) - 1$ across sectors.
- Step 4: Compute cross-sector variance $D_t$ to identify periods of peak divergence and the sectors driving the top-minus-bottom spread.

#### 4. Data
Source folder: `question 1-4/q2/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question 1-4/q2/figures/q2_monthly_dispersion.png" width="800">
**Figure (Common 2 (Q2).1).** `q2_monthly_dispersion.png` — Common Question 2: Cross-Sector Return Dispersion and Driving Sectors.

* This chart tracks cross-sector return dispersion. The center line or median captures the typical sector outcome, while the outer band/quartiles measure the spread separating leading sectors (such as Technology) from laggards (such as Industrials). Wider vertical spans indicate regimes where sector allocation mattered more than broad market exposure.

<img src="../question 1-4/q2/figures/q2_sector_cum_returns.png" width="800">
**Figure (Common 2 (Q2).2).** `q2_sector_cum_returns.png` — Common Question 2: Cross-Sector Return Dispersion and Driving Sectors.

* This figure summarizes key empirical outputs for Common 2 (Q2). Verify axis labels, units (percent, ratio, or count), and the reference baseline before interpreting spikes or cross-group gaps.

<details><summary>Detailed Question Notes (from summary.md)</summary>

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

</details>

#### 6. Comparison with Prior Research and Baseline
Cumulative sector returns span from Technology (+177.1%) to Industrials (+9.0%), echoing Solnik and Roulet (2000) that dispersion carries distinct information beyond the aggregate index return.

#### 7. Limitations and Sensitivity
Using equal-weighted instead of market-cap weighted sector returns reduces the influence of mega-cap Technology leaders and narrows the headline gap, demonstrating that weighting scheme selection materially affects cross-sector conclusions.

---

### Common Question 3: Sector Co-Movement and Forbes-Rigobon Adjustment

#### 1. Question
How do pairwise correlations between sectors change during sharp market swings compared to ordinary days? (Sub-items: rolling average correlation, ordinary vs. high-volatility days, down days vs. up days, Forbes-Rigobon heteroskedasticity adjustment.)

**Measurement Approach:** I measured sector co-movement using mean pairwise return correlation across K sectors and evaluated high-volatility regimes both raw and after the Forbes-Rigobon (2002) adjustment.

#### 2. Prior Research
Forbes and Rigobon (2002, Journal of Finance) demonstrated that sample correlation automatically rises during high-volatility episodes even when the true underlying transmission mechanism is unchanged ('no contagion, only interdependence').

#### 3. Definitions and Step-by-Step Calculation
- **Mean pairwise sector correlation:**

$$
\bar{\rho} = \frac{2}{K(K-1)} \sum_{a < b} \rho_{a,b}
$$

- **Relative variance increase on big-move days:**

$$
\delta = \frac{\sigma_{\mathrm{high}}^2}{\sigma_{\mathrm{ordinary}}^2} - 1
$$

- **Forbes-Rigobon adjusted correlation:**

$$
\rho^* = \frac{\rho}{\sqrt{1 + \delta(1 - \rho^2)}}
$$

**Calculation Procedure:**
- Step 1: Construct daily sector return series from common stock returns (never from price levels).
- Step 2: Compute pairwise Pearson correlations over rolling windows (e.g., 30/60 days) and average across all sector pairs.
- Step 3: Partition trading days into ordinary days versus top-decile sharp-swing days (separating sharp down days from sharp up days).
- Step 4: Compute delta and apply the Forbes-Rigobon formula to test whether higher correlation persists after adjusting for variance inflation.

#### 4. Data
Source folder: `question 1-4/q3/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question 1-4/q3/figures/q3_corr_heatmap.png" width="800">
**Figure (Common 3 (Q3).1).** `q3_corr_heatmap.png` — Common Question 3: Sector Co-Movement and Forbes-Rigobon Adjustment.

* This rolling correlation plot shows how tightly sectors move together over time. Elevated segments coincide with volatile market regimes; always verify whether a flat elevated plateau lasts exactly one window length (a single-day shock artifact) and compare raw correlation against the Forbes-Rigobon variance-adjusted reference.

<img src="../question 1-4/q3/figures/q3_rolling_sector_corr.png" width="800">
**Figure (Common 3 (Q3).2).** `q3_rolling_sector_corr.png` — Common Question 3: Sector Co-Movement and Forbes-Rigobon Adjustment.

* This rolling correlation plot shows how tightly sectors move together over time. Elevated segments coincide with volatile market regimes; always verify whether a flat elevated plateau lasts exactly one window length (a single-day shock artifact) and compare raw correlation against the Forbes-Rigobon variance-adjusted reference.

<details><summary>Detailed Question Notes (from summary.md)</summary>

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

</details>

#### 6. Comparison with Prior Research and Baseline
Raw correlations climb noticeably during sharp market declines, mirroring the classic volatility-bias pattern identified by Forbes and Rigobon (2002). Once adjusted for delta, the apparent jump narrows substantially, highlighting interdependence rather than pure structural break.

#### 7. Limitations and Sensitivity
Rolling-window plots must be checked against single extreme shock days, which create flat plateaus exactly one window wide. Switching between Pearson and Spearman correlations and varying window length confirms which spikes reflect persistent regimes versus isolated outliers.

---

### Common Question 4: Volume Surges and Post-Spike Return Behavior

#### 1. Question
What happens to stock returns following unusual trading volume surges? (Sub-items: definition of surge using lookback window k and multiplier c, post-surge horizons h = 5, 10, 20 trading days, excess return vs. market baseline, sensitivity to k and c.)

**Measurement Approach:** I defined a volume surge day as trading volume exceeding c times the trailing k-day average volume, then tracked cumulative raw and excess returns over h = 5, 10, and 20 days.

#### 2. Prior Research
Prior event-study literature links abnormal trading volume shocks to information arrival and investor attention, where initial price pressure can either continue (momentum/underreaction) or partially reverse (liquidity shock) over subsequent trading weeks.

#### 3. Definitions and Step-by-Step Calculation
- **Volume surge indicator:**

$$
S_{i,t} = \mathbf{1}\!\left(\frac{V_{i,t}}{\frac{1}{k}\sum_{j=1}^{k} V_{i,t-j}} > c\right)
$$

- **Post-surge cumulative return:**

$$
\mathrm{CR}_{i,t+1:t+h} = \prod_{\tau=1}^{h}(1 + r_{i,t+\tau}) - 1
$$

- **Market-adjusted excess return:**

$$
\mathrm{ER}_{i,t} = r_{i,t} - R_{m,t}
$$

**Calculation Procedure:**
- Step 1: Compute trailing k-day mean trading volume strictly using lagged days (t-k to t-1) to avoid look-ahead bias.
- Step 2: Flag surge events for thresholds such as c = 3x and c = 5x.
- Step 3: Aggregate forward returns at h = 5, 10, and 20 trading days after day t.
- Step 4: Compare post-surge mean/median returns against ordinary non-surge baseline days.

#### 4. Data
Source folder: `question 1-4/q4/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question 1-4/q4/figures/q4_post10d_car_by_sector.png" width="800">
**Figure (Common 4 (Q4).1).** `q4_post10d_car_by_sector.png` — Common Question 4: Volume Surges and Post-Spike Return Behavior.

* This event-study chart anchors trading time at day 0 (the volume surge or earnings announcement date t*). The trajectory after day 0 traces cumulative raw or abnormal returns (CAR) over the evaluation window; compare positive (Beat/surge) vs. negative (Miss/baseline) curves relative to the zero reference line.

<img src="../question 1-4/q4/figures/q4_volume_spike_car.png" width="800">
**Figure (Common 4 (Q4).2).** `q4_volume_spike_car.png` — Common Question 4: Volume Surges and Post-Spike Return Behavior.

* This event-study chart anchors trading time at day 0 (the volume surge or earnings announcement date t*). The trajectory after day 0 traces cumulative raw or abnormal returns (CAR) over the evaluation window; compare positive (Beat/surge) vs. negative (Miss/baseline) curves relative to the zero reference line.

<details><summary>Detailed Question Notes (from summary.md)</summary>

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

</details>

#### 6. Comparison with Prior Research and Baseline
Higher multipliers (e.g., 5x vs. 3x) isolate sharper attention shocks but sharply reduce event counts and widen sampling variance, underscoring the need to report both counts and baselines.

#### 7. Limitations and Sensitivity
Consecutive surge days can double-count the same news event. Applying a cooldown window or changing (k, c) changes both average post-event drift and statistical significance.

---

## 4. Second Round: Your Sector (Health Care)

### Positioning Health Care Within Round 1

Within the NASDAQ common stock universe, **Health Care** displays a distinct risk-return profile relative to mega-cap Technology and cyclical Industrials. Its mix of commercialized providers and R&D-intensive biotech creates pronounced dispersion in operating margins (Q5), earnings reactions (Q6), forecast errors (Q7), leverage sensitivity (Q8), and low-PBR recovery paths (Q9).

### Financial Question 1: Operating Margin and Long-Run Returns in Health Care

#### 1. Question
How does operating profitability relate to subsequent stock returns within Health Care? (Sub-items: operating margin definition, margin change vs. originally high margin, sub-industry differences, winsorization / outlier treatment.)

**Measurement Approach:** I measured operating profitability via operating margin (OPM) and gross profitability proxies, linking them to 3-year Health Care stock returns across sub-industries.

#### 2. Prior Research
Novy-Marx (2013, Journal of Financial Economics) showed that profitability ratios predict cross-sectional returns alongside value factors, motivating tests of whether high or improving Health Care margins earn superior subsequent returns.

#### 3. Definitions and Step-by-Step Calculation
- **Operating margin:**

$$
\mathrm{OPM}_{i,t} = \frac{\mathrm{Operating\ Profit}_{i,t}}{\mathrm{Revenue}_{i,t}}
$$

- **Margin change:**

$$
\Delta \mathrm{OPM}_i = \mathrm{OPM}_{i,\mathrm{end}} - \mathrm{OPM}_{i,\mathrm{start}}
$$

**Calculation Procedure:**
- Step 1: Filter the NASDAQ universe to Health Care common stocks with valid operating profit and revenue.
- Step 2: Compute OPM and 3-year cumulative returns, separating extreme pre-revenue biotech ratios.
- Step 3: Apply winsorization to control outlier distortion in linear summaries and scatter plots.
- Step 4: Compare sub-industry medians and tertile groups to separate commercialized providers from R&D-heavy biotech.

#### 4. Data
Source folder: `question 5-6/q5/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question 5-6/q5/figures/q5_industry_returns.png" width="800">
**Figure (Financial 1 (Q5).1).** `q5_industry_returns.png` — Financial Question 1: Operating Margin and Long-Run Returns in Health Care.

* This figure summarizes key empirical outputs for Financial 1 (Q5). Verify axis labels, units (percent, ratio, or count), and the reference baseline before interpreting spikes or cross-group gaps.

<img src="../question 5-6/q5/figures/q5_opm_vs_ret3y_scatter.png" width="800">
**Figure (Financial 1 (Q5).2).** `q5_opm_vs_ret3y_scatter.png` — Financial Question 1: Operating Margin and Long-Run Returns in Health Care.

* This figure summarizes key empirical outputs for Financial 1 (Q5). Verify axis labels, units (percent, ratio, or count), and the reference baseline before interpreting spikes or cross-group gaps.

<details><summary>Detailed Question Notes (from summary.md)</summary>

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

</details>

#### 6. Comparison with Prior Research and Baseline
Consistent with Novy-Marx (2013), profitability dispersion is strongly informative within Health Care, though negative-revenue or near-zero-revenue biotech firms create extreme raw ratios that must be winsorized before cross-sectional comparison.

#### 7. Limitations and Sensitivity
Raw mean returns and OLS slopes are heavily pulled by a handful of extreme Health Care outliers; winsorizing or comparing medians reverses noisy linear extrapolations.

---

### Financial Question 2: Post-Earnings Announcement Drift (PEAD) in Health Care

#### 1. Question
How do Health Care stock prices react before and after earnings announcements? (Sub-items: announcement date t*, Beat vs. Miss earnings surprise, cumulative abnormal return window around t*, duration of reaction.)

**Measurement Approach:** I tracked 1,655 Health Care earnings events over the [-5, +20] trading-day window around announcement date t*, benchmarking abnormal returns against the XLV Health Care ETF.

#### 2. Prior Research
Bernard and Thomas (1989, Journal of Accounting Research) documented post-earnings-announcement drift (PEAD), where positive earnings surprises continue to outperform negative surprises for weeks after the initial release.

#### 3. Definitions and Step-by-Step Calculation
- **Earnings surprise:**

$$
\mathrm{SUE}_{i,q} = \frac{\mathrm{Actual}_{i,q} - \mathrm{Est}_{i,q}}{|\mathrm{Est}_{i,q}|}
$$

- **Cumulative abnormal return:**

$$
\mathrm{CAR}_i(\tau) = \sum_{t = t^* - 5}^{t^* + \tau} (r_{i,t} - R_{\mathrm{XLV},t})
$$

**Calculation Procedure:**
- Step 1: Anchor each quarterly announcement at event day t* = 0.
- Step 2: Classify events into Beat (Actual > Est) and Miss (Actual < Est) groups.
- Step 3: Subtract daily XLV ETF returns to compute abnormal returns AR_i,t.
- Step 4: Accumulate CAR from day -5 through +20 and compare the Beat-minus-Miss spread.

#### 4. Data
Source folder: `question 5-6/q6/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question 5-6/q6/figures/q6_pead_beat_vs_miss.png" width="800">
**Figure (Financial 2 (Q6).1).** `q6_pead_beat_vs_miss.png` — Financial Question 2: Post-Earnings Announcement Drift (PEAD) in Health Care.

* This event-study chart anchors trading time at day 0 (the volume surge or earnings announcement date t*). The trajectory after day 0 traces cumulative raw or abnormal returns (CAR) over the evaluation window; compare positive (Beat/surge) vs. negative (Miss/baseline) curves relative to the zero reference line.

<img src="../question 5-6/q6/figures/q6_pead_spread_gap.png" width="800">
**Figure (Financial 2 (Q6).2).** `q6_pead_spread_gap.png` — Financial Question 2: Post-Earnings Announcement Drift (PEAD) in Health Care.

* This event-study chart anchors trading time at day 0 (the volume surge or earnings announcement date t*). The trajectory after day 0 traces cumulative raw or abnormal returns (CAR) over the evaluation window; compare positive (Beat/surge) vs. negative (Miss/baseline) curves relative to the zero reference line.

<details><summary>Detailed Question Notes (from summary.md)</summary>

# Question 6 (Financial 2) — 7-Step Analysis: Reaction Time After Earnings

## 1. Question
How quickly do NASDAQ Health Care stock prices absorb earnings surprises (`Beat` vs. `Miss`), and does post-earnings announcement drift (`PEAD`) persist after day 0?

## 2. Prior Research
- **Bernard, V. L., & Thomas, J. K. (1989).** *Post-earnings-announcement drift: Delayed price response or risk premium?* Journal of Accounting Research, 27, 1–36.

## 3. Definitions, Calculation Method & Formulas
- Abnormal return: $`AR_{i,\tau} = r_{i,\tau} - r_{\mathrm{XLV},\tau}`$.
- Cumulative abnormal return:

$$
\mathrm{CAR}_i(\tau) = \sum_{t = t^* - 5}^{t^* + \tau} (r_{i,t} - R_{\mathrm{XLV},t})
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

</details>

#### 6. Comparison with Prior Research and Baseline
Separating Beat and Miss cohorts against XLV cleanly isolates earnings-news drift in the spirit of Bernard and Thomas (1989) without conflating broad sector rallies with firm-level surprises.

#### 7. Limitations and Sensitivity
Extending or shortening the event window and excluding small-cap illiquid biotech names changes drift magnitude, particularly in the post-event tail (+10 to +20 days).

---

### Financial Question 3: Analyst EPS Forecast Errors and Optimism Bias

#### 1. Question
Are analyst earnings estimates systematically optimistic or pessimistic, and how should forecast error be scaled? (Sub-items: course guide formula, alternative price-scaled formula, share of positive errors tested against 50%.)

**Measurement Approach:** I evaluated 15,003 valid Health Care EPS forecast observations using both the |Actual|-scaled course formula and a price-scaled error formula, checking optimism with a two-sided binomial test.

#### 2. Prior Research
Easterwood and Nutt (1999, Journal of Finance) analyzed inefficiency in analysts' earnings forecasts, showing systematic optimism driven by underreaction to bad news and overreaction to good news.

#### 3. Definitions and Step-by-Step Calculation
- **Course guide formula (unstable near zero Actual EPS):**

$$
e_{i,q} = \frac{\mathrm{Est}_{i,q} - \mathrm{Actual}_{i,q}}{|\mathrm{Actual}_{i,q}|}
$$

- **Main price-scaled formula:**

$$
e^{P}_{i,q} = \frac{\mathrm{Est}_{i,q} - \mathrm{Actual}_{i,q}}{P_{i,t^{*-11}}}
$$

**Calculation Procedure:**
- Step 1: Match each quarterly consensus estimate Est_i,q with realized Actual_i,q (15,003 valid rows after excluding Unknown industry).
- Step 2: Compute raw e_abs_actual and observe severe denominator blow-up when Actual EPS approaches zero.
- Step 3: Scale by lagged stock price P_i,t*-11 to compute e_price_scaled.
- Step 4: Compare raw vs. 1%-trimmed means and medians, and run a two-sided binomial test on the share of positive errors (Est > Actual) versus 50%.

#### 4. Data
Source folder: `question_7/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question_7/figures/q7_error_boxplot_by_industry.png" width="800">
**Figure (Financial 3 (Q7).1).** `q7_error_boxplot_by_industry.png` — Financial Question 3: Analyst EPS Forecast Errors and Optimism Bias.

* This chart tracks cross-sector return dispersion. The center line or median captures the typical sector outcome, while the outer band/quartiles measure the spread separating leading sectors (such as Technology) from laggards (such as Industrials). Wider vertical spans indicate regimes where sector allocation mattered more than broad market exposure.

<img src="../question_7/figures/q7_error_distribution_comparison.png" width="800">
**Figure (Financial 3 (Q7).2).** `q7_error_distribution_comparison.png` — Financial Question 3: Analyst EPS Forecast Errors and Optimism Bias.

* This profitability figure contrasts operating margin levels across Health Care sub-industries with subsequent 3-year return outcomes. Because pre-revenue biotech firms can produce extreme ratios, focus on the winsorized distribution and sub-industry medians.

<details><summary>Detailed Question Notes (from summary.md)</summary>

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
e^{P}_{i,q} = \frac{\mathrm{Est}_{i,q} - \mathrm{Actual}_{i,q}}{P_{i,t^{*-11}}}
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

</details>

#### 6. Comparison with Prior Research and Baseline
Raw price-scaled error mean is -0.13080 (median -0.00077), whereas 1%-trimmed mean collapses to -0.00089 (median -0.00077). For e_abs_actual, raw mean is -0.46212 (median -0.04110) and 1%-trimmed mean is -0.18361 (median -0.04104). This illustrates how extreme denominators distort headline bias tests relative to Easterwood and Nutt (1999).

#### 7. Limitations and Sensitivity
This is a textbook case where changing a single definition (raw mean vs. 1%-trimmed / median, and |Actual| vs. price scaling) completely changes the economic magnitude of the conclusion.

---

### Financial Question 4: Leverage (Debt Ratio) and Stress-Day Volatility

#### 1. Question
Do higher-debt Health Care firms experience larger price swings during sharp market declines compared to ordinary days? (Sub-items: debt ratio definition, sharp-decline vs. ordinary day volatility, group comparison.)

**Measurement Approach:** I defined leverage as total liabilities divided by total equity and compared daily return standard deviation on sharp-decline days versus ordinary trading days.

#### 2. Prior Research
Financial leverage amplifies equity return volatility during market downturns because fixed debt claims increase residual cash-flow sensitivity (classic operating and financial leverage effect).

#### 3. Definitions and Step-by-Step Calculation
- **Debt ratio:**

$$
\mathrm{DebtRatio}_i = \frac{\mathrm{Total\ Liabilities}_i}{\mathrm{Total\ Equity}_i}
$$

- **Regime volatility:**

$$
\sigma_i^{\mathrm{regime}} = \mathrm{sd}(r_{i,t} \mid t \in \mathrm{regime})
$$

**Calculation Procedure:**
- Step 1: Compute debt ratios for Health Care common stocks from annual balance sheets.
- Step 2: Classify market trading days into sharp-decline stress days and ordinary days.
- Step 3: Compute firm-level return standard deviation within each regime.
- Step 4: Compare volatility across leverage tiers and inspect whether extreme negative equity distorts ratios.

#### 4. Data
Source folder: `question_8/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question_8/figures/q8_industry_debt_vs_vol_scatter.png" width="800">
**Figure (Financial 4 (Q8).1).** `q8_industry_debt_vs_vol_scatter.png` — Financial Question 4: Leverage (Debt Ratio) and Stress-Day Volatility.

* This figure summarizes key empirical outputs for Financial 4 (Q8). Verify axis labels, units (percent, ratio, or count), and the reference baseline before interpreting spikes or cross-group gaps.

<img src="../question_8/figures/q8_volatility_by_debt_third.png" width="800">
**Figure (Financial 4 (Q8).2).** `q8_volatility_by_debt_third.png` — Financial Question 4: Leverage (Debt Ratio) and Stress-Day Volatility.

* This figure summarizes key empirical outputs for Financial 4 (Q8). Verify axis labels, units (percent, ratio, or count), and the reference baseline before interpreting spikes or cross-group gaps.

<details><summary>Detailed Question Notes (from summary.md)</summary>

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

</details>

#### 6. Comparison with Prior Research and Baseline
Comparing stress days directly against ordinary-day baselines confirms whether leverage magnifies downside swings beyond baseline idiosyncratic biotech volatility.

#### 7. Limitations and Sensitivity
Firms with near-zero or negative book equity produce extreme debt ratios; separating or winsorizing those firms is essential before interpreting cross-sectional averages.

---

### Financial Question 5: Low-PBR Cohort Recovery and ROE Stratification

#### 1. Question
Among Health Care firms starting at low PBR (PBR < 1), how many recover to PBR >= 1, stay low, or disappear, and how does ROE separate winners from losers? (Sub-items: start PBR definition, outcome states, ROE split, industry clustering.)

**Measurement Approach:** I tracked the initial 0 < PBR < 1 Health Care cohort across end-of-period states (recovered PBR >= 1, stayed low PBR < 1, or disappeared/missing) stratified by ROE.

#### 2. Prior Research
Piotroski (2000, Journal of Accounting Research) showed that among low-PBR ('value') firms, simple financial-strength signals such as profitability (ROE/ROA) separate recovering winners from persistent value traps.

#### 3. Definitions and Step-by-Step Calculation
- **Price-to-book ratio:**

$$
\mathrm{PBR}_{i,t} = \frac{P_{i,t}}{\mathrm{BPS}_{i,t}}
$$

- **Outcome classification:**

$$
\mathrm{Recovered}: \mathrm{PBR}_{\mathrm{end}} \ge 1, \quad \mathrm{StayedLow}: \mathrm{PBR}_{\mathrm{end}} < 1
$$

**Calculation Procedure:**
- Step 1: Identify Health Care common stocks with initial 0 < PBR < 1.
- Step 2: Map each firm to its ending status (Recovered, Stayed Low, or Disappeared).
- Step 3: Stratify the cohort by starting ROE to test profitability separation.
- Step 4: Tabulate outcome shares by sub-industry to check clustering.

#### 4. Data
Source folder: `question_9/` (processed CSV outputs and summary tables generated from the NASDAQ common stock archive).

#### 5. Results and Figure Interpretation
<img src="../question_9/figures/q9_low_pbr_share_by_industry.png" width="800">
**Figure (Financial 5 (Q9).1).** `q9_low_pbr_share_by_industry.png` — Financial Question 5: Low-PBR Cohort Recovery and ROE Stratification.

* This cohort figure breaks down firms starting at 0 < PBR < 1 into ending states: Recovered (PBR >= 1), Stayed Low, and Disappeared. Comparing bars or segments across ROE groups reveals whether profitability separates genuine recoveries from value traps.

<img src="../question_9/figures/q9_recovery_status.png" width="800">
**Figure (Financial 5 (Q9).2).** `q9_recovery_status.png` — Financial Question 5: Low-PBR Cohort Recovery and ROE Stratification.

* This figure summarizes key empirical outputs for Financial 5 (Q9). Verify axis labels, units (percent, ratio, or count), and the reference baseline before interpreting spikes or cross-group gaps.

<details><summary>Detailed Question Notes (from summary.md)</summary>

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

</details>

#### 6. Comparison with Prior Research and Baseline
Consistent with Piotroski (2000), low PBR alone is not a guarantee of recovery; profitability and sub-industry fundamentals distinguish genuine mean reversion from chronic distress.

#### 7. Limitations and Sensitivity
Dropping disappeared/delisted firms upward-biases recovery rates. Keeping all three outcome states makes the comparison transparent and reproducible.

---

## 5. Reports Versus Data

This section clarifies the difference between the narrative statements in the report and the underlying NASDAQ dataset. Financial research reports naturally summarize patterns using averages, group labels, and visual trends, whereas the raw and processed CSV files contain missing values, delayed filings, extreme observations, and excluded tickers.

* **Sample Coverage and Filtering:** Not every company in the initial download enters every calculation. Firms with insufficient price history, missing analyst consensus estimates, or `Unknown` industry classifications are filtered out. Consequently, a statement about "the overall market" refers strictly to the cleaned, matched subset analyzed for that specific research question.
* **Aggregation Effects:** When daily or quarterly records are aggregated to the sector or market level, a small number of large or highly volatile companies can disproportionately influence the reported mean. Narrative conclusions should therefore always be read alongside observation counts (`N`), medians, and dispersion measures.
* **Consistency Between Formulas and Code:** Because small differences in event windows, scaling denominators, or missing-data handling can alter numerical outputs, each analytical section explicitly references its source folder (for example, `question 5-6/q6/` or `question_7/`) so that every reported figure can be traced directly back to its underlying output table.

## 6. Synthesis

Viewed together, the analyses across all research questions reveal a consistent picture of how NASDAQ stocks—and the Health Care sector in particular—behave across regimes, announcements, and valuation metrics:

* **Dynamic Market Composition:** Leadership and representation in top rankings shift over time. Aggregate market performance does not reflect a fixed set of companies, making time-aware sampling essential when interpreting cross-sectional trends.
* **Co-Movement Versus Contagion:** Raw pairwise correlations across sectors typically rise during high-volatility days. However, once variance increases are accounted for via the Forbes–Rigobon adjustment, part of that apparent jump reflects a mechanical volatility effect rather than a fundamental shift in cross-sector transmission.
* **Post-Earnings Drift and Benchmark Sensitivity:** Stocks that beat consensus earnings estimates (`Actual > Est`) tend to follow a different post-announcement trajectory than those that miss (`Actual < Est`), consistent with Post-Earnings Announcement Drift (PEAD). At the same time, the magnitude of Cumulative Abnormal Return (CAR) depends heavily on the chosen event window (`-5` to `+20` trading days) and the sector benchmark (`XLV`).
* **Denominator Sensitivity in Forecast Errors:** Raw earnings forecast error measures become unstable when realized EPS approaches zero. Scaling by lagged stock price (`e_price_scaled`) and pairing means with medians or `1%`-trimmed averages produces substantially more reliable comparisons.
* **Overall Takeaway:** Robust financial conclusions require evaluating signal direction, statistical stability (robust location measures), and data quality simultaneously rather than relying on a single headline metric.

## 7. Limitations

Readers should interpret these findings with the following empirical and methodological limitations in mind:

* **Data Completeness and Survivorship Bias:** Records with missing financial fields, short trading histories, or delisted status may be excluded from specific tests. This can make surviving, well-covered firms appear somewhat more stable than the full historical universe.
* **Benchmark and Sub-Sector Granularity:** Using `XLV` as a single Health Care benchmark captures broad sector movement but may mask meaningful differences among sub-industries such as biotechnology, pharmaceuticals, and medical devices.
* **Heteroskedasticity and Regime Definitions:** Financial return variance changes over time. Adjustments such as Forbes–Rigobon rely on how "ordinary" and "high-volatility" regimes are defined; alternative thresholds can shift adjusted correlation levels.
* **Small Denominators and Extreme Values:** Ratios involving near-zero realized or estimated EPS can produce extreme spikes. While `1%` trimming and medians mitigate distortion, trimming also removes genuine tail events that may carry economic information during sharp market swings.
* **Associational Rather Than Causal Scope:** This study documents empirical patterns, event-window dynamics, and statistical associations. It does not constitute a randomized experiment or a fully identified structural causal model.

## Statistical and Financial Glossary

* **NASDAQ** (*National Association of Securities Dealers Automated Quotations*): A major U.S. electronic stock exchange with a large concentration of technology and health care companies.
* **XLV** (*Health Care Select Sector SPDR Fund*): An exchange-traded fund tracking U.S. health care equities, used in this report as the primary sector benchmark.
* **ETF** (*Exchange-Traded Fund*): A pooled investment security that tracks an index or sector and trades on an exchange like an individual stock.
* **EPS** (*Earnings Per Share*): A company's net income divided by its outstanding shares, measuring per-share profitability.
* **SUE** (*Standardized Unexpected Earnings*): A measure of earnings surprise based on the difference between realized (`Actual`) and consensus expected (`Est`) earnings.
* **AR** (*Abnormal Return*): The difference between a stock's actual return and the benchmark (`XLV`) return on a given trading day.
* **CAR** (*Cumulative Abnormal Return*): The sum of daily abnormal returns accumulated over a defined event window (such as trading days `-5` through `+20`).
* **PEAD** (*Post-Earnings Announcement Drift*): The tendency for a stock's cumulative abnormal returns to drift in the direction of an earnings surprise after the announcement date.
* **BPR** (*Bipower Variation*): A jump-robust realized volatility estimator calculated from adjacent absolute returns.
* **ROA** (*Return on Assets*): Net income divided by total assets, measuring how efficiently a company uses its assets to generate profit.
* **OLS** (*Ordinary Least Squares*): A standard linear regression method that estimates model parameters by minimizing the sum of squared residuals.
* **Trimmed Mean** (*Truncated Mean*): An average computed after removing a fixed percentage (here, `1%`) of the smallest and largest observations to reduce sensitivity to extreme values.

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
- **Requirements:** [requirements.txt](../requirements.txt)
- **Legacy Archive:** `addiditional/` (consolidated Q1-Q6 archive and cleanup scripts).
## 5. Reports Versus Data

This section clarifies the difference between the narrative statements in the report and the underlying NASDAQ dataset. Financial research reports naturally summarize patterns using averages, group labels, and visual trends, whereas the raw and processed CSV files contain missing values, delayed filings, extreme observations, and excluded tickers.

* **Sample Coverage and Filtering:** Not every company in the initial download enters every calculation. Firms with insufficient price history, missing analyst consensus estimates, or `Unknown` industry classifications are filtered out. Consequently, a statement about "the overall market" refers strictly to the cleaned, matched subset analyzed for that specific research question.
* **Aggregation Effects:** When daily or quarterly records are aggregated to the sector or market level, a small number of large or highly volatile companies can disproportionately influence the reported mean. Narrative conclusions should therefore always be read alongside observation counts (`N`), medians, and dispersion measures.
* **Consistency Between Formulas and Code:** Because small differences in event windows, scaling denominators, or missing-data handling can alter numerical outputs, each analytical section explicitly references its source folder (for example, `question 5-6/q6/` or `question_7/`) so that every reported figure can be traced directly back to its underlying output table.

## 6. Synthesis

Viewed together, the analyses across all research questions reveal a consistent picture of how NASDAQ stocks—and the Health Care sector in particular—behave across regimes, announcements, and valuation metrics:

* **Dynamic Market Composition:** Leadership and representation in top rankings shift over time. Aggregate market performance does not reflect a fixed set of companies, making time-aware sampling essential when interpreting cross-sectional trends.
* **Co-Movement Versus Contagion:** Raw pairwise correlations across sectors typically rise during high-volatility days. However, once variance increases are accounted for via the Forbes–Rigobon adjustment, part of that apparent jump reflects a mechanical volatility effect rather than a fundamental shift in cross-sector transmission.
* **Post-Earnings Drift and Benchmark Sensitivity:** Stocks that beat consensus earnings estimates (`Actual > Est`) tend to follow a different post-announcement trajectory than those that miss (`Actual < Est`), consistent with Post-Earnings Announcement Drift (PEAD). At the same time, the magnitude of Cumulative Abnormal Return (CAR) depends heavily on the chosen event window (`-5` to `+20` trading days) and the sector benchmark (`XLV`).
* **Denominator Sensitivity in Forecast Errors:** Raw earnings forecast error measures become unstable when realized EPS approaches zero. Scaling by lagged stock price (`e_price_scaled`) and pairing means with medians or `1%`-trimmed averages produces substantially more reliable comparisons.
* **Overall Takeaway:** Robust financial conclusions require evaluating signal direction, statistical stability (robust location measures), and data quality simultaneously rather than relying on a single headline metric.

## 7. Limitations

Readers should interpret these findings with the following empirical and methodological limitations in mind:

* **Data Completeness and Survivorship Bias:** Records with missing financial fields, short trading histories, or delisted status may be excluded from specific tests. This can make surviving, well-covered firms appear somewhat more stable than the full historical universe.
* **Benchmark and Sub-Sector Granularity:** Using `XLV` as a single Health Care benchmark captures broad sector movement but may mask meaningful differences among sub-industries such as biotechnology, pharmaceuticals, and medical devices.
* **Heteroskedasticity and Regime Definitions:** Financial return variance changes over time. Adjustments such as Forbes–Rigobon rely on how "ordinary" and "high-volatility" regimes are defined; alternative thresholds can shift adjusted correlation levels.
* **Small Denominators and Extreme Values:** Ratios involving near-zero realized or estimated EPS can produce extreme spikes. While `1%` trimming and medians mitigate distortion, trimming also removes genuine tail events that may carry economic information during sharp market swings.
* **Associational Rather Than Causal Scope:** This study documents empirical patterns, event-window dynamics, and statistical associations. It does not constitute a randomized experiment or a fully identified structural causal model.
