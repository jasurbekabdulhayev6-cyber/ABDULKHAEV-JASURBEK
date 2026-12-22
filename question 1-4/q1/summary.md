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
