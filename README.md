# ABDULKHAEV-JASURBEK

Final project for statistical consultation on NASDAQ common stocks and the Health Care sector (XLV).

- Final Report: [report/STATISTICAL CONSULTING FINAL REPORT.md](report/STATISTICAL%20CONSULTING%20FINAL%20REPORT.md)
- AI Use Log: [docs/ai_log.md](docs/ai_log.md)

## One-Sentence Conclusions (Questions 1-9)
1. Common 1: Retained 24 of 30 firms (6 newcomers, 6 dropouts) with mean rank move 14.18 vs. 33.05 shuffle baseline (p = 0.0000).
2. Common 2: Cumulative sector returns ranged from Technology (+177.1%) to Industrials (+9.0%).
3. Common 3: Rolling correlations rose on sharp-decline days; Forbes-Rigobon adjustment separates volatility inflation from co-movement.
4. Common 4: Post-surge returns across h = 5, 10, 20 depend on (k, c) thresholds and cooldown rules.
5. Financial 1: 3-year Health Care returns rose from Low OPM (+0.1%, n=294) to Mid OPM (+45.7%, n=420) and High OPM (+109.8%, n=166).
6. Financial 2: Evaluated 1,655 earnings events over [-5, +20] trading days relative to XLV.
7. Financial 3: Raw e_price_scaled mean was -0.13080 (median -0.00077), 1%-trimmed mean -0.00089.
8. Financial 4: Leverage and volatility showed Spearman rho = -0.0703 (p = 0.0539).
9. Financial 5: Low-PBR Health Care cohorts split by ROE separate recoveries (PBR >= 1) from persistent low-PBR and delisted firms.

## How to Run
1. pip install -r requirements.txt
2. Set raw data path via environment variable (not hardcoded).
3. Run scripts in code/ in numerical order.
