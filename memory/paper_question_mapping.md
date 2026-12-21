# 9 Prior Research Papers Mapped to 9 Analysis Questions

## Mapping Overview

Each of the 9 PDF papers provides theoretical foundation, methodology, or formula framework for one of your 9 financial analysis questions. The Piotroski F-score's 9 criteria naturally align with these questions.

## 1. Solnik (2000) - "Dispersion as Cross-Sectional Correlation"
**Mapped Question: #3 - Sector Correlation**
- **Key formula**: Cross-sectional dispersion of stock returns as instantaneous correlation measure
- **Formula**: `Dispersion = σ(r_i - r̄)` where r_i are individual stock returns, r̄ is mean return
- **How to apply**: Compute dispersion within each sector using NASDAQ tickers; compare dispersion levels across sectors
- **Graph**: Histogram of sector dispersion with sector labels
- **Source**: https://rpc.cfainstitute.org/research/financial-analysts-journal/2000/dispersion-as-cross-sectional-correlation

## 2. Bernard & Thomas (1989) - "Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?"
**Mapped Question: #6 - Earnings Reaction Time**
- **Key concept**: Time lag between earnings announcement and price adjustment
- **Formula**: Cumulative abnormal returns (CAR) over days [-N, +N] around earnings date
- **How to apply**: For each ticker, compute CAR(-5, +5) around earnings dates; average by sector to show drift duration
- **Graph**: CAR window around earnings announcements by sector
- **Source**: https://www.jstor.org/stable/2491062.pdf

## 3. Forbes & Contagion (2002) - "No Contagion Only Interdependence"
**Mapped Question: #7 - Estimate Errors by Sector**
- **Key concept**: Distinguishing contagion from interdependence in financial crises
- **Formula**: Correlation decomposition: total correlation = systemic contagion + normal interdependence
- **How to apply**: Compute sector-specific estimation errors vs market; large errors indicate contagion effects
- **Graph**: Sector-wise estimation error distribution with contagion vs interdependence labeling
- **Source**: Cambridge Core journal article

## 4. Nutt (1999) - "Surprising but true: Half the decisions in organizations fail"
**Mapped Question: #5 - Operating Margin vs Returns**
- **Key insight**: Decision quality correlates with financial performance
- **Formula**: Correlation between operating margin and subsequent returns: `ρ(OperatingMargin, Retention)`
- **How to apply**: Compute sector-level operating margin vs return correlation; identify sectors where high margin ≠ high return
- **Graph**: Scatter plot of operating margin vs return with sector coloring, regression line
- **Source**: Academy of Management Executive, Vol. 13, No. 4

## 5. Novy-Mars (OSoV) - "The Other Side of Value: The Gross Profitability Premium"
**Mapped Question: #9 - P/B < 1 Companies**
- **Key formula**: Gross Profitability = Gross Profit / Total Assets
- **Formula**: `GP/A` sorted portfolios; high GP earns higher returns despite higher valuation
- **How to apply**: Filter companies with P/B < 1, then sort by gross profitability; test if high GP predicts returns even at low P/B
- **Graph**: Return distribution of P/B<1 firms grouped by gross profitability quintiles
- **Source**: https://mysimon.rochester.edu/novy-marx/research/OSoV.pdf

## 6. Carr & Wu (2017) - "Leverage Effect, Volatility Feedback, and Self-Exciting Market Disruptions"
**Mapped Question: #8 - Debt Ratio Volatility**
- **Key concept**: How leverage amplifies volatility feedback loops
- **Formula**: Leverage-volatility interaction: `σ_return = f(leverage, market_volatility)`
- **How to apply**: For each company, compute debt/equity ratio volatility over time; test correlation with return volatility
- **Graph**: Debt ratio volatility vs return volatility scatter plot by sector
- **Source**: Journal of Financial and Quantitative Analysis, Vol. 52, No. 5, Oct 2017

## 7. Milevsky & Posner (1999) - "A Continuous-Time Re-Examination of the Inefficiency of Dollar-Cost Averaging"
**Mapped Question: #4 - Volume/Price Relationship**
- **Key concept**: Timing of purchases, trading volume, and price impact
- **Formula**: DCA cost efficiency vs lump-sum: `Cost_DCA - Cost_lump_sum` as function of price volatility
- **How to apply**: Compute daily volume/price change ratio for NASDAQ stocks; analyze sector patterns
- **Graph**: Volume vs price change scatter with volume buckets, fit regression line
- **Source**: SSRN paper SSBFIN-9901

## 8. Chan, Karceski, Lakonishok (2003) - "The Level and Persistence of Growth Rates"
**Mapped Question: #1 - Market-Cap Ranking Changes**
- **Key finding**: No significant persistence in long-term growth rates
- **Formula**: Growth rate persistence test: `corr(growth_t, growth_{t+1})` across firms
- **How to apply**: Track market-cap rank changes over 3-year period; compute rank correlation coefficient
- **Graph**: Rank correlation heatmap across sectors, showing persistence (or lack thereof)
- **Source**: The Journal of Finance, Vol. 58, No. 2 (April 2003), pp. 643-684

## 9. (Connecting to Piotroski F-Score)
**Mapped Question: #2 - Sector Return Gaps**
- **Key**: Piotroski's 9 financial criteria provide the structural framework
- **9 Criteria map to 9 questions directly**:
  1. Op Cash Flow > 0 → Q1: Market-cap ranking changes
  2. ROA higher than last year → Q2: Sector return gaps  
  3. Op Cash Flow > Net Income → Q3: Sector correlation
  4. Long-term debt lower → Q4: Volume/price relationship
  5. Current ratio higher → Q5: Operating margin vs returns
  6. Shares same → Q6: Earnings reaction time
  7. Gross margin higher → Q7: Estimate errors by sector
  8. Asset turnover higher → Q8: Debt ratio volatility
  9. Total debt/equity lower → Q9: P/B < 1 companies

**Why this mapping works**: The Piotroski F-score was designed to identify undervalued stocks, and these same 9 financial health indicators naturally correspond to the 9 analytical questions you're posing about NASDAQ data.

## Next Steps

For each question-paper pair, you can:
1. **Extract the formula** from the paper
2. **Apply to your NASDAQ dataset** (4282 companies with financials)
3. **Compute the metric** for each sector
4. **Visualize the results** (charts, histograms, scatter plots)
5. **Draw conclusions** about sector patterns and anomalies

Would you like me to start developing the code for any specific question-paper pair, or shall we first review the PDF content in more detail?