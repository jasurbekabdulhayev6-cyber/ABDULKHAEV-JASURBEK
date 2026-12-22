# Question 1 (Common 1) — 7-Step Analysis: Market-Cap Ranking

## 1. Question
How persistent are NASDAQ market-cap rankings over the 3-year window? How many Top-30 firms survived, how many newcomers entered, and how does sector rank mobility compare against a random baseline?

## 2. Prior Research
- **Chan, L. K. C., Karceski, J., & Lakonishok, J. (2003).** *The level and persistence of growth rates.* Journal of Finance, 58(2), 643–684.
- We adapt their persistence-vs.-chance benchmark by comparing observed rank moves against a randomly shuffled ranking baseline.

## 3. Definitions, Calculation Method & Formulas
- Rank at start/end: $R_{i,t} = 	ext{rank}(-	ext{MarketCap}_{i,t})$.
- Absolute rank move: $|\Delta R_i| = |R_{i,end} - R_{i,start}|$.
- Random baseline: permutation of ending ranks compared against starting ranks.

## 4. Data & Cleaning
- Source: `data\processed\common1_market_cap_panel.csv`
- Valid firms (excluding `Unknown` sector): **2644**

## 5. Results
- **Top-30 survivors:** 8 | **Newcomers:** 22
- **Observed mean |rank move|:** 434.00 vs. **Random baseline:** 885.91
- Outputs: `data/q1_market_cap_ranks.csv`, `data/q1_sector_summary.csv`, `figures/`.

## 6. Comparison with Prior Research
- Consistent with Chan et al. (2003), comparing observed persistence to a chance benchmark isolates genuine size persistence from random drift.

## 7. Sensitivity & Limitations
- Survivorship bias (delisted firms) and missing start-window market-cap snapshots can affect Top-30 turnover.