from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

ROOT = Path(".")
OUT_DIR = ROOT / "question_7"
CODE_DIR = OUT_DIR / "code"
DATA_DIR = OUT_DIR / "data"
FIG_DIR = OUT_DIR / "figures"
for d in (OUT_DIR, CODE_DIR, DATA_DIR, FIG_DIR):
    d.mkdir(parents=True, exist_ok=True)

# 1. Input CSV ni avtomatik topish
candidates = [
    ROOT / "data" / "processed" / "financial3_eps_errors.csv",
    ROOT / "data" / "processed" / "question7_eps_errors.csv",
    ROOT / "question 7" / "eps_errors.csv",
    ROOT / "question_7" / "data" / "eps_errors.csv",
    ROOT / "data" / "raw" / "eps_estimates.csv",
]
src = next((p for p in candidates if p.exists()), None)
if src is None:
    found = list(ROOT.glob("**/question*7*/*.csv")) + list(ROOT.glob("**/*estimate*.csv")) + list(ROOT.glob("**/*eps*.csv"))
    src = found[0] if found else None

if src is None:
    raise FileNotFoundError(
        "EPS prognoz fayli topilmadi. CSV faylingizni question_7/data/eps_errors.csv "
        "nomi bilan joylashtiring (ustunlar: ticker, industry, est_eps, actual_eps, price_t_minus_11)."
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
c_ind = pick(["industry", "sector", "hc_industry"])
c_est = pick(["est_eps", "eps_est", "estimate", "est", "consensus_eps"])
c_act = pick(["actual_eps", "eps_actual", "actual", "reported_eps"])
c_price = pick(["price_t_minus_11", "price_pre11", "price", "close_t_11", "p_t_11"])
c_yoy = pick(["prev_yoy_eps_change", "yoy_eps_diff", "prev_q_yoy_sign"])

if not (c_est and c_act):
    raise ValueError(f"est/actual EPS ustunlari topilmadi. Mavjud ustunlar: {list(df.columns)}")

work = pd.DataFrame()
work["ticker"] = df[c_ticker].astype(str) if c_ticker else np.arange(len(df)).astype(str)
work["industry"] = df[c_ind].fillna("Unknown").astype(str) if c_ind else "Health Care"
work["est_eps"] = pd.to_numeric(df[c_est], errors="coerce")
work["actual_eps"] = pd.to_numeric(df[c_act], errors="coerce")
work["price_t_minus_11"] = pd.to_numeric(df[c_price], errors="coerce") if c_price else np.nan

# Unknown industry ni tozalash
work = work[work["industry"].str.strip().str.lower() != "unknown"].copy()
work = work.dropna(subset=["est_eps", "actual_eps"])

# 2. Formulalar bo'yicha hisoblash
# Kurs qo'llanmasi formulasi: e_{i,q} = (Est - Actual) / |Actual|
work["e_abs_actual"] = np.where(
    work["actual_eps"].abs() > 1e-6,
    (work["est_eps"] - work["actual_eps"]) / work["actual_eps"].abs(),
    np.nan,
)

# Asosiy narxga normallashtirilgan formula: e^P_{i,q} = (Est - Actual) / P_{i, t*-11}
work["e_price_scaled"] = np.where(
    work["price_t_minus_11"].notna() & (work["price_t_minus_11"] > 0),
    (work["est_eps"] - work["actual_eps"]) / work["price_t_minus_11"],
    np.nan,
)

# Agar narx ustuni bo'lmasa, grafik uchun zaxira sifatida e_abs_actual ishlatiladi
has_price_err = work["e_price_scaled"].notna().sum() >= 5
main_col = "e_price_scaled" if has_price_err else "e_abs_actual"
main_label = "Price-Scaled Error: (Est - Actual) / P_{t*-11}" if has_price_err else "Scaled Error: (Est - Actual) / |Actual|"

# 3. 1% trimming (yuqori va quyi 1% ekstremal qiymatlarni kesib tashlash)
def trim_1pct(s):
    s_clean = s.dropna()
    if len(s_clean) < 10:
        return s_clean
    lo, hi = s_clean.quantile(0.01), s_clean.quantile(0.99)
    return s_clean[(s_clean >= lo) & (s_clean <= hi)]

raw_main = work[main_col].dropna()
trim_main = trim_1pct(work[main_col])
raw_abs = work["e_abs_actual"].dropna()
trim_abs = trim_1pct(work["e_abs_actual"])

# 4. Soha (industry) bo'yicha statistika
ind_stats = (
    work.groupby("industry", as_index=False)
    .agg(
        n_obs=(main_col, "count"),
        median_err=(main_col, "median"),
        mean_err=(main_col, "mean"),
        iqr_err=(main_col, lambda s: s.quantile(0.75) - s.quantile(0.25)),
        share_optimistic=(main_col, lambda s: (s.dropna() > 0).mean() if len(s.dropna()) else np.nan),
    )
    .sort_values("median_err", ascending=False)
)
ind_stats.to_csv(DATA_DIR / "q7_industry_summary.csv", index=False, encoding="utf-8-sig")
work.to_csv(DATA_DIR / "q7_errors_calculated.csv", index=False, encoding="utf-8-sig")

# 5. Lean (Optimizm) testi: musbat xatolar ulushi vs 50%
valid_main = work[main_col].dropna()
n_total = len(valid_main)
n_opt = int((valid_main > 0).sum())
share_opt = n_opt / n_total if n_total > 0 else np.nan
p_val_opt = float(stats.binomtest(n_opt, n_total, p=0.5).pvalue) if n_total > 0 else np.nan

# YoY EPS o'zgarishi ishorasi bo'yicha ajratish (agar ustun mavjud bo'lsa)
yoy_lines = []
if c_yoy:
    work["prev_yoy"] = pd.to_numeric(df.loc[work.index, c_yoy], errors="coerce")
    for label, grp in [("Previous YoY EPS > 0", work[work["prev_yoy"] > 0]),
                       ("Previous YoY EPS < 0", work[work["prev_yoy"] < 0])]:
        s = grp[main_col].dropna()
        if len(s) > 0:
            yoy_lines.append(f"  - **{label}:** n={len(s)}, optimistic share={(s > 0).mean():.1%}, median={s.median():.5f}")

# 6. Grafik A: Industry bo'yicha Box Plot (1% trimmed)
plt.rcParams["figure.dpi"] = 180
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

lo, hi = valid_main.quantile(0.01), valid_main.quantile(0.99)
plot_df = work[(work[main_col] >= lo) & (work[main_col] <= hi)].copy()
order = plot_df.groupby("industry")[main_col].median().sort_values(ascending=True).index.tolist()
box_data = [plot_df.loc[plot_df["industry"] == ind, main_col].dropna().values for ind in order]

fig, ax = plt.subplots(figsize=(10, max(4.8, 0.45 * len(order) + 2.0)))
bp = ax.boxplot(box_data, vert=False, tick_labels=order, patch_artist=True, showfliers=False)
for patch in bp["boxes"]:
    patch.set_facecolor("#2b5c8f")
    patch.set_alpha(0.75)
for med in bp["medians"]:
    med.set_color("#d95f02")
    med.set_linewidth(2.0)

ax.axvline(0.0, color="#111111", linestyle="--", linewidth=1.2, label="Zero error (Est = Actual)")
ax.set_xlabel(f"{main_label} (1% trimmed)")
ax.set_title("Question 7 (Financial 3): EPS Forecast Errors by Health Care Industry")
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(FIG_DIR / "q7_error_boxplot_by_industry.png")
plt.close(fig)

# 7. Grafik B: Median Consensus Path (90, 60, 30, 7 kun oldin va final)
rev_cols = {
    "-90d": pick(["est_90d", "consensus_90d", "eps_90d"]),
    "-60d": pick(["est_60d", "consensus_60d", "eps_60d"]),
    "-30d": pick(["est_30d", "consensus_30d", "eps_30d"]),
    "-7d": pick(["est_7d", "consensus_7d", "eps_7d"]),
    "Final": c_est,
}
avail_rev = {k: v for k, v in rev_cols.items() if v is not None}
if len(avail_rev) >= 2:
    labels_rev = list(avail_rev.keys())
    medians_rev = [pd.to_numeric(df[avail_rev[k]], errors="coerce").median() for k in labels_rev]
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.plot(labels_rev, medians_rev, marker="o", linewidth=2.2, color="#1b9e77", markersize=7)
    ax.set_ylabel("Median Consensus EPS Estimate")
    ax.set_xlabel("Days Relative to Earnings Announcement")
    ax.set_title("Question 7 (Financial 3): Median Consensus Revision Path")
    for x, y in zip(labels_rev, medians_rev):
        ax.annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "q7_median_consensus_path.png")
    plt.close(fig)
    rev_status = "Saved `figures/q7_median_consensus_path.png`."
else:
    rev_status = "Revision columns (`est_90d`, `est_60d`, `est_30d`, `est_7d`) were not found in the input CSV; consensus path plot skipped."

# 8. 7 bosqichli summary.md
worst_ind = ind_stats.iloc[0]["industry"]
best_ind = ind_stats.iloc[-1]["industry"]

md = [
    "# Question 7 (Financial 3) — 7-Step Analysis: Analyst EPS Estimate Errors",
    "",
    "## 1. Question",
    "In which Health Care industry were analysts' EPS estimates most wrong? How were consensus estimates revised 90, 60, 30, and 7 days before the announcement, and do errors systematically lean optimistic?",
    "",
    "## 2. Prior Research",
    "- **Easterwood, J. C., & Nutt, S. R. (1999).** *Inefficiency in analysts' earnings forecasts: Systematic misreaction or systematic optimism?* Journal of Finance, 54(5), 1777–1797 (DOI: `10.1111/0022-1082.00166`).",
    "- Analysts tend to underreact to bad news and overreact to good news, creating systematic optimism. (Note: the unrelated Paul C. Nutt 1999 management paper is excluded.)",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- **Course guide formula (unstable when Actual EPS is near zero):**",
    "  $$e_{i,q} = \\frac{Est_{i,q} - Actual_{i,q}}{|Actual_{i,q}|}$$",
    "- **Main price-scaled formula:**",
    "  $$e^{P}_{i,q} = \\frac{Est_{i,q} - Actual_{i,q}}{P_{i,t^*-11}}$$",
    "- **Optimism / Lean test:** Share of positive errors ($Est > Actual$) tested against 50% using a two-sided binomial test.",
    "",
    "## 4. Data & Cleaning",
    f"- Source file: `{src}`",
    f"- Valid observations (excluding `Unknown` industry): **{n_total}**",
    f"- Main metric used: `{main_col}`",
    "",
    "## 5. Results",
    f"- **Highest median error industry:** {worst_ind} ({ind_stats.iloc[0]['median_err']:.5f})",
    f"- **Lowest median error industry:** {best_ind} ({ind_stats.iloc[-1]['median_err']:.5f})",
    f"- **Optimistic share ($Est > Actual$):** {share_opt:.1%} ({n_opt}/{n_total}), binomial test vs 50%: **p = {p_val_opt:.4f}**",
    f"- **Consensus path:** {rev_status}",
    "- Outputs: `figures/q7_error_boxplot_by_industry.png`, `data/q7_industry_summary.csv`, `data/q7_errors_calculated.csv`.",
    "",
    "## 6. Comparison with Prior Research",
    "- Under Easterwood & Nutt (1999), a share of positive errors above 50% indicates optimism (analysts overestimate earnings).",
    *yoy_lines,
    "",
    "## 7. Sensitivity & Limitations",
    f"- **Raw `{main_col}`:** mean = {raw_main.mean():.5f}, median = {raw_main.median():.5f}",
    f"- **1%-trimmed `{main_col}`:** mean = {trim_main.mean():.5f}, median = {trim_main.median():.5f}",
    f"- **Raw `e_abs_actual`:** mean = {raw_abs.mean():.5f}, median = {raw_abs.median():.5f}",
    f"- **1%-trimmed `e_abs_actual`:** mean = {trim_abs.mean():.5f}, median = {trim_abs.median():.5f}",
    "- Alpha Vantage free tier (25 requests/day) was expanded to the full Health Care common stock universe (yfinance earnings-dates coverage and missing-price exclusions still apply).",
]
(OUT_DIR / "summary.md").write_text("\n".join(md), encoding="utf-8")
print("TAYYOR! Natijalar saqlandi:", OUT_DIR)