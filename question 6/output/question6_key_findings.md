# Question 6 (Healthcare) — Key Findings (Real Metrics Only)

- **Scope:** NASDAQ Healthcare sector (`question6_healthcare_real_only.csv`), no `OperatingMargins * MarketCap` proxy.
- **Sample & completeness:** 881 Healthcare companies in source; 880 analyzed with Operating Income (1 missing, 0.11%).
- **Profitability split:**
  - Operating-profitable (`Operating Income > 0`): 148 companies (16.8%)
  - Operating-unprofitable (`Operating Income <= 0`): 732 companies (83.2%)
  - Net-income-profitable: 16.0%
- **Central tendency & dispersion:**
  - Average Operating Income: +$16,019,720 (pulled up by large-cap pharma)
  - Median Operating Income: -$26,226,258 (reflects widespread pre-revenue/loss-making biotech firms)
  - Average Net Income: -$13,997,506
  - Average Operating Margin: -66.41 | Average Net Margin: -70.20
- **Data limitation:** EPS is missing in `nasdaq_annual_financials.csv`, so direct EPS-based estimate errors cannot be computed.
- **Documentation note:** Keep the report label explicitly aligned with real Operating Income / Net Income / Operating Revenue analysis (avoid mixing Piotroski share-count wording into the summary).
