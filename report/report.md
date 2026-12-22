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

Round 1 analyzes NASDAQ common stocks across market prices, market-cap snapshots, and sector labels. Round 2 zooms into **Health Care** common stocks using annual financial statements, quarterly earnings announcement dates (`t*`), and consensus/actual EPS datasets.

| Question | Folder | CSV Files | Approx. Rows | PNG Figures |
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

- **Missing trading days & delistings:** Handled with explicit status flags / outer joins rather than silent survivorship filtering.
- **Splits & extreme single-day moves:** Adjusted price series are used where available, and rolling windows are checked for single-day step artifacts.
- **Large raw files (>100 MB):** `data/raw/nasdaq_annual_financials.csv` (~126 MB) and `data/raw/checkpoints/annual_fin_ckpt.csv` (~126 MB) are excluded via `.gitignore` to comply with GitHub limits.
- **Reproducibility & path hygiene:** Tickers are treated as strings; local Windows paths (`./ are stripped from active docs; LaTeX display equations use standalone `
$$
...
$$
` blocks for clean GitHub rendering.

---

## 3. First Round: Common Questions 1-4

### Common Question 1: Market-Cap Rank Persistence and Sector Mobility

#### 1. Question
Copy of original question: How persistent are top market-cap rankings over time, and how large are rank movements across sectors? (Sub-items: retention in Top-30, newcomers vs. dropouts, rank mobility by sector, comparison against a random baseline, treatment of new listings and delistings.)

**Operationalization:** I operationalized Top-30 persistence as the count and turnover share of firms present in both the start (~Dec 2023) and end (Dec 2026) Top-30 market-cap sets, and sector rank mobility as the mean absolute rank change |R_end - R_start|.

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

**Interpretation:** This figure summarizes key empirical outputs for Common 1 (Q1). Verify axis labels, units (percent, ratio, or count), and the reference baseline before interpreting spikes or cross-group gaps.

<img src="../question 1-4/q1/figures/q1_rank_move_by_sector.png" width="800">

**Figure (Common 1 (Q1).2).** `q1_rank_move_by_sector.png` — Common Question 1: Market-Cap Rank Persistence and Sector Mobility.

**Interpretation:** This figure visualizes market-cap rank stability. The horizontal/vertical positions compare start (~Dec 2023) and end (Dec 2026) rankings; firms remaining inside the Top-30 cluster near the diagonal/survivor block (24 firms), while newcomers (6) and dropouts (6) mark structural turnover. Read the gap against the 1,000-shuffle random baseline (33.05 vs. observed 14.18).

**More Detailed Analysis:**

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

#### Newcomers and Dropouts Analysis (Top-30 Structural Turnover)

Beyond overall rank correlation, the core economic insight of Common 1 (Q1) lies in separating **incumbent retention** from **boundary turnover** between ~Dec 2023 and Dec 2026:

- **Survivors (24 firms):** Firms present in both the initial and terminal Top-30 sets ($S_{\text{start}} \cap S_{\text{end}}$), capturing mega-cap incumbency.
- **Newcomers (6 firms):** Firms entering the Top-30 ($S_{\text{end}} \setminus S_{\text{start}}$), reflecting capital inflows, relative outperformance, or index-weight expansion.
- **Dropouts (6 firms):** Firms exiting the Top-30 ($S_{\text{start}} \setminus S_{\text{end}}$), reflecting relative stagnation, competitive displacement, or delisting/status changes.

$$
\mathrm{Turnover}_{30} = \frac{|S_{\text{end}} \setminus S_{\text{start}}|}{30} = \frac{6}{30} = 20\%, \qquad
\mathrm{Churn}_{30} = \frac{|S_{\text{end}} \setminus S_{\text{start}}| + |S_{\text{start}} \setminus S_{\text{end}}|}{60} = 20\%
$$

**Interpretation:** Six entrants and six exits represent a **20%** boundary turnover rate, yet the observed mean absolute rank move (**14.18**) remains far below the 1,000-shuffle permutation baseline (**33.05**, empirical $p = 0.0000$). Crucially, dropouts must be distinguished from delisted firms so that survivorship filtering does not understate true market mobility.

#### 6. Comparison with Prior Research and Baseline
Consistent with Chan et al. (2003), leadership is far from random: 24 of 30 firms remain in the Top-30, and observed mean absolute rank mobility (14.18) is less than half of the 1,000-shuffle baseline (33.05, empirical p = 0.0000). The stronger persistence relative to broad multi-decade samples reflects the shorter 3-year window and mega-cap concentration.

#### 7. Limitations

- **Universe and survivorship limits:** Incomplete historical constituent snapshots and missing post-delisting prices constrain long-horizon inference.
- **Definition sensitivity:** Window lengths, (k, c) thresholds, and trimming/winsorization rules affect means far more than medians.
- **Local raw archive dependency:** Large raw files (~126 MB each) are excluded from GitHub under the 100 MB limit, requiring local archive paths for full recomputation.
- **External generalization:** Results are specific to NASDAQ common stocks (and Health Care in Round 2) and require dedicated replication elsewhere.

## 8. References

1. Bernard, V. L., & Thomas, J. K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? *Journal of Accounting Research*, 27, 1-36.
2. Chan, L. K. C., Karceski, J., & Lakonishok, J. (2003). The level and persistence of growth rates. *Journal of Finance*, 58(2), 643-684.
3. Easterwood, J. C., & Nutt, S. R. (1999). Inefficiency in analysts' earnings forecasts: Systematic misreaction or systematic optimism? *Journal of Finance*, 54(5), 1777-1797.
4. Fama, E. F., & French, K. R. (1992). The cross-section of expected stock returns. *Journal of Finance*, 47(2), 427-465.
5. Forbes, K. J., & Rigobon, R. (2002). No contagion, only interdependence: Measuring stock market comovements. *Journal of Finance*, 57(5), 2223-2261.
6. Jegadeesh, N., & Titman, S. (1993). Returns to buying winners and selling losers: Implications for stock market efficiency. *Journal of Finance*, 48(1), 65-91.
7. Novy-Marx, R. (2013). The other side of value: The gross profitability premium. *Journal of Financial Economics*, 108(1), 1-28.
8. Piotroski, J. D. (2000). Value investing: The use of historical financial statement information to separate winners from losers. *Journal of Accounting Research*, 38, 1-41.
9. Solnik, B., & Roulet, J. (2000). Dispersion as cross-sectional correlation. *Financial Analysts Journal*, 56(1), 54-61.
10. Ball, R., & Brown, P. (1968). An empirical evaluation of accounting income numbers. *Journal of Accounting Research*, 6(2), 159-178.

## 9. Appendix

- **AI Use Log:** [docs/ai_log.md](../docs/ai_log.md)
- **Requirements:** [requirements.txt](../requirements.txt)
- **Legacy Archive:** `addiditional/` (consolidated Q1-Q6 archive and cleanup scripts).
