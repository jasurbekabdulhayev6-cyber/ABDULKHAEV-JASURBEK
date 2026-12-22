# Question 4 (Common 4) — 7-Step Analysis: Volume and Price

## 1. Question
Around high-volume spikes (top 10% in a 50-day rolling window), do market-adjusted returns concentrate before the spike or continue afterward?

## 2. Prior Research
- **Gervais, S., Kaniel, R., & Mingelgrin, D. H. (2001).** *The high-volume return premium.* Journal of Finance, 56(3), 877–919.
- Documents positive subsequent excess returns following unusually high trading volume.

## 3. Definitions, Calculation Method & Formulas
- Volume spike: $V_{i,t} > Q_{0.90}(V_{i, t-49..t})$.
- Market-adjusted CAR: $	ext{CAR}_{[a,b]} = \sum_{	au=a}^{b} (r_{i,	au} - r_{	ext{IXIC},	au})$.

## 4. Data & Cleaning
- Total detected volume-spike events across 11 sector ETFs: **835**.

## 5. Results
- **5-day:** Pre = +0.262%, Post = +0.015%
- **10-day:** Pre = +0.650%, Post = +0.267%
- **20-day:** Pre = +0.584%, Post = +0.914%

## 6. Comparison with Prior Research
- Compares whether volume spikes lead returns (Gervais et al., 2001 high-volume return premium) or lag prior price moves.

## 7. Sensitivity & Limitations
- Uses 11 liquid Sector ETFs as clean proxies; individual small-cap NASDAQ stocks typically exhibit stronger volume premiums.