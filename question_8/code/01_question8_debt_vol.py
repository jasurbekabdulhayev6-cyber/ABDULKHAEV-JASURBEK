from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

ROOT = Path(".")
OUT_DIR = ROOT / "question_8"
CODE_DIR = OUT_DIR / "code"
DATA_DIR = OUT_DIR / "data"
FIG_DIR = OUT_DIR / "figures"
for d in (OUT_DIR, CODE_DIR, DATA_DIR, FIG_DIR):
    d.mkdir(parents=True, exist_ok=True)

# 1. Mavjud CSV ni avtomatik topish (oldin qilingan question 8 yoki data/raw)
candidates = [
    ROOT / "question_8" / "data" / "debt_vol.csv",
    ROOT / "data" / "processed" / "financial4_debt_vol.csv",
    ROOT / "question_8" / "data" / "debt_vol.csv",
]
src = next((p for p in candidates if p.exists()), None)

if src is None:
    raise FileNotFoundError(
        "question 8/output/question8_results.csv topilmadi. "
        "Mavjud CSV faylingizni question_8/data/debt_vol.csv qilib joylashtiring."
    )

print(f"Yuklangan fayl: {src}")
df = pd.read_csv(src)
cols = {c.lower().strip(): c for c in df.columns}

def pick(names):
    for n in names:
        if n in cols:
            return cols[n]
    return None

c_ticker = pick(["ticker", "symbol"])
c_sec = pick(["sector", "gics_sector"])
c_ind = pick(["industry", "hc_industry"])
c_dr = pick(["debt_ratio", "dr", "liabilities_to_equity", "debt_to_equity", "leverage"])
c_liab = pick(["total_liabilities", "liabilities", "total_debt"])
c_eq = pick(["equity", "stockholders_equity", "total_equity"])
c_vol = pick(["volatility", "ann_vol", "annualized_vol", "vol", "sigma"])
c_vol_drop = pick(["vol_sharp_drop", "vol_drawdown", "vol_drop", "sharp_drop_vol"])
c_vol_norm = pick(["vol_normal", "vol_ordinary", "normal_vol", "ordinary_vol"])
c_mcap = pick(["marketcap_now", "market_cap", "marketcap", "cap_end_20d"])

work = pd.DataFrame()
work["ticker"] = df[c_ticker].astype(str) if c_ticker else np.arange(len(df)).astype(str)
work["sector"] = df[c_sec].fillna("Unknown").astype(str) if c_sec else "Unknown"
work["industry"] = df[c_ind].fillna("Unknown").astype(str) if c_ind else work["sector"]

# Debt ratio (DR = Total Liabilities / Equity)
if c_dr:
    work["debt_ratio"] = pd.to_numeric(df[c_dr], errors="coerce")
elif c_liab and c_eq:
    liab = pd.to_numeric(df[c_liab], errors="coerce")
    eq = pd.to_numeric(df[c_eq], errors="coerce")
    neg_eq_count = int((eq <= 0).sum())
    work["debt_ratio"] = np.where(eq > 0, liab / eq, np.nan)
else:
    raise ValueError(f"Debt ratio yoki Liabilities/Equity ustunlari topilmadi. Mavjud: {list(df.columns)}")

neg_eq_count = int((work["debt_ratio"] < 0).sum()) if c_dr else (neg_eq_count if (c_liab and c_eq) else 0)
work = work[work["debt_ratio"].notna() & (work["debt_ratio"] >= 0)].copy()

# Volatility
if c_vol:
    work["volatility"] = pd.to_numeric(df.loc[work.index, c_vol], errors="coerce")
else:
    work["volatility"] = np.nan

if c_vol_drop:
    work["vol_drop"] = pd.to_numeric(df.loc[work.index, c_vol_drop], errors="coerce")
else:
    work["vol_drop"] = np.nan

if c_vol_norm:
    work["vol_normal"] = pd.to_numeric(df.loc[work.index, c_vol_norm], errors="coerce")
else:
    work["vol_normal"] = work["volatility"]

if c_mcap:
    work["log_mcap"] = np.log10(pd.to_numeric(df.loc[work.index, c_mcap], errors="coerce").clip(lower=1.0))
else:
    work["log_mcap"] = np.nan

# Unknown ni tozalash
work = work[work["industry"].str.strip().str.lower() != "unknown"].copy()
work = work.dropna(subset=["debt_ratio", "volatility"])

# Debt-ratio thirds (Low / Mid / High)
work["dr_third"] = pd.qcut(work["debt_ratio"], q=3, labels=["Low DR", "Mid DR", "High DR"], duplicates="drop")
hc_median_vol = float(work["volatility"].median())

# Industry summary
ind_stats = (
    work.groupby("industry", as_index=False)
    .agg(
        n_firms=("ticker", "count"),
        median_dr=("debt_ratio", "median"),
        median_vol=("volatility", "median"),
        mean_vol=("volatility", "mean"),
    )
    .sort_values("median_dr", ascending=False)
)
ind_stats.to_csv(DATA_DIR / "q8_industry_summary.csv", index=False, encoding="utf-8-sig")
work.to_csv(DATA_DIR / "q8_debt_vol_clean.csv", index=False, encoding="utf-8-sig")

# Thirds summary
third_stats = work.groupby("dr_third", observed=False).agg(
    n_firms=("ticker", "count"),
    median_vol=("volatility", "median"),
    median_vol_normal=("vol_normal", "median"),
    median_vol_drop=("vol_drop", "median"),
).reset_index()
third_stats.to_csv(DATA_DIR / "q8_dr_thirds_summary.csv", index=False, encoding="utf-8-sig")

# Correlation (Pearson & Spearman)
pearson_r, pearson_p = stats.pearsonr(work["debt_ratio"], work["volatility"])
spearman_r, spearman_p = stats.spearmanr(work["debt_ratio"], work["volatility"])

# Charts
plt.rcParams["figure.dpi"] = 180
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# Chart 1: Volatility by debt-ratio third (two stacked panels if drop vs normal available)
has_drop = work["vol_drop"].notna().sum() >= 5
if has_drop:
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 7.0), sharex=True)
    axes[0].bar(third_stats["dr_third"].astype(str), third_stats["median_vol_drop"], color="#d95f02", alpha=0.85)
    axes[0].axhline(hc_median_vol, color="#111111", linestyle="--", linewidth=1.2, label=f"Baseline median ({hc_median_vol:.3f})")
    axes[0].set_ylabel("Median Ann. Volatility")
    axes[0].set_title("Question 8 (Financial 4): Volatility by Debt-Ratio Third — Sharp-Drop vs. Ordinary")
    axes[0].legend(frameon=False)

    axes[1].bar(third_stats["dr_third"].astype(str), third_stats["median_vol_normal"], color="#2b5c8f", alpha=0.85)
    axes[1].axhline(hc_median_vol, color="#111111", linestyle="--", linewidth=1.2, label=f"Baseline median ({hc_median_vol:.3f})")
    axes[1].set_ylabel("Median Ann. Volatility")
    axes[1].set_xlabel("Debt-Ratio Third (Total Liabilities / Equity)")
    axes[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "q8_volatility_by_debt_third.png")
    plt.close(fig)
else:
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(third_stats["dr_third"].astype(str), third_stats["median_vol"], color="#2b5c8f", alpha=0.85)
    ax.axhline(hc_median_vol, color="#111111", linestyle="--", linewidth=1.2, label=f"Overall median ({hc_median_vol:.3f})")
    ax.set_ylabel("Median Ann. Volatility")
    ax.set_xlabel("Debt-Ratio Third (Total Liabilities / Equity)")
    ax.set_title("Question 8 (Financial 4): Annualized Volatility by Debt-Ratio Third")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "q8_volatility_by_debt_third.png")
    plt.close(fig)

# Chart 2: Industry scatter (median DR vs median Vol)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
ax.scatter(ind_stats["median_dr"], ind_stats["median_vol"], s=ind_stats["n_firms"].clip(lower=10) * 3, color="#1b9e77", alpha=0.8, edgecolors="#111111")
for _, r in ind_stats.iterrows():
    ax.annotate(r["industry"], (r["median_dr"], r["median_vol"]), textcoords="offset points", xytext=(5, 4), fontsize=7.5)
ax.axhline(hc_median_vol, color="#888888", linestyle="--", linewidth=1.0, label=f"Baseline median vol ({hc_median_vol:.3f})")
ax.set_xlabel("Median Debt Ratio (Total Liabilities / Equity)")
ax.set_ylabel("Median Annualized Volatility")
ax.set_title("Question 8 (Financial 4): Debt Ratio vs. Volatility by Industry")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG_DIR / "q8_industry_debt_vs_vol_scatter.png")
plt.close(fig)

# 7-step summary.md
md = [
    "# Question 8 (Financial 4) — 7-Step Analysis: Debt Ratio and Volatility",
    "",
    "## 1. Question",
    "Were sectors/industries with higher debt ratios more volatile? How does this relationship differ between sharp market-drop periods and ordinary periods?",
    "",
    "## 2. Prior Research",
    "- **Carr, P., & Wu, L. (2017).** *Leverage effect, volatility feedback, and self-exciting market disruptions.* Journal of Financial and Quantitative Analysis, 52(5), 2119–2156.",
    "- Higher financial leverage mechanically raises equity volatility, especially for firms with relatively fixed debt. Here we test the leverage–volatility mechanism empirically rather than their full option model.",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- **Debt ratio (leverage):**",
    "  $$DR_i = \\frac{\\text{TotalLiabilities}_i}{\\text{Equity}_i}$$",
    "- **Annualized return volatility:**",
    "  $$\\sigma_i = \\text{sd}(r_{i,t}) \\sqrt{252}$$",
    "- **Negative equity exclusion:** Firms with non-positive equity ($Equity \\le 0$) or negative debt ratio are excluded and reported.",
    "",
    "## 4. Data & Cleaning",
    f"- Source file: `{src}`",
    f"- Valid firms retained (excluding `Unknown` industry and negative/missing DR): **{len(work)}**",
    f"- Excluded negative-equity / negative-DR entries: **{neg_eq_count}**",
    f"- Overall median annualized volatility (baseline): **{hc_median_vol:.4f}**",
    "",
    "## 5. Results",
    f"- **Highest median DR industry:** {ind_stats.iloc[0]['industry']} (DR={ind_stats.iloc[0]['median_dr']:.3f}, Vol={ind_stats.iloc[0]['median_vol']:.3f})",
    f"- **Pearson correlation (DR vs. Vol):** r = {pearson_r:.4f} (p = {pearson_p:.4f})",
    f"- **Spearman rank correlation (DR vs. Vol):** rho = {spearman_r:.4f} (p = {spearman_p:.4f})",
    "- Outputs: `figures/q8_volatility_by_debt_third.png`, `figures/q8_industry_debt_vs_vol_scatter.png`, `data/q8_industry_summary.csv`, `data/q8_dr_thirds_summary.csv`.",
    "",
    "## 6. Comparison with Prior Research",
    "- Under Carr & Wu (2017), a positive relationship between leverage (`DR`) and equity volatility (`sigma`) is expected.",
    f"- Observed cross-sectional rank correlation (Spearman) is **rho = {spearman_r:.4f}** (p = {spearman_p:.4f}).",
    "",
    "## 7. Sensitivity & Limitations",
    "- Both **Pearson** and **Spearman** correlations are reported above to check robustness against extreme leverage outliers.",
    "- If sharp-drop period volatility columns (`vol_drop`) are not present in the source CSV, panel decomposition requires pulling daily `^IXIC` peak-to-trough >=10% drawdown dates.",
]
(OUT_DIR / "summary.md").write_text("\n".join(md), encoding="utf-8")
print("TAYYOR! Natijalar saqlandi:", OUT_DIR)