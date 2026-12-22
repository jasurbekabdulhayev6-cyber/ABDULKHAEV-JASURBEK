from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(".")
PROC_DIR = BASE_DIR / "data" / "processed"
OUT_DIR = BASE_DIR / "reports" / "common1"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sens = pd.read_csv(PROC_DIR / "common1_sensitivity.csv")
sectors = pd.read_csv(PROC_DIR / "common1_sector_moves.csv")
newcomers = pd.read_csv(PROC_DIR / "common1_top30_newcomers.csv")

# 1. Clean Sector Moves (drop Unknown / NaN) and save
sectors = sectors[
    sectors["Sector"].notna() & (sectors["Sector"].astype(str).str.strip().str.lower() != "unknown")
].copy()
sectors.to_csv(PROC_DIR / "common1_sector_moves.csv", index=False)
sectors_plot = sectors.sort_values("mean_abs_rank_change", ascending=True)

# 2. Clean Top-30 Newcomers full names and save
name_col = "LongName" if "LongName" in newcomers.columns else "ShortName"
newcomers["Company"] = (
    newcomers[name_col]
    .astype(str)
    .replace({"ASML Holding N.V. - New York Re": "ASML Holding N.V."})
)
newcomers[name_col] = newcomers["Company"]
newcomers.to_csv(PROC_DIR / "common1_top30_newcomers.csv", index=False)

plt.rcParams["figure.dpi"] = 180
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# 3. Chart A: Sensitivity Summary (auto-detect column names)
spec_col = "spec" if "spec" in sens.columns else sens.columns[0]
ret_col = next((c for c in ["retained", "n_retained", "count"] if c in sens.columns), None)
p025_col = next((c for c in ["perm_p025", "p025", "ci_low"] if c in sens.columns), None)
p975_col = next((c for c in ["perm_p975", "p975", "ci_high"] if c in sens.columns), None)

if ret_col is not None:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    y_pos = list(range(len(sens)))
    vals = sens[ret_col].astype(float)
    ax.barh(y_pos, vals, color="#2b5c8f", alpha=0.85, label="Retained")

    if p025_col is not None and p975_col is not None:
        err_low = (vals - sens[p025_col].astype(float)).clip(lower=0)
        err_high = (sens[p975_col].astype(float) - vals).clip(lower=0)
        ax.errorbar(
            vals,
            y_pos,
            xerr=[err_low, err_high],
            fmt="o",
            color="#111111",
            ecolor="#d95f02",
            elinewidth=2,
            capsize=4,
            label="Perm p025-p975",
        )
    ax.set_yticks(y_pos)
    ax.set_yticklabels(sens[spec_col].astype(str))
    ax.set_xlabel("Number of retained stocks")
    ax.set_title("Common 1: Sensitivity Summary")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "common1_sensitivity.png")
    plt.close(fig)

# 4. Chart B: Sector Moves
fig, ax = plt.subplots(figsize=(9.5, 5.2))
ax.barh(sectors_plot["Sector"].astype(str), sectors_plot["mean_abs_rank_change"], color="#1f77b4")
ax.set_xlabel("Mean Absolute Rank Change")
ax.set_title("Common 1: Sector Moves (Excluding Unknown)")
fig.tight_layout()
fig.savefig(OUT_DIR / "common1_sector_moves.png")
plt.close(fig)

# 5. Chart C: Top-30 Newcomers rank shift
nc_plot = newcomers.sort_values("rank_end", ascending=False).copy()
fig, ax = plt.subplots(figsize=(10.5, 9.5))
y_nc = list(range(len(nc_plot)))

ax.hlines(y_nc, nc_plot["rank_end"], nc_plot["rank_start"], color="#888888", linewidth=1.8)
ax.scatter(nc_plot["rank_start"], y_nc, color="#d95f02", s=36, label="Start rank", zorder=3)
ax.scatter(nc_plot["rank_end"], y_nc, color="#1b9e77", s=36, label="End rank", zorder=3)

labels = [f"{r['Ticker']} - {r['Company']}" for _, r in nc_plot.iterrows()]
ax.set_yticks(y_nc)
ax.set_yticklabels(labels, fontsize=8.5)
ax.set_xlabel("Market-Cap Rank")
ax.set_title("Common 1: Top-30 Newcomers Rank Movement")
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(OUT_DIR / "common1_top30_newcomers.png")
plt.close(fig)

# 6. Summary markdown
md_lines = [
    "# Common 1 Summary",
    "",
    "- **Sensitivity specs:** " + ", ".join(sens[spec_col].astype(str)),
    f"- **Top sector move (excl. Unknown):** {sectors_plot.iloc[-1]['Sector']} ({sectors_plot.iloc[-1]['mean_abs_rank_change']:.2f})",
    f"- **Lowest sector move (excl. Unknown):** {sectors_plot.iloc[0]['Sector']} ({sectors_plot.iloc[0]['mean_abs_rank_change']:.2f})",
    "- **Files:** common1_sensitivity.png, common1_sector_moves.png, common1_top30_newcomers.png",
]
(OUT_DIR / "summary.md").write_text("\n".join(md_lines), encoding="utf-8")
print("DONE:", OUT_DIR)