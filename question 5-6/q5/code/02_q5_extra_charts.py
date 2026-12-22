from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT = Path("question 5-6/q5")
DATA, FIG = OUT / "data", OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA / "q5_hc_raw.csv")
v = df.dropna(subset=["opm", "ret_3y"]).copy()
# Winzorize extreme outliers for clean visualization
v["opm_w"] = v["opm"].clip(v["opm"].quantile(0.02), v["opm"].quantile(0.98))
v["ret_w"] = v["ret_3y"].clip(v["ret_3y"].quantile(0.02), v["ret_3y"].quantile(0.98))

plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# Grafik 1: OPM vs 3Y Return Scatter + Trend line
fig, ax = plt.subplots(figsize=(8.6, 5.0))
ax.scatter(v["opm_w"] * 100, v["ret_w"] * 100, alpha=0.5, s=24, color="#2b5c8f", edgecolor="none")
slope, intercept = np.polyfit(v["opm_w"] * 100, v["ret_w"] * 100, 1)
xs = np.linspace(v["opm_w"].min() * 100, v["opm_w"].max() * 100, 100)
ax.plot(xs, intercept + slope * xs, color="#d95f02", linewidth=2.0, label=f"Trend (slope={slope:.3f})")
ax.axhline(0, color="#111111", linestyle="--", linewidth=0.9, alpha=0.7)
ax.axvline(0, color="#111111", linestyle="--", linewidth=0.9, alpha=0.7)
ax.set_xlabel("Operating Margin, winsorized (%)")
ax.set_ylabel("3-Year Stock Return, winsorized (%)")
ax.set_title(f"Financial 1 (Q5): Operating Margin vs. 3-Year Return (n={len(v)})")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG / "q5_opm_vs_ret3y_scatter.png")
plt.close(fig)

# Grafik 2: Health Care sub-industry bo'yicha median 3Y Return
if "industry" in v.columns:
    ind = v.groupby("industry", as_index=False).agg(
        n=("ticker", "count"),
        med_ret=("ret_w", "median"),
        med_opm=("opm_w", "median"),
    )
    ind = ind[ind["n"] >= 5].sort_values("med_ret", ascending=True).tail(12)
    if not ind.empty:
        fig, ax = plt.subplots(figsize=(9.2, max(4.5, 0.42 * len(ind) + 1.4)))
        colors = ["#1b9e77" if x >= 0 else "#d95f02" for x in ind["med_ret"]]
        ax.barh(ind["industry"], ind["med_ret"] * 100, color=colors, alpha=0.88)
        ax.axvline(0, color="#111111", linestyle="--", linewidth=1.0)
        for i, (_, r) in enumerate(ind.iterrows()):
            val = r["med_ret"] * 100
            ax.text(val + (1.0 if val >= 0 else -1.0), i, f"n={int(r['n'])}",
                    va="center", ha=("left" if val >= 0 else "right"), fontsize=8)
        ax.set_xlabel("Median 3-Year Return, winsorized (%)")
        ax.set_title("Financial 1 (Q5): 3-Year Return by Health Care Industry (n >= 5)")
        fig.tight_layout()
        fig.savefig(FIG / "q5_industry_returns.png")
        plt.close(fig)

print("Q5 qo'shimcha grafiklar tayyor!")