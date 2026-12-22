from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

ROOT = Path(".")
BASE = ROOT / "question 1-4"
for q in ("q1", "q2", "q3", "q4"):
    for sub in ("code", "data", "figures"):
        (BASE / q / sub).mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------
# Q1: Common 1 - Market-cap ranking (Chan et al., 2003)
# ---------------------------------------------------------
q1_code = '''from pathlib import Path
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
    "- Rank at start/end: $R_{i,t} = \\text{rank}(-\\text{MarketCap}_{i,t})$.",
    "- Absolute rank move: $|\\Delta R_i| = |R_{i,end} - R_{i,start}|$.",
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
(OUT / "summary.md").write_text("\\n".join(md), encoding="utf-8")
print("Q1 TAYYOR!")
'''
(BASE / "q1" / "code" / "01_q1_market_cap.py").write_text(q1_code, encoding="utf-8")

# ---------------------------------------------------------
# Q2: Common 2 - Return gap between sectors (Solnik & Roulet, 2000)
# ---------------------------------------------------------
q2_code = '''from pathlib import Path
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
    "- Monthly dispersion: $\\sigma_t = \\text{sd}_s(r_{s,t})$ across the 11 sectors.",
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
(OUT / "summary.md").write_text("\\n".join(md), encoding="utf-8")
print("Q2 TAYYOR!")
'''
(BASE / "q2" / "code" / "01_q2_return_gap.py").write_text(q2_code, encoding="utf-8")

# ---------------------------------------------------------
# Q3: Common 3 - Do sectors move together? (Forbes & Rigobon, 2002)
# ---------------------------------------------------------
q3_code = '''from pathlib import Path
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
    "- Volatility-adjusted correlation: $\\rho^* = \\rho / \\sqrt{1 + \\delta(1-\\rho^2)}$, where $\\delta = \\text{Var}(R_m|\\text{sharp})/\\text{Var}(R_m|\\text{calm}) - 1$.",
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
(OUT / "summary.md").write_text("\\n".join(md), encoding="utf-8")
print("Q3 TAYYOR!")
'''
(BASE / "q3" / "code" / "01_q3_comovement.py").write_text(q3_code, encoding="utf-8")

# ---------------------------------------------------------
# Q4: Common 4 - Volume and price (Gervais, Kaniel & Mingelgrin, 2001)
# ---------------------------------------------------------
q4_code = '''from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

ROOT = Path(".")
OUT = ROOT / "question 1-4" / "q4"
DATA, FIG = OUT / "data", OUT / "figures"
DATA.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

ETFS = ["XLK", "XLV", "XLF", "XLY", "XLP", "XLI", "XLE", "XLU", "XLRE", "XLB", "XLC"]
data = yf.download(ETFS + ["^IXIC"], start="2023-12-01", end="2026-12-01", auto_adjust=True, progress=False)
close = data["Close"].dropna()
vol = data["Volume"].dropna()

ret = close.pct_change().dropna()
mkt_ret = ret["^IXIC"]
sec_ret = ret[ETFS]
abn_ret = sec_ret.sub(mkt_ret, axis=0)

horizons = [5, 10, 20]
records = []
for tkr in ETFS:
    v = vol[tkr].loc[abn_ret.index]
    ar = abn_ret[tkr]
    roll_q90 = v.rolling(50).quantile(0.90)
    spikes = v > roll_q90
    for idx in np.where(spikes.fillna(False).values)[0]:
        if idx < 20 or idx + 20 >= len(ar):
            continue
        row = {"ticker": tkr, "date": ar.index[idx].strftime("%Y-%m-%d")}
        for h in horizons:
            row[f"pre_{h}d"] = float(ar.iloc[idx-h:idx].sum())
            row[f"post_{h}d"] = float(ar.iloc[idx+1:idx+1+h].sum())
        records.append(row)

ev = pd.DataFrame(records)
summary_rows = []
for h in horizons:
    summary_rows.append({
        "horizon_days": h,
        "mean_pre_car": float(ev[f"pre_{h}d"].mean()),
        "mean_post_car": float(ev[f"post_{h}d"].mean()),
        "n_events": len(ev),
    })
sum_df = pd.DataFrame(summary_rows)
ev.to_csv(DATA / "q4_volume_spike_events.csv", index=False, encoding="utf-8-sig")
sum_df.to_csv(DATA / "q4_car_summary.csv", index=False, encoding="utf-8-sig")

plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

x = np.arange(len(horizons))
width = 0.36
fig, ax = plt.subplots(figsize=(8.2, 4.6))
ax.bar(x - width/2, sum_df["mean_pre_car"] * 100, width, label="Pre-spike CAR", color="#2b5c8f")
ax.bar(x + width/2, sum_df["mean_post_car"] * 100, width, label="Post-spike CAR", color="#d95f02")
ax.axhline(0, color="#111111", linestyle="--", linewidth=1.0)
ax.set_xticks(x)
ax.set_xticklabels([f"{h} days" for h in horizons])
ax.set_ylabel("Mean Market-Adjusted CAR (%)")
ax.set_title("Common 4 (Q4): Pre- vs. Post-Volume-Spike CAR")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG / "q4_volume_spike_car.png")
plt.close(fig)

md = [
    "# Question 4 (Common 4) — 7-Step Analysis: Volume and Price",
    "",
    "## 1. Question",
    "Around high-volume spikes (top 10% in a 50-day rolling window), do market-adjusted returns concentrate before the spike or continue afterward?",
    "",
    "## 2. Prior Research",
    "- **Gervais, S., Kaniel, R., & Mingelgrin, D. H. (2001).** *The high-volume return premium.* Journal of Finance, 56(3), 877–919.",
    "- Documents positive subsequent excess returns following unusually high trading volume.",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- Volume spike: $V_{i,t} > Q_{0.90}(V_{i, t-49..t})$.",
    "- Market-adjusted CAR: $\\text{CAR}_{[a,b]} = \\sum_{\\tau=a}^{b} (r_{i,\\tau} - r_{\\text{IXIC},\\tau})$.",
    "",
    "## 4. Data & Cleaning",
    f"- Total detected volume-spike events across 11 sector ETFs: **{len(ev)}**.",
    "",
    "## 5. Results",
    f"- **5-day:** Pre = {sum_df.iloc[0]['mean_pre_car']*100:+.3f}%, Post = {sum_df.iloc[0]['mean_post_car']*100:+.3f}%",
    f"- **10-day:** Pre = {sum_df.iloc[1]['mean_pre_car']*100:+.3f}%, Post = {sum_df.iloc[1]['mean_post_car']*100:+.3f}%",
    f"- **20-day:** Pre = {sum_df.iloc[2]['mean_pre_car']*100:+.3f}%, Post = {sum_df.iloc[2]['mean_post_car']*100:+.3f}%",
    "",
    "## 6. Comparison with Prior Research",
    "- Compares whether volume spikes lead returns (Gervais et al., 2001 high-volume return premium) or lag prior price moves.",
    "",
    "## 7. Sensitivity & Limitations",
    "- Uses 11 liquid Sector ETFs as clean proxies; individual small-cap NASDAQ stocks typically exhibit stronger volume premiums.",
]
(OUT / "summary.md").write_text("\\n".join(md), encoding="utf-8")
print("Q4 TAYYOR!")
'''
(BASE / "q4" / "code" / "01_q4_volume_price.py").write_text(q4_code, encoding="utf-8")

print("Barcha skriptlar yaratildi: question 1-4/ (q1, q2, q3, q4)")