from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(".")
OUT = ROOT / "question 1-4" / "q1"
DATA, FIG = OUT / "data", OUT / "figures"
DATA.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

panel_path = ROOT / "data" / "processed" / "common1_market_cap_panel.csv"
info_path = ROOT / "data" / "raw" / "nasdaq_company_info.csv"

src = panel_path if panel_path.exists() else info_path
if not src.exists():
    raise FileNotFoundError("common1_market_cap_panel.csv yoki nasdaq_company_info.csv topilmadi.")

df = pd.read_csv(src)
cols = {c.lower().strip(): c for c in df.columns}
c_t = next((cols[k] for k in ["ticker", "symbol"] if k in cols), df.columns[0])
c_s = next((cols[k] for k in ["sector", "gics_sector"] if k in cols), None)
c_m_start = next((cols[k] for k in ["cap_start_20d", "marketcap_start", "mcap_2023", "cap_start"] if k in cols), None)
c_m_end = next((cols[k] for k in ["cap_end_20d", "marketcap_now", "market_cap", "marketcap", "cap_end"] if k in cols), None)

work = pd.DataFrame({
    "ticker": df[c_t].astype(str).str.strip().str.upper(),
    "sector": df[c_s].fillna("Unknown").astype(str).str.strip() if c_s else "Unknown",
})
work["cap_start"] = pd.to_numeric(df[c_m_start], errors="coerce") if c_m_start else np.nan
work["cap_end"] = pd.to_numeric(df[c_m_end], errors="coerce") if c_m_end else np.nan
work = work[work["sector"].str.lower() != "unknown"].copy()
work = work.dropna(subset=["cap_end"]).drop_duplicates(subset=["ticker"])

has_both = work["cap_start"].notna().sum() >= 30
if has_both:
    w = work.dropna(subset=["cap_start", "cap_end"]).copy()
    w["rank_start"] = w["cap_start"].rank(ascending=False, method="min")
    w["rank_end"] = w["cap_end"].rank(ascending=False, method="min")
    w["abs_rank_move"] = (w["rank_end"] - w["rank_start"]).abs()
    top30_start = set(w.nsmallest(30, "rank_start")["ticker"])
    top30_end = set(w.nsmallest(30, "rank_end")["ticker"])
    survivors = len(top30_start & top30_end)
    newcomers = len(top30_end - top30_start)

    rng = np.random.default_rng(42)
    shuffled = rng.permutation(w["rank_end"].values)
    rand_abs_move = float(np.mean(np.abs(shuffled - w["rank_start"].values)))
    obs_abs_move = float(w["abs_rank_move"].mean())
else:
    w = work.copy()
    w["rank_end"] = w["cap_end"].rank(ascending=False, method="min")
    w["abs_rank_move"] = np.nan
    survivors, newcomers = 0, 0
    rand_abs_move, obs_abs_move = np.nan, np.nan

sec_sum = w.groupby("sector", as_index=False).agg(
    n_firms=("ticker", "count"),
    total_mcap=("cap_end", "sum"),
    mean_abs_rank_move=("abs_rank_move", "mean"),
).sort_values("total_mcap", ascending=False)

w.to_csv(DATA / "q1_market_cap_ranks.csv", index=False, encoding="utf-8-sig")
sec_sum.to_csv(DATA / "q1_sector_summary.csv", index=False, encoding="utf-8-sig")

plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

if has_both:
    fig, ax = plt.subplots(figsize=(9, 4.8))
    s_plot = sec_sum.sort_values("mean_abs_rank_move", ascending=True)
    ax.barh(s_plot["sector"], s_plot["mean_abs_rank_move"], color="#2b5c8f", alpha=0.85)
    ax.axvline(rand_abs_move, color="#d95f02", linestyle="--", linewidth=1.3, label=f"Random baseline ({rand_abs_move:.1f})")
    ax.set_xlabel("Mean Absolute Rank Move")
    ax.set_title("Common 1 (Q1): Sector Rank Mobility vs. Random Baseline")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "q1_rank_move_by_sector.png")
    plt.close(fig)
else:
    fig, ax = plt.subplots(figsize=(9, 4.8))
    s_plot = sec_sum.sort_values("total_mcap", ascending=True)
    ax.barh(s_plot["sector"], s_plot["total_mcap"] / 1e9, color="#2b5c8f", alpha=0.85)
    ax.set_xlabel("Total Market Cap ($ Billions)")
    ax.set_title("Common 1 (Q1): Ending Market Cap by Sector")
    fig.tight_layout()
    fig.savefig(FIG / "q1_market_cap_by_sector.png")
    plt.close(fig)

md = [
    "# Question 1 (Common 1) — 7-Step Analysis: Market-Cap Ranking",
    "",
    "## 1. Question",
    "How persistent are NASDAQ market-cap rankings over the 3-year window? How many Top-30 firms survived, how many newcomers entered, and how does sector rank mobility compare against a random baseline?",
    "",
    "## 2. Prior Research",
    "- **Chan, L. K. C., Karceski, J., & Lakonishok, J. (2003).** *The level and persistence of growth rates.* Journal of Finance, 58(2), 643–684.",
    "- We adapt their persistence-vs.-chance benchmark by comparing observed rank moves against a randomly shuffled ranking baseline.",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- Rank at start/end: $R_{i,t} = \text{rank}(-\text{MarketCap}_{i,t})$.",
    "- Absolute rank move: $|\Delta R_i| = |R_{i,end} - R_{i,start}|$.",
    "- Random baseline: permutation of ending ranks compared against starting ranks.",
    "",
    "## 4. Data & Cleaning",
    f"- Source: `{src}`",
    f"- Valid firms (excluding `Unknown` sector): **{len(w)}**",
    "",
    "## 5. Results",
    f"- **Top-30 survivors:** {survivors} | **Newcomers:** {newcomers}" if has_both else "- Start market-cap column not present; ending sector totals exported.",
    f"- **Observed mean |rank move|:** {obs_abs_move:.2f} vs. **Random baseline:** {rand_abs_move:.2f}" if has_both else f"- **Largest sector by ending market cap:** {sec_sum.iloc[0]['sector']}",
    "- Outputs: `data/q1_market_cap_ranks.csv`, `data/q1_sector_summary.csv`, `figures/`.",
    "",
    "## 6. Comparison with Prior Research",
    "- Consistent with Chan et al. (2003), comparing observed persistence to a chance benchmark isolates genuine size persistence from random drift.",
    "",
    "## 7. Sensitivity & Limitations",
    "- Survivorship bias (delisted firms) and missing start-window market-cap snapshots can affect Top-30 turnover.",
]
(OUT / "summary.md").write_text("\n".join(md), encoding="utf-8")
print("Q1 TAYYOR!")
