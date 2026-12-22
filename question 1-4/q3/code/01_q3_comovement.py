from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

ROOT = Path(".")
OUT = ROOT / "question 1-4" / "q3"
DATA, FIG = OUT / "data", OUT / "figures"
DATA.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

ETFS = ["XLK", "XLV", "XLF", "XLY", "XLP", "XLI", "XLE", "XLU", "XLRE", "XLB", "XLC", "^IXIC"]
px = yf.download(ETFS, start="2023-12-01", end="2026-12-01", auto_adjust=True, progress=False)["Close"].dropna()
ret = px.pct_change().dropna()
mkt = ret["^IXIC"]
sec_ret = ret.drop(columns=["^IXIC"])

corr_full = sec_ret.corr()
q90 = mkt.abs().quantile(0.90)
sharp = mkt.abs() >= q90
calm = ~sharp

mean_corr_calm = float(sec_ret[calm].corr().values[np.triu_indices(11, 1)].mean())
mean_corr_sharp = float(sec_ret[sharp].corr().values[np.triu_indices(11, 1)].mean())

# Forbes & Rigobon (2002) volatility-adjusted correlation
delta = (mkt[sharp].var() / mkt[calm].var()) - 1.0
fr_adj = mean_corr_sharp / np.sqrt(1.0 + delta * (1.0 - mean_corr_sharp**2))

# 60-day rolling average pairwise correlation
roll_vals = []
roll_dates = []
for i in range(60, len(sec_ret)):
    cmat = sec_ret.iloc[i-60:i].corr().values
    roll_vals.append(float(cmat[np.triu_indices(11, 1)].mean()))
    roll_dates.append(sec_ret.index[i])

corr_full.to_csv(DATA / "q3_pairwise_corr.csv", encoding="utf-8-sig")
pd.DataFrame({"date": roll_dates, "rolling_60d_avg_corr": roll_vals}).to_csv(DATA / "q3_rolling_corr.csv", index=False, encoding="utf-8-sig")

plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

fig, ax = plt.subplots(figsize=(9.5, 4.4))
ax.plot(roll_dates, roll_vals, color="#1b9e77", label="60-day avg pairwise corr")
ax.axhline(mean_corr_calm, color="#2b5c8f", linestyle="--", label=f"Calm days ({mean_corr_calm:.3f})")
ax.axhline(mean_corr_sharp, color="#d95f02", linestyle="--", label=f"Sharp days raw ({mean_corr_sharp:.3f})")
ax.axhline(fr_adj, color="#7570b3", linestyle=":", label=f"Forbes-Rigobon adj ({fr_adj:.3f})")
ax.set_ylabel("Average Correlation")
ax.set_title("Common 3 (Q3): Sector Co-movement & Volatility-Adjusted Comparison")
ax.legend(frameon=False, fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig(FIG / "q3_rolling_sector_corr.png")
plt.close(fig)

md = [
    "# Question 3 (Common 3) — 7-Step Analysis: Do Sectors Move Together?",
    "",
    "## 1. Question",
    "How strongly do sectors co-move on average, and does correlation truly increase on sharp market days after adjusting for volatility?",
    "",
    "## 2. Prior Research",
    "- **Forbes, K. J., & Rigobon, R. (2002).** *No contagion, only interdependence.* Journal of Finance, 57(5), 2223–2261.",
    "- Demonstrates that raw correlations rise mechanically during high-volatility episodes.",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- Sharp days: top 10% of $|R_{m,t}|$ using Nasdaq Composite (`^IXIC`).",
    "- Volatility-adjusted correlation: $\rho^* = \rho / \sqrt{1 + \delta(1-\rho^2)}$, where $\delta = \text{Var}(R_m|\text{sharp})/\text{Var}(R_m|\text{calm}) - 1$.",
    "",
    "## 4. Data & Cleaning",
    f"- Daily aligned returns: **{len(sec_ret)}** trading days across 11 sector ETFs + `^IXIC`.",
    "",
    "## 5. Results",
    f"- **Calm-day avg pairwise corr:** {mean_corr_calm:.4f}",
    f"- **Sharp-day raw avg corr:** {mean_corr_sharp:.4f}",
    f"- **Forbes-Rigobon adjusted sharp-day corr:** {fr_adj:.4f}",
    "",
    "## 6. Comparison with Prior Research",
    "- Comparing raw vs. adjusted correlations tests whether sharp-day spikes reflect true contagion or simply higher market variance.",
    "",
    "## 7. Sensitivity & Limitations",
    "- Uses 11 liquid Sector ETF proxies and a fixed 60-day rolling window.",
]
(OUT / "summary.md").write_text("\n".join(md), encoding="utf-8")
print("Q3 TAYYOR!")
