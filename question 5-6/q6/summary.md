# Question 6 (Financial 2) — 7-Step Analysis: Reaction Time After Earnings

## 1. Question
How quickly do NASDAQ Health Care stock prices absorb earnings surprises (`Beat` vs. `Miss`), and does post-earnings announcement drift (`PEAD`) persist after day 0?

## 2. Prior Research
- **Bernard, V. L., & Thomas, J. K. (1989).** *Post-earnings-announcement drift: Delayed price response or risk premium?* Journal of Accounting Research, 27, 1–36.

## 3. Definitions, Calculation Method & Formulas
- Abnormal return: $`AR_{i,\tau} = r_{i,\tau} - r_{\mathrm{XLV},\tau}`$.
- Cumulative abnormal return:

$$
\mathrm{CAR}_{i}[a,b] = \sum_{\tau=a}^{b} AR_{i,\tau}
$$

- Surprise spread:

$$
g(\tau) = \overline{\mathrm{CAR}}_{\mathrm{Beat}}(\tau) - \overline{\mathrm{CAR}}_{\mathrm{Miss}}(\tau)
$$



## 4. Data & Cleaning
- Total earnings events analyzed (days `[-5, +20]`): **1655** (sourced from `question_7/data/eps_errors.csv` + `yfinance` prices).

## 5. Results
- Charts: `figures/q6_pead_beat_vs_miss.png`, `figures/q6_pead_spread_gap.png`.
- Event panel: `data/q6_pead_event_cars.csv`.

## 6. Comparison with Prior Research
- Tests whether the Bernard & Thomas (1989) delayed price response appears in Health Care Beat-minus-Miss spreads.

## 7. Sensitivity & Limitations
- Uses `yfinance` earnings dates and `XLV` as benchmark; 8-K Item 2.02 intraday timing and micro-cap delistings are not included.