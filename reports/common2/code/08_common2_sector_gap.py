from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(".")
OUT_DIR = ROOT / "reports" / "common2"
(OUT_DIR / "code").mkdir(parents=True, exist_ok=True)
(OUT_DIR / "data").mkdir(parents=True, exist_ok=True)

# Expected input: data/processed/common2_sector_monthly.csv
# Columns: month, sector, ret_m, cum_ret (optional), cap_share (optional)
src = ROOT / "data" / "processed" / "common2_sector_monthly.csv"
if not src.exists():
    raise FileNotFoundError(f"Missing {src}. Generate Common 2 sector returns first.")

df = pd.read_csv(src)
df = df[df["sector"].notna() & (df["sector"].astype(str).str.strip().str.lower() != "unknown")].copy()
df["month_idx"] = pd.factorize(df["month"])[0]

# Monthly cross-sector dispersion D_m
disp = (
    df.groupby(["month", "month_idx"])["ret_m"]
    .agg(disp=lambda x: float(np.sqrt(np.mean((x - x.mean()) ** 2))), mean_ret="mean")
    .reset_index()
    .sort_values("month_idx")
)

# OLS trend (descriptive; use Newey-West HAC in statsmodels for formal t-stat)
b, a = np.polyfit(disp["month_idx"], disp["disp"], 1)
disp["trend"] = a + b * disp["month_idx"]

# Final gap shares c_s
if "cum_ret" not in df.columns:
    df["cum_ret"] = df.groupby("sector")["ret_m"].transform(lambda s: (1.0 + s).prod() - 1.0)
final_cr = df.sort_values("month_idx").groupby("sector")["cum_ret"].last()
denom = float(((final_cr - final_cr.mean()) ** 2).sum())
shares = (((final_cr - final_cr.mean()) ** 2) / denom if denom > 0 else final_cr * 0.0).sort_values(ascending=False)

# Save cleaned copies inside reports/common2/data
df.to_csv(OUT_DIR / "data" / "common2_sector_monthly_clean.csv", index=False)
disp.to_csv(OUT_DIR / "data" / "common2_dispersion.csv", index=False)
shares.rename("gap_share").to_csv(OUT_DIR / "data" / "common2_gap_shares.csv")

plt.rcParams["figure.dpi"] = 180
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# Chart 1: Cumulative sector returns (top 3 & bottom 3 highlighted)
piv = df.pivot(index="month_idx", columns="sector", values="cum_ret").sort_index()
top3 = set(final_cr.nlargest(3).index)
bot3 = set(final_cr.nsmallest(3).index)

fig, ax = plt.subplots(figsize=(10, 5.2))
for col in piv.columns:
    if col in top3:
        ax.plot(piv.index, piv[col], linewidth=2.2, label=f"Top: {col}")
    elif col in bot3:
        ax.plot(piv.index, piv[col], linewidth=2.0, linestyle="--", label=f"Bot: {col}")
    else:
        ax.plot(piv.index, piv[col], color="#bbbbbb", linewidth=1.0, alpha=0.8)
ax.set_xlabel("Month index")
ax.set_ylabel("Cumulative return")
ax.set_title("Common 2: Cumulative Sector Returns (Top 3 & Bottom 3)")
ax.legend(frameon=False, fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig(OUT_DIR / "common2_cumulative_returns.png")
plt.close(fig)

# Chart 2: Dispersion + trend
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(disp["month_idx"], disp["disp"], marker="o", markersize=3.5, label="Dispersion (D_m)")
ax.plot(disp["month_idx"], disp["trend"], linewidth=2.0, label=f"Trend (slope={b:.5f})")
ax.set_xlabel("Month index")
ax.set_ylabel("Cross-sector dispersion")
ax.set_title("Common 2: Monthly Cross-Sector Dispersion & Trend")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT_DIR / "common2_dispersion_trend.png")
plt.close(fig)

md = [
    "# Common 2 Summary",
    "",
    f"- **Dispersion trend slope (b):** {b:.5f} (36-month sample; weak power)",
    "- **Top gap-share sectors:** " + ", ".join(f"{k} ({v:.1%})" for k, v in shares.head(3).items()),
    "- **Files:** common2_cumulative_returns.png, common2_dispersion_trend.png",
]
(OUT_DIR / "summary.md").write_text("\n".join(md), encoding="utf-8")
print("DONE:", OUT_DIR)