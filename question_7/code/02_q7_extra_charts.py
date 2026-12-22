from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(".")
DATA_DIR = ROOT / "question_7" / "data"
FIG_DIR = ROOT / "question_7" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_DIR / "q7_errors_calculated.csv")
ind = pd.read_csv(DATA_DIR / "q7_industry_summary.csv")

plt.rcParams["figure.dpi"] = 180
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# Grafik 1: Soha bo'yicha optimistik xatolar ulushi (Est > Actual) vs 50%
ind_plot = ind.dropna(subset=["share_optimistic"]).sort_values("share_optimistic", ascending=True)
fig, ax = plt.subplots(figsize=(9.8, max(4.8, 0.45 * len(ind_plot) + 1.8)))
colors = ["#d95f02" if v > 0.5 else "#2b5c8f" for v in ind_plot["share_optimistic"]]
bars = ax.barh(ind_plot["industry"], ind_plot["share_optimistic"] * 100, color=colors, alpha=0.85)
ax.axvline(50.0, color="#111111", linestyle="--", linewidth=1.3, label="50% Neutral Baseline")

for bar, val, n in zip(bars, ind_plot["share_optimistic"] * 100, ind_plot["n_obs"]):
    ax.text(val + 0.8, bar.get_y() + bar.get_height() / 2, f"{val:.1f}% (n={int(n)})",
            va="center", fontsize=8)

ax.set_xlim(0, max(100, (ind_plot["share_optimistic"].max() * 100) + 14))
ax.set_xlabel("Optimistic Errors Share: Est > Actual (%)")
ax.set_title("Question 7 (Financial 3): Share of Optimistic EPS Forecasts by Industry")
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(FIG_DIR / "q7_optimism_share_by_industry.png")
plt.close(fig)

# Grafik 2: Ikkala formula taqsimoti (1% trimmed) qiyosiy gistogramma
def trim_1pct(s):
    s = pd.to_numeric(s, errors="coerce").dropna()
    if len(s) < 10:
        return s
    lo, hi = s.quantile(0.01), s.quantile(0.99)
    return s[(s >= lo) & (s <= hi)]

e_price = trim_1pct(df["e_price_scaled"])
e_abs = trim_1pct(df["e_abs_actual"])

fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))

axes[0].hist(e_price, bins=40, color="#1b9e77", alpha=0.82, edgecolor="white")
axes[0].axvline(0, color="#111111", linestyle="--", linewidth=1.2)
axes[0].axvline(e_price.median(), color="#d95f02", linestyle="-", linewidth=1.6, label=f"Median: {e_price.median():.4f}")
axes[0].set_title("Price-Scaled Error: (Est - Actual) / P_{t*-11}")
axes[0].set_xlabel("e^P_{i,q} (1% trimmed)")
axes[0].set_ylabel("Frequency")
axes[0].legend(frameon=False, fontsize=8.5)

axes[1].hist(e_abs, bins=40, color="#2b5c8f", alpha=0.82, edgecolor="white")
axes[1].axvline(0, color="#111111", linestyle="--", linewidth=1.2)
axes[1].axvline(e_abs.median(), color="#d95f02", linestyle="-", linewidth=1.6, label=f"Median: {e_abs.median():.4f}")
axes[1].set_title("Course Formula: (Est - Actual) / |Actual|")
axes[1].set_xlabel("e_{i,q} (1% trimmed)")
axes[1].legend(frameon=False, fontsize=8.5)

fig.suptitle("Question 7 (Financial 3): Distribution Comparison of Forecast Error Formulas", fontsize=12)
fig.tight_layout()
fig.savefig(FIG_DIR / "q7_error_distribution_comparison.png")
plt.close(fig)

print("TAYYOR! 2 ta yangi grafik saqlandi:", FIG_DIR)