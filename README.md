# ABDULKHAEV-JASURBEK

Final project for statistical consultation on NASDAQ common stocks and the Health Care sector (XLV).

- Final Report: [report/STATISTICAL CONSULTING FINAL REPORT.md](report/STATISTICAL%20CONSULTING%20FINAL%20REPORT.md)
- AI Use Log: [docs/ai_log.md](docs/ai_log.md)

## One-Sentence Conclusions (Questions 1-9)

1. Common 1: Retained 22 of 30 firms (8 newcomers, 6 dropouts after treating SPCX and SKHY as 2026 new listings) with mean |rank move| 14.18 vs. 33.05 shuffle baseline (p = 0.0000); sources: `data/processed/common1_top30_snapshot.csv`, `data/processed/common1_market_cap_panel.csv`, `reports/common1/data/common1_top30_newcomers.csv`.
2. Common 2: Health Care sector led with +177.2% cumulative return (vs. +9.0% Industrials) and 68,611 volume spikes; sources: `reports/common2/data/common2_sector_summary.csv`, `report/STATISTICAL CONSULTING FINAL REPORT.md`.
3. Common 3: Rolling Health Care / cross-sector correlations rose on sharp-decline days; Forbes-Rigobon adjustment separates volatility inflation from true co-movement; source: `question 1-4/data/q3_pairwise_corr.csv`.
4. Common 4: Post-surge returns across h = 5, 10, 20 depend on (k, c) thresholds and cooldown rules (68,611 spike log reference); sources: `question 1-4/data/q4_volume_spike_events.csv`, `report/STATISTICAL CONSULTING FINAL REPORT.md`.
5. Financial 1: 3-year Health Care returns rose from Low OPM (+0.1%, n=294) to Mid OPM (+45.7%, n=420) and High OPM (+109.8%, n=166); sources: `question 5-6/data/q5_hc_raw.csv`, `question 5-6/data/q5_opm_tertiles_summary.csv`.
6. Financial 2: Evaluated 1,655 Health Care earnings events (1,061 Beat, 594 Miss) over [-5, +20] days; mean CAR at d_0 is +1.62% vs -0.29% (+1.91 pp) and at d_20 is +4.67% vs -0.31% (+4.98 pp); source: `question 5-6/q6/data/q6_pead_event_cars.csv`.
7. Financial 3: Raw e_price_scaled mean was -0.13080 (median -0.00077), 1%-trimmed mean -0.00089; source: `report/STATISTICAL CONSULTING FINAL REPORT.md`.
8. Financial 4: Health Care AssetTurnover summary shows n=881, mean=0.3385, median=0.0804 (prior report note: Spearman rho = -0.0703, p = 0.0539); sources: GitHub `question 8/output/question8_results.csv`, `report/STATISTICAL CONSULTING FINAL REPORT.md`.
9. Financial 5: Health Care PriceToBook summary shows n=880, mean=1.9767, median=1.6123; low-PBR cohorts split by ROE separate recoveries (PBR >= 1) from persistent low-PBR and delisted firms; sources: GitHub `question 9/output/question9_results.csv`, `report/STATISTICAL CONSULTING FINAL REPORT.md`.


## How to Run
1. pip install -r requirements.txt
2. Set raw data path via environment variable (not hardcoded).
3. Run scripts in code/ in numerical order.

## Figure ? Code ? CSV Mapping

| Figure | Code | Source CSV |
| :--- | :--- | :--- |
| `figures/fig01_common1_sector_snapshot.png` | `code/02_download_prices_and_common1.py / code/06_common1_market_cap.py` | `data/processed/` |
| `figures/fig01_top30_slope.png` | `code/02_download_prices_and_common1.py / code/06_common1_market_cap.py` | `data/processed/` |
| `figures/fig02_sector_rank_moves.png` | `code/` | `data/processed/` |
| `question 1-4/q1/figures/q1_firm_count_by_sector.png` | `code/` | `data/processed/` |
| `question 1-4/q1/figures/q1_rank_move_by_sector.png` | `code/` | `data/processed/` |
| `question 1-4/q1/figures/q1_top30_company_rank_comparison.png` | `code/02_download_prices_and_common1.py / code/06_common1_market_cap.py` | `data/processed/` |
| `question 1-4/q1/figures/q1_top30_newcomers_by_sector.png` | `code/02_download_prices_and_common1.py / code/06_common1_market_cap.py` | `data/processed/` |
| `question 1-4/q2/figures/q2_monthly_dispersion.png` | `code/` | `data/processed/` |
| `question 1-4/q2/figures/q2_sector_cum_returns.png` | `code/` | `data/processed/` |
| `question 1-4/q3/figures/q3_corr_heatmap.png` | `code/` | `data/processed/` |
| `question 1-4/q3/figures/q3_rolling_sector_corr.png` | `code/` | `data/processed/` |
| `question 1-4/q4/figures/q4_post10d_car_by_sector.png` | `code/` | `data/processed/` |
| `question 1-4/q4/figures/q4_volume_spike_car.png` | `code/` | `data/processed/` |
| `question 5-6/q5/figures/q5_industry_returns.png` | `code/` | `data/processed/` |
| `question 5-6/q5/figures/q5_opm_vs_ret3y_scatter.png` | `code/` | `data/processed/` |
| `question 5-6/q5/figures/q5_returns_by_gpa_tertile.png` | `code/` | `data/processed/` |
| `question 5-6/q5/figures/q5_returns_by_opm_tertile.png` | `code/` | `data/processed/` |
| `question 5-6/q6/figures/q6_pead_beat_vs_miss.png` | `code/` | `data/processed/` |
| `question 5-6/q6/figures/q6_pead_spread_gap.png` | `code/` | `data/processed/` |
| `question 8/output/chart1_asset_turnover_by_sector.png` | `question 8/question8_analysis.py` | `question 8/output/question8_results.csv` |
| `question 8/output/chart2_at_positive_vs_negative.png` | `question 8/question8_analysis.py` | `question 8/output/question8_results.csv` |
| `question 8/output/chart3_top_bottom_at_sectors.png` | `question 8/question8_analysis.py` | `question 8/output/question8_results.csv` |
| `question 8/output/chart4_at_quintile_by_sector.png` | `question 8/question8_analysis.py` | `question 8/output/question8_results.csv` |
| `question 8/output/chart5_at_vs_revenue_growth.png` | `question 8/question8_analysis.py` | `question 8/output/question8_results.csv` |
| `question 9/output/chart1_pb_by_sector.png` | `question 9/question9_analysis.py` | `question 9/output/question9_results.csv` |
| `question 9/output/chart2_pb_lt1_vs_ge1.png` | `question 9/question9_analysis.py` | `question 9/output/question9_results.csv` |
| `question 9/output/chart3_top_bottom_pb_sectors.png` | `question 9/question9_analysis.py` | `question 9/output/question9_results.csv` |
| `question 9/output/chart4_pb_quintile_by_sector.png` | `question 9/question9_analysis.py` | `question 9/output/question9_results.csv` |
| `question 9/output/chart5_pb_vs_marketcap.png` | `question 9/question9_analysis.py` | `question 9/output/question9_results.csv` |
| `question_7/figures/q7_error_boxplot_by_industry.png` | `code/` | `data/processed/` |
| `question_7/figures/q7_error_distribution_comparison.png` | `code/` | `data/processed/` |
| `question_7/figures/q7_optimism_share_by_industry.png` | `code/` | `data/processed/` |
| `question_8/figures/q8_industry_debt_vs_vol_scatter.png` | `code/` | `data/processed/` |
| `question_8/figures/q8_volatility_by_debt_third.png` | `code/` | `data/processed/` |
| `question_9/figures/q9_low_pbr_share_by_industry.png` | `code/` | `data/processed/` |
| `question_9/figures/q9_recovery_status.png` | `code/` | `data/processed/` |
| `question_9/figures/q9_returns_by_roe_sign.png` | `code/` | `data/processed/` |
| `reports/common1/common1_sector_moves.png` | `code/02_download_prices_and_common1.py / code/06_common1_market_cap.py` | `data/processed/` |
| `reports/common1/common1_sensitivity.png` | `code/02_download_prices_and_common1.py / code/06_common1_market_cap.py` | `data/processed/` |
| `reports/common1/common1_top30_newcomers.png` | `code/02_download_prices_and_common1.py / code/06_common1_market_cap.py` | `data/processed/` |
