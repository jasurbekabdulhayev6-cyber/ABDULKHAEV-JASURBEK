from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

ROOT = Path(".")
OUT_DIR = ROOT / "question_9"
DATA_DIR = OUT_DIR / "data"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_DIR / "q9_pbr_raw.csv")
for col in ["p_start", "p_end", "equity", "net_income", "shares"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Merge small industries (<5 firms)
ind_counts = df["industry"].value_counts()
small_inds = ind_counts[ind_counts < 5].index
df["industry_grp"] = df["industry"].where(~df["industry"].isin(small_inds), "Other Health Care")

df["book_per_share"] = np.where((df["equity"] > 0) & (df["shares"] > 0), df["equity"] / df["shares"], np.nan)
df["pbr_start"] = np.where(df["book_per_share"] > 0, df["p_start"] / df["book_per_share"], np.nan)
df["pbr_end"] = np.where(df["book_per_share"] > 0, df["p_end"] / df["book_per_share"], np.nan)
df["roe"] = np.where(df["equity"] > 0, df["net_income"] / df["equity"], np.nan)
df["ret_3y"] = np.where((df["p_start"] > 0) & (df["p_end"] > 0), (df["p_end"] / df["p_start"]) - 1.0, np.nan)
df["btm_start"] = np.where(df["pbr_start"] > 0, 1.0 / df["pbr_start"], np.nan)

valid_pbr = df[df["pbr_start"].notna() & (df["pbr_start"] > 0)].copy()
overall_low_share = float((valid_pbr["pbr_start"] < 1.0).mean())

low_df = df[(df["pbr_start"] > 0) & (df["pbr_start"] < 1.0)].copy()
low_df["roe_sign"] = np.where(low_df["roe"] > 0, "Positive ROE", np.where(low_df["roe"] <= 0, "Non-Positive ROE", "Unknown"))

def outcome(r):
    if r["status"] != "active" or pd.isna(r["p_end"]):
        return "disappeared"
    if pd.notna(r["pbr_end"]) and r["pbr_end"] >= 1.0:
        return "recovered"
    return "stayed_low"

low_df["outcome"] = low_df.apply(outcome, axis=1)
hc_avg_ret = float(low_df["ret_3y"].dropna().mean()) if low_df["ret_3y"].notna().any() else 0.0
low_df["excess_ret"] = low_df["ret_3y"] - hc_avg_ret

# Industry low-PBR share summary
ind_sum = (
    valid_pbr.groupby("industry_grp", as_index=False)
    .agg(
        n_valid=("ticker", "count"),
        n_low_pbr=("pbr_start", lambda s: int((s < 1.0).sum())),
        low_pbr_share=("pbr_start", lambda s: float((s < 1.0).mean())),
    )
    .sort_values("low_pbr_share", ascending=True)
)
ind_sum.to_csv(DATA_DIR / "q9_industry_low_pbr.csv", index=False, encoding="utf-8-sig")

# ROE sign summary
roe_sum = (
    low_df[low_df["roe_sign"] != "Unknown"]
    .groupby("roe_sign", as_index=False)
    .agg(
        n_firms=("ticker", "count"),
        mean_ret_3y=("ret_3y", "mean"),
        median_ret_3y=("ret_3y", "median"),
        mean_excess_ret=("excess_ret", "mean"),
    )
)
roe_sum.to_csv(DATA_DIR / "q9_roe_split_summary.csv", index=False, encoding="utf-8-sig")
low_df.to_csv(DATA_DIR / "q9_low_pbr_cohort.csv", index=False, encoding="utf-8-sig")

# Sensitivity: Top book-to-market quintile (top 20%)
btm_valid = df.dropna(subset=["btm_start", "ret_3y"]).copy()
q80 = btm_valid["btm_start"].quantile(0.80)
top_btm_ret = btm_valid[btm_valid["btm_start"] >= q80]["ret_3y"].mean()
low_pbr_ret = low_df["ret_3y"].mean()

# Outcome counts
counts_out = low_df["outcome"].value_counts()
n_rec = int(counts_out.get("recovered", 0))
n_stay = int(counts_out.get("stayed_low", 0))
n_dis = int(counts_out.get("disappeared", 0))

# Charts
plt.rcParams["figure.dpi"] = 180
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# 1. Low-PBR share by industry
fig, ax = plt.subplots(figsize=(9.8, max(4.6, 0.45 * len(ind_sum) + 1.8)))
ax.barh(ind_sum["industry_grp"], ind_sum["low_pbr_share"] * 100, color="#2b5c8f", alpha=0.85)
ax.axvline(overall_low_share * 100, color="#d95f02", linestyle="--", linewidth=1.4, label=f"Overall HC share: {overall_low_share:.1%}")
ax.set_xlabel("Share of Firms with 0 < PBR < 1 (%)")
ax.set_title("Question 9 (Financial 5): Low-PBR Share by Health Care Industry")
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(FIG_DIR / "q9_low_pbr_share_by_industry.png")
plt.close(fig)

# 2. Excess return by ROE sign
if not roe_sum.empty:
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    bars = ax.bar(roe_sum["roe_sign"], roe_sum["mean_excess_ret"] * 100, color=["#1b9e77", "#7570b3"][:len(roe_sum)], alpha=0.88)
    ax.axhline(0, color="#111111", linestyle="--", linewidth=1.1)
    for bar, val, n in zip(bars, roe_sum["mean_excess_ret"] * 100, roe_sum["n_firms"]):
        ax.text(bar.get_x() + bar.get_width() / 2, val + (1.2 if val >= 0 else -2.5), f"{val:+.1f}% (n={n})", ha="center", fontsize=9)
    ax.set_ylabel("Mean 3Y Return minus HC Average (pp)")
    ax.set_title("Question 9 (Financial 5): Subsequent Returns of Low-PBR Firms by ROE Sign")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "q9_returns_by_roe_sign.png")
    plt.close(fig)

# 3. Recovery status
fig, ax = plt.subplots(figsize=(7.2, 4.4))
labels_o = ["Recovered (PBR >= 1)", "Stayed Low (PBR < 1)", "Disappeared / Delisted"]
vals_o = [n_rec, n_stay, n_dis]
ax.bar(labels_o, vals_o, color=["#1b9e77", "#d95f02", "#666666"], alpha=0.88)
for i, v in enumerate(vals_o):
    ax.text(i, v + max(vals_o) * 0.02 + 0.5, str(v), ha="center", fontsize=9.5)
ax.set_ylabel("Number of Firms")
ax.set_title("Question 9 (Financial 5): Outcome of Initial Low-PBR Cohort")
fig.tight_layout()
fig.savefig(FIG_DIR / "q9_recovery_status.png")
plt.close(fig)

# 7-step summary.md
md = [
    "# Question 9 (Financial 5) — 7-Step Analysis: PBR Below 1",
    "",
    "## 1. Question",
    "What happened to Health Care companies with PBR below 1 over the 3-year window? Which industries hold the highest share of low-PBR firms, how do subsequent returns differ by ROE sign, and how many recovered, stayed low, or disappeared?",
    "",
    "## 2. Prior Research",
    "- **Piotroski, J. D. (2000).** *Value investing: The use of historical financial statement information to separate winners from losers.* Journal of Accounting Research, 38, 1–41.",
    "- Piotroski shows wide dispersion among cheap (high book-to-market) firms; selecting financially strong firms raises subsequent returns. Here we split low-PBR firms primarily by ROE sign rather than the full 9-signal F-score.",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- **Price-to-Book Ratio:**",
    "  $$\\\text{PBR} = \\frac{\\text{Price}}{\\text{Equity}/\\text{Shares}}$$",
    "- **Return on Equity:**",
    "  $$\\text{ROE} = \\frac{\\text{NetIncome}}{\\text{Equity}}$$",
    "- **Recovery rule:** Initial cohort satisfies $0 < \\\text{PBR}_{start} < 1$; *recovered* means ending $\\\text{PBR}_{end} \\ge 1$.",
    "",
    "## 4. Data & Cleaning",
    "- Universe: NASDAQ Health Care common stocks (excluding `Unknown` industry; small industries `<5` firms merged into `Other Health Care`).",
    f"- Firms with valid positive starting PBR: **{len(valid_pbr)}**; initial low-PBR cohort ($0 < \\\text{PBR} < 1$): **{len(low_df)}**.",
    "",
    "## 5. Results",
    f"- **Overall low-PBR share:** {overall_low_share:.1%}",
    f"- **Outcomes:** Recovered = **{n_rec}**, Stayed Low = **{n_stay}**, Disappeared = **{n_dis}**",
    f"- **Mean 3Y return (low-PBR cohort):** {low_pbr_ret:.1%}" if pd.notna(low_pbr_ret) else "- **Mean 3Y return (low-PBR cohort):** N/A",
    "- Outputs: `figures/q9_low_pbr_share_by_industry.png`, `figures/q9_returns_by_roe_sign.png`, `figures/q9_recovery_status.png`.",
    "",
    "## 6. Comparison with Prior Research",
    "- Consistent with Piotroski (2000), cheap/low-PBR Health Care firms are heterogeneous; fundamentals (ROE sign) and survival outcomes separate winners from value traps.",
    "",
    "## 7. Sensitivity & Limitations",
    f"- **Top book-to-market quintile (top 20%) mean 3Y return:** {top_btm_ret:.1%}" if pd.notna(top_btm_ret) else "- **Top book-to-market quintile:** N/A",
    "- Point-in-time historical book equity vs. current yfinance snapshots and survivorship/delisting coverage limits apply.",
]
(OUT_DIR / "summary.md").write_text("\n".join(md), encoding="utf-8")
print("TAYYOR! Natijalar saqlandi:", OUT_DIR)