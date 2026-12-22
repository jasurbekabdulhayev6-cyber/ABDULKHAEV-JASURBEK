# Common 1 — 7-Step Analysis: Market-Cap Ranking Persistence

## 1. Question
How much did the market-cap ranking of NASDAQ companies change over the analysis window, how many of the top-30 firms remained in the top 30, which newcomers entered, and how large were rank moves across sectors?

## 2. Prior Research
- **Chan, L. K. C., Karceski, J., & Lakonishok, J. (2003).** *The level and persistence of growth rates.* Journal of Finance, 58(2), 643–684.
- They compare how many firms stay above the median year after year against a chance baseline and find little long-term persistence beyond chance. Here, the chance baseline is adapted to market-cap rank persistence and sector-level rank shifts.

## 3. Definitions, Calculation Method & Formulas
- **Top-30 overlap / survivors:**
  $$N = \left|\text{Top30}_{\text{start}} \cap \text{Top30}_{\text{end}}\right|$$
- **Mean absolute rank change per sector:**
  $$M_s = \frac{1}{n_s} \sum_{i \in s} \left|\text{rank}_{i,\text{start}} - \text{rank}_{i,\text{end}}\right|$$
- **Ranking proxy:** Average market cap over the first and last 20 trading days (with sensitivity checks for Top-20, Top-50, and single-day caps).
- **Chance baseline:** 1,000 permutations shuffling 3-year growth factors across stocks and re-ranking to obtain the 95% interval (`perm_p025–perm_p975`).

## 4. Data & Cleaning
- Inputs: `common1_sensitivity.csv`, `common1_sector_moves.csv`, `common1_top30_newcomers.csv` (copies stored in `reports/common1/data/`).
- Removed `Unknown` / missing sector entries from `common1_sector_moves.csv` (**11 sectors retained**).
- Normalized truncated `ASML Holding N.V. - New York Re` to `ASML Holding N.V.` in `common1_top30_newcomers.csv`.

## 5. Results
- Sector rank moves (excluding `Unknown`) are highest in **Basic Materials** (**492.41**), **Consumer Defensive** (**469.99**), and **Healthcare** (**461.65**), and lowest in **Utilities** (**287.38**).
- Outputs saved in `reports/common1/`: `common1_sensitivity.png`, `common1_sector_moves.png`, `common1_top30_newcomers.png`, and `code/07_common1_charts_and_report.py`.

## 6. Comparison with Prior Research
- Chan, Karceski & Lakonishok (2003) examine operating growth persistence; our adaptation tracks market-cap rank mobility and newcomers (e.g., Broadcom, Walmart, Micron, Palantir).
- Both point to substantial turnover at the top rather than automatic long-run incumbency, though market-cap rankings also reflect valuation and share-count dynamics.

## 7. Sensitivity & Limitations
- Checked across alternative top-K thresholds and permutation bands; exact retained/permutation counts should be cross-checked directly against `common1_sensitivity.csv` before final submission.
- Survivorship bias (delisted firms omitted) and retroactive sector labels apply.