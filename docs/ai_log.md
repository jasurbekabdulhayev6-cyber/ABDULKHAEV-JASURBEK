# AI Use Log

| Question | What I asked AI | What I used from the answer | What I checked myself |
| --- | --- | --- | --- |
| Common 1 (Q1) | Prior studies and persistence metrics for market-cap ranks | Chan, Karceski & Lakonishok (2003) framework and permutation baseline code | Verified Top-30 start vs. end company ranks and 1,000-shuffle baseline in `q1_top30_company_comparison.csv` |
| Common 2 (Q2) | Sector return dispersion formula and plotting | Solnik & Roulet (2000) framing and monthly dispersion code | Checked sector weights and cumulative return gaps directly from `question 1-4/q2/` CSV outputs |
| Common 3 (Q3) | Forbes–Rigobon adjustment for correlation on high-volatility days | Formula skeleton and rolling correlation script | Confirmed adjustment formula and checked rolling correlation spikes against market returns |
| Common 4 (Q4) | Volume-surge event study code (`k`, `c` thresholds) | Event-study script structure and post-spike CAR plots | Verified event counts and post-spike return windows in `question 1-4/q4/` |
| Financial 1 (Q5) | Operating margin and gross profitability (`GPA`) test | Novy-Marx (2013) reference and tertile grouping code | Checked winsorized 3-year returns and scatter/industry charts in `question 5-6/q5/` |
| Financial 2 (Q6) | Post-earnings announcement drift (`PEAD`) event window | Bernard & Thomas (1989) framing and CAR calculation script | Verified Beat vs. Miss counts and XLV benchmark alignment in `question 5-6/q6/` |
| Financial 3 (Q7) | Price-scaled EPS forecast error formula | Easterwood & Nutt (1999) framing and binomial test | Checked raw vs. 1%-trimmed medians and GitHub LaTeX rendering in `question_7/` |
| Financial 4 (Q8) | Debt ratio and volatility on sharp-decline vs. ordinary days | Leverage/volatility comparison script | Verified firm counts and volatility ratios in `question_8/` |
| Financial 5 (Q9) | Low-PBR cohort recovery and ROE split | Piotroski (2000) framing and PBR/ROE summary table | Checked initial vs. ending PBR counts and industry clustering in `question_9/` |