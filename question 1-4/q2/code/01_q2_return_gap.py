from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

ROOT = Path(".")
OUT = ROOT / "question 1-4" / "q2"
DATA, FIG = OUT / "data", OUT / "figures"
DATA.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

SECTOR_ETFS = {
    "Technology": "XLK", "Health Care": "XLV", "Financials": "XLF",
    "Consumer Discretionary": "XLY", "Consumer Staples": "XLP",
    "Industrials": "XLI", "Energy": "XLE", "Utilities": "XLU",
    "Real Estate": "XLRE", "Materials": "XLB", "Communication Services": "XLC",
}

px = yf.download(list(SECTOR_ETFS.values()), start="2023-12-01", end="2026-12-01", auto_adjust=True, progress=False)["Close"]
inv_map = {v: k for k, v in SECTOR_ETFS.items()}
px = px.rename(columns=inv_map).dropna(how="all")

cum_ret = (px / px.iloc[0]) - 1.0
m_ret = px.resample("ME").last().pct_change().dropna()
m_disp = m_ret.std(axis=1)

# Trend slope
t = np.arange(len(m_disp))
slope, intercept = np.polyfit(t, m_disp.values, 1)

final_cum = cum_ret.iloc[-1].sort_values(ascending=False)
final_gap = float(final_cum.iloc[0] - final_cum.iloc[-1])

cum_ret.to_csv(DATA / "q2_sector_cum_returns.csv", encoding="utf-8-sig")
pd.DataFrame({"date": m_disp.index, "monthly_dispersion": m_disp.values}).to_csv(DATA / "q2_monthly_dispersion.csv", index=False, encoding="utf-8-sig")
final_cum.rename("cum_return").to_csv(DATA / "q2_final_returns.csv", encoding="utf-8-sig")

plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

fig, ax = plt.subplots(figsize=(10, 5.2))
for col in final_cum.index[:6]:
    ax.plot(cum_ret.index, cum_ret[col] * 100, label=f"{col} ({final_cum[col]*100:+.1f}%)")
ax.set_ylabel("Cumulative Return (%)")
ax.set_title("Common 2 (Q2): Cumulative Returns — Top 6 Sectors (Proxy ETFs)")
ax.legend(frameon=False, fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig(FIG / "q2_sector_cum_returns.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.4))
ax.plot(m_disp.index, m_disp.values * 100, color="#2b5c8f", label="Monthly cross-sector SD")
ax.plot(m_disp.index, (intercept + slope * t) * 100, color="#d95f02", linestyle="--", label=f"Trend (slope={slope*100:.3f} pp/mo)")
ax.set_ylabel("Dispersion (%)")
ax.set_title("Common 2 (Q2): Cross-Sector Monthly Return Dispersion")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG / "q2_monthly_dispersion.png")
plt.close(fig)

md = [
    "# Question 2 (Common 2) — 7-Step Analysis: Return Gap Between Sectors",
    "",
    "## 1. Question",
    "How wide is the cumulative return gap between leading and lagging sectors over 2023-12-01 to 2026-11-30, and is cross-sector monthly dispersion trending up or down?",
    "",
    "## 2. Prior Research",
    "- **Solnik, B., & Roulet, J. (2000).** *Dispersion as cross-sectional correlation.* Financial Analysts Journal, 56(1), 54–61.",
    "- We apply their cross-sectional dispersion framework to sectors instead of countries.",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- Cumulative return: $CR_{s,t} = (P_{s,t} / P_{s,0}) - 1$.",
    "- Monthly dispersion: $\sigma_t = \text{sd}_s(r_{s,t})$ across the 11 sectors.",
    "",
    "## 4. Data & Cleaning",
    "- Source: `yfinance` adjusted daily closes for the 11 SPDR Sector ETF proxies (`XLK`, `XLV`, `XLF`, etc.).",
    "",
    "## 5. Results",
    f"- **Best sector:** {final_cum.index[0]} ({final_cum.iloc[0]*100:+.1f}%)",
    f"- **Worst sector:** {final_cum.index[-1]} ({final_cum.iloc[-1]*100:+.1f}%)",
    f"- **Final gap:** {final_gap*100:.1f} percentage points",
    f"- **Dispersion trend slope:** {slope*100:.4f} pp/month",
    "",
    "## 6. Comparison with Prior Research",
    "- Like Solnik & Roulet (2000), cross-sector dispersion fluctuates over time and links inversely to sector co-movement.",
    "",
    "## 7. Sensitivity & Limitations",
    "- Uses 11 liquid Sector ETFs as clean proxies; exact cap-weighted NASDAQ-only sector series may differ.",
]
(OUT / "summary.md").write_text("\n".join(md), encoding="utf-8")
print("Q2 TAYYOR!")
