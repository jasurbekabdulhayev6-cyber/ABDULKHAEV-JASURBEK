from pathlib import Path
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

ROOT = Path(".")
BASE = ROOT / "question 1-4"
plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# ---------------------------------------------------------
# 0. Bazadagi jami NASDAQ oddiy aksiyalarini yuklash
# ---------------------------------------------------------
candidates = [
    ROOT / "data" / "raw" / "nasdaq_company_info.csv",
    ROOT / "data" / "processed" / "common1_market_cap_panel.csv",
]
src = next((p for p in candidates if p.exists()), None)
if src is None:
    raise FileNotFoundError("nasdaq_company_info.csv yoki common1_market_cap_panel.csv topilmadi.")

raw_info = pd.read_csv(src)
cols = {c.lower().strip(): c for c in raw_info.columns}
c_t = next((cols[k] for k in ["ticker", "symbol"] if k in cols), raw_info.columns[0])
c_s = next((cols[k] for k in ["sector", "gics_sector"] if k in cols), None)
c_m_start = next((cols[k] for k in ["cap_start_20d", "marketcap_start", "mcap_2023", "cap_start"] if k in cols), None)
c_m_end = next((cols[k] for k in ["cap_end_20d", "marketcap_now", "market_cap", "marketcap", "cap_end"] if k in cols), None)

uni = pd.DataFrame({
    "ticker": raw_info[c_t].astype(str).str.strip().str.upper(),
    "sector": raw_info[c_s].fillna("Unknown").astype(str).str.strip() if c_s else "Unknown",
    "cap_start": pd.to_numeric(raw_info[c_m_start], errors="coerce") if c_m_start else np.nan,
    "cap_end": pd.to_numeric(raw_info[c_m_end], errors="coerce") if c_m_end else np.nan,
})
uni = uni[uni["sector"].str.lower() != "unknown"].dropna(subset=["ticker"]).drop_duplicates(subset=["ticker"])

common_path = ROOT / "data" / "raw" / "nasdaq_common_tickers.csv"
common_count_before = len(uni)
if common_path.exists():
    ct = pd.read_csv(common_path)
    ct_cols = {c.lower().strip(): c for c in ct.columns}
    ct_t = next((ct_cols[k] for k in ["ticker", "symbol"] if k in ct_cols), ct.columns[0])
    valid_common = set(ct[ct_t].dropna().astype(str).str.strip().str.upper())
    uni_common = uni[uni["ticker"].isin(valid_common)].copy()
    if len(uni_common) >= 50:
        uni = uni_common

print(f"Jami unikal NASDAQ (sector ma'lum): {common_count_before} | Ishlatilayotgan ro'yxat: {len(uni)}")

# ---------------------------------------------------------
# 1. Q1 (Common 1): To'liq ro'yxatda reyting, survivors, newcomers
# ---------------------------------------------------------
q1_out = BASE / "q1"
(q1_out / "data").mkdir(parents=True, exist_ok=True)
(q1_out / "figures").mkdir(parents=True, exist_ok=True)

q1_df = uni.dropna(subset=["cap_end"]).copy()
has_start = q1_df["cap_start"].notna().sum() >= 30

if has_start:
    q1_df = q1_df.dropna(subset=["cap_start", "cap_end"]).copy()
    q1_df["rank_start"] = q1_df["cap_start"].rank(ascending=False, method="min")
    q1_df["rank_end"] = q1_df["cap_end"].rank(ascending=False, method="min")
    q1_df["abs_rank_move"] = (q1_df["rank_end"] - q1_df["rank_start"]).abs()
    top30_start = set(q1_df.nsmallest(30, "rank_start")["ticker"])
    top30_end_df = q1_df.nsmallest(30, "rank_end").copy()
    top30_end_df["status"] = np.where(top30_end_df["ticker"].isin(top30_start), "Survivor", "Newcomer")
    survivors = int((top30_end_df["status"] == "Survivor").sum())
    newcomers = int((top30_end_df["status"] == "Newcomer").sum())

    rng = np.random.default_rng(42)
    shuffled = rng.permutation(q1_df["rank_end"].values)
    rand_move = float(np.mean(np.abs(shuffled - q1_df["rank_start"].values)))
    obs_move = float(q1_df["abs_rank_move"].mean())
else:
    q1_df["rank_end"] = q1_df["cap_end"].rank(ascending=False, method="min")
    q1_df["abs_rank_move"] = np.nan
    top30_end_df = q1_df.nsmallest(30, "rank_end").copy()
    top30_end_df["status"] = "Top-30 End"
    survivors, newcomers = 0, 0
    rand_move, obs_move = np.nan, np.nan

sec_q1 = q1_df.groupby("sector", as_index=False).agg(
    n_firms=("ticker", "count"),
    total_mcap=("cap_end", "sum"),
    mean_abs_rank_move=("abs_rank_move", "mean"),
).sort_values("total_mcap", ascending=False)

q1_df.to_csv(q1_out / "data" / "q1_market_cap_ranks.csv", index=False, encoding="utf-8-sig")
top30_end_df.to_csv(q1_out / "data" / "q1_top30_end_status.csv", index=False, encoding="utf-8-sig")
sec_q1.to_csv(q1_out / "data" / "q1_sector_summary.csv", index=False, encoding="utf-8-sig")

# Grafik 1A: Rank o'zgarishi yoki bozor kapitallashuvi
fig, ax = plt.subplots(figsize=(9.5, 4.8))
if has_start:
    s_plot = sec_q1.sort_values("mean_abs_rank_move", ascending=True)
    ax.barh(s_plot["sector"], s_plot["mean_abs_rank_move"], color="#2b5c8f", alpha=0.88)
    ax.axvline(rand_move, color="#d95f02", linestyle="--", linewidth=1.3, label=f"Random baseline ({rand_move:.1f})")
    ax.set_xlabel("Mean Absolute Rank Move")
    ax.set_title("Common 1 (Q1): Sector Rank Mobility vs. Random Baseline")
    ax.legend(frameon=False)
else:
    s_plot = sec_q1.sort_values("total_mcap", ascending=True)
    ax.barh(s_plot["sector"], s_plot["total_mcap"] / 1e9, color="#2b5c8f", alpha=0.88)
    ax.set_xlabel("Total Ending Market Cap ($ Billions)")
    ax.set_title("Common 1 (Q1): Ending Market Cap by Sector")
fig.tight_layout()
fig.savefig(q1_out / "figures" / "q1_rank_move_by_sector.png")
plt.close(fig)

# Grafik 1B: Top-30 yangi kelganlar (Newcomers) va qolganlar (Survivors) sektorlar kesimida
piv = top30_end_df.groupby(["sector", "status"]).size().unstack(fill_value=0)
fig, ax = plt.subplots(figsize=(9.5, max(4.5, 0.45 * len(piv) + 1.5)))
if has_start:
    for col in ["Survivor", "Newcomer"]:
        if col not in piv.columns:
            piv[col] = 0
    piv = piv[["Survivor", "Newcomer"]].sort_values("Newcomer", ascending=True)
    ax.barh(piv.index, piv["Survivor"], color="#2b5c8f", label="Survivors")
    ax.barh(piv.index, piv["Newcomer"], left=piv["Survivor"], color="#d95f02", label="Newcomers")
    ax.set_title("Common 1 (Q1): Top-30 Survivors vs. Newcomers by Sector")
    ax.legend(frameon=False, loc="lower right")
else:
    s_top = top30_end_df["sector"].value_counts().sort_values(ascending=True)
    ax.barh(s_top.index, s_top.values, color="#d95f02")
    ax.set_title("Common 1 (Q1): Top-30 Ending Composition by Sector")
ax.set_xlabel("Number of Firms in Ending Top-30")
fig.tight_layout()
fig.savefig(q1_out / "figures" / "q1_top30_newcomers_by_sector.png")
plt.close(fig)

# Grafik 1C: Har sektordagi kompaniyalar soni
cnt_sec = q1_df["sector"].value_counts().sort_values(ascending=True)
fig, ax = plt.subplots(figsize=(9.5, max(4.5, 0.42 * len(cnt_sec) + 1.5)))
ax.barh(cnt_sec.index, cnt_sec.values, color="#1b9e77", alpha=0.88)
ax.set_xlabel("Number of Firms")
ax.set_title(f"Common 1 (Q1): Firm Count by Sector (n={len(q1_df)})")
fig.tight_layout()
fig.savefig(q1_out / "figures" / "q1_firm_count_by_sector.png")
plt.close(fig)

(q1_out / "summary.md").write_text(
    "# Question 1 (Common 1) — 7-Step Analysis: Market-Cap Ranking\n\n"
    "## 1. Question\nHow persistent are NASDAQ market-cap rankings, which sectors supply Top-30 newcomers, and how does rank mobility compare against a random baseline?\n\n"
    "## 2. Prior Research\n- Chan, L. K. C., Karceski, J., & Lakonishok, J. (2003). *The level and persistence of growth rates.* Journal of Finance.\n\n"
    "## 3. Definitions, Calculation Method & Formulas\n- Rank: $R_{i,t} = \\text{rank}(-\\text{MarketCap}_{i,t})$; mobility: $|\\Delta R_i| = |R_{i,end} - R_{i,start}|$.\n\n"
    "## 4. Data & Cleaning\n"
    f"- Source: `{src}` | Evaluated firms: **{len(q1_df)}** (excluding `Unknown` sector).\n\n"
    "## 5. Results\n"
    + (f"- **Top-30 survivors:** {survivors} | **Newcomers:** {newcomers}\n- **Observed mean |rank move|:** {obs_move:.2f} vs. **Random baseline:** {rand_move:.2f}\n"
       if has_start else "- Starting market-cap column not present in source; ending Top-30 sector composition exported.\n")
    + "- Charts: `figures/q1_rank_move_by_sector.png`, `figures/q1_top30_newcomers_by_sector.png`, `figures/q1_firm_count_by_sector.png`.\n\n"
    "## 6. Comparison with Prior Research\n- Aligns with Chan et al. (2003) persistence-vs.-chance framing.\n\n"
    "## 7. Sensitivity & Limitations\n- Delisted firms and missing historical start-cap snapshots can alter Top-30 turnover.\n",
    encoding="utf-8",
)
print("Q1 TAYYOR! (newcomers + 3 ta grafik)")

# ---------------------------------------------------------
# 2. Q2-Q4: Kengaytirilgan NASDAQ-only (har sektordan max 100 ta, xohlasangiz 9999)
# ---------------------------------------------------------
MAX_PER_SECTOR = 100
uni_sorted = uni.assign(cap_sort=uni["cap_end"].fillna(0.0)).sort_values("cap_sort", ascending=False)
sample_df = uni_sorted.groupby("sector").head(MAX_PER_SECTOR).copy()
tickers = sample_df["ticker"].tolist()
sec_map = dict(zip(sample_df["ticker"], sample_df["sector"]))
w_map = dict(zip(sample_df["ticker"], sample_df["cap_end"].replace(0, np.nan).fillna(1.0)))

print(f"Q2-Q4 NASDAQ-only tanlanma: {len(tickers)} ta aksiya (MAX_PER_SECTOR={MAX_PER_SECTOR})")

closes, vols = {}, {}
chunk_size = 80
for i in range(0, len(tickers), chunk_size):
    chunk = tickers[i:i+chunk_size]
    try:
        raw = yf.download(chunk, start="2023-12-01", end="2026-12-01", auto_adjust=True, progress=False, threads=True)
        if raw is None or raw.empty or not isinstance(raw.columns, pd.MultiIndex):
            continue
        c_df = raw["Close"] if "Close" in raw.columns.get_level_values(0) else pd.DataFrame()
        v_df = raw["Volume"] if "Volume" in raw.columns.get_level_values(0) else pd.DataFrame()
        for t in chunk:
            if t in c_df.columns:
                s = c_df[t].dropna()
                if len(s) > 60:
                    closes[t] = s
            if not v_df.empty and t in v_df.columns:
                sv = v_df[t].dropna()
                if len(sv) > 60:
                    vols[t] = sv
    except Exception:
        continue
    time.sleep(0.15)

close_df = pd.DataFrame(closes)
vol_df = pd.DataFrame(vols)
ret_df = close_df.pct_change().dropna(how="all")

sectors = sorted(set(sec_map[t] for t in ret_df.columns if t in sec_map))
sec_ret = pd.DataFrame(index=ret_df.index)
sec_idx = pd.DataFrame(index=ret_df.index)
for s in sectors:
    cols_s = [t for t in ret_df.columns if sec_map.get(t) == s]
    if not cols_s:
        continue
    weights = np.array([w_map.get(t, 1.0) for t in cols_s], dtype=float)
    weights = weights / weights.sum()
    sr = ret_df[cols_s].fillna(0.0).values @ weights
    sec_ret[s] = sr
    sec_idx[s] = (1.0 + pd.Series(sr, index=ret_df.index)).cumprod()

# Q2
q2_out = BASE / "q2"
cum_ret = sec_idx.div(sec_idx.iloc[0]) - 1.0
m_ret = sec_idx.resample("ME").last().pct_change().dropna()
m_disp = m_ret.std(axis=1)
t_arr = np.arange(len(m_disp))
slope, intercept = np.polyfit(t_arr, m_disp.values, 1) if len(m_disp) > 2 else (0.0, 0.0)
final_cum = cum_ret.iloc[-1].sort_values(ascending=False)
final_gap = float(final_cum.iloc[0] - final_cum.iloc[-1])

cum_ret.to_csv(q2_out / "data" / "q2_sector_cum_returns.csv", encoding="utf-8-sig")
pd.DataFrame({"date": m_disp.index, "monthly_dispersion": m_disp.values}).to_csv(q2_out / "data" / "q2_monthly_dispersion.csv", index=False, encoding="utf-8-sig")
final_cum.rename("cum_return").to_csv(q2_out / "data" / "q2_final_returns.csv", encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(10, 5.2))
for col in final_cum.index[:6]:
    ax.plot(cum_ret.index, cum_ret[col] * 100, label=f"{col} ({final_cum[col]*100:+.1f}%)")
ax.set_ylabel("Cumulative Return (%)")
ax.set_title(f"Common 2 (Q2): Cumulative Returns — Top 6 Sectors (NASDAQ n={len(close_df.columns)})")
ax.legend(frameon=False, fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig(q2_out / "figures" / "q2_sector_cum_returns.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.4))
ax.plot(m_disp.index, m_disp.values * 100, color="#2b5c8f", label="Monthly cross-sector SD")
ax.plot(m_disp.index, (intercept + slope * t_arr) * 100, color="#d95f02", linestyle="--", label=f"Trend (slope={slope*100:.3f} pp/mo)")
ax.set_ylabel("Dispersion (%)")
ax.set_title("Common 2 (Q2): Cross-Sector Monthly Return Dispersion (NASDAQ Common Stocks)")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(q2_out / "figures" / "q2_monthly_dispersion.png")
plt.close(fig)

# Q3
q3_out = BASE / "q3"
mkt = sec_ret.mean(axis=1)
sharp = mkt.abs() >= mkt.abs().quantile(0.90)
calm = ~sharp
k = sec_ret.shape[1]
corr_full = sec_ret.corr()
mean_corr_calm = float(sec_ret[calm].corr().values[np.triu_indices(k, 1)].mean())
mean_corr_sharp = float(sec_ret[sharp].corr().values[np.triu_indices(k, 1)].mean())
delta = (mkt[sharp].var() / max(mkt[calm].var(), 1e-12)) - 1.0
fr_adj = mean_corr_sharp / np.sqrt(1.0 + delta * (1.0 - mean_corr_sharp**2))

roll_vals, roll_dates = [], []
for i in range(60, len(sec_ret)):
    cmat = sec_ret.iloc[i-60:i].corr().values
    roll_vals.append(float(cmat[np.triu_indices(k, 1)].mean()))
    roll_dates.append(sec_ret.index[i])

corr_full.to_csv(q3_out / "data" / "q3_pairwise_corr.csv", encoding="utf-8-sig")
pd.DataFrame({"date": roll_dates, "rolling_60d_avg_corr": roll_vals}).to_csv(q3_out / "data" / "q3_rolling_corr.csv", index=False, encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(9.5, 4.4))
ax.plot(roll_dates, roll_vals, color="#1b9e77", label="60-day avg pairwise corr")
ax.axhline(mean_corr_calm, color="#2b5c8f", linestyle="--", label=f"Calm ({mean_corr_calm:.3f})")
ax.axhline(mean_corr_sharp, color="#d95f02", linestyle="--", label=f"Sharp raw ({mean_corr_sharp:.3f})")
ax.axhline(fr_adj, color="#7570b3", linestyle=":", label=f"Forbes-Rigobon ({fr_adj:.3f})")
ax.set_ylabel("Average Correlation")
ax.set_title(f"Common 3 (Q3): Sector Co-movement (NASDAQ n={len(close_df.columns)})")
ax.legend(frameon=False, fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig(q3_out / "figures" / "q3_rolling_sector_corr.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(8.6, 7.2))
im = ax.imshow(corr_full.values, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(np.arange(k))
ax.set_yticks(np.arange(k))
ax.set_xticklabels(corr_full.columns, rotation=45, ha="right", fontsize=8)
ax.set_yticklabels(corr_full.index, fontsize=8)
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04).set_label("Correlation")
ax.set_title("Common 3 (Q3): Pairwise Correlation Heatmap (NASDAQ Common Stocks)")
fig.tight_layout()
fig.savefig(q3_out / "figures" / "q3_corr_heatmap.png")
plt.close(fig)

# Q4
q4_out = BASE / "q4"
abn_ret = ret_df.sub(mkt, axis=0)
horizons = [5, 10, 20]
records = []
for tkr in ret_df.columns:
    if tkr not in vol_df.columns:
        continue
    v = vol_df[tkr].reindex(abn_ret.index)
    ar = abn_ret[tkr]
    spikes = v > v.rolling(50).quantile(0.90)
    for idx in np.where(spikes.fillna(False).values)[0]:
        if idx < 20 or idx + 20 >= len(ar):
            continue
        row = {"ticker": tkr, "sector": sec_map.get(tkr, "Unknown"), "date": ar.index[idx].strftime("%Y-%m-%d")}
        for h in horizons:
            row[f"pre_{h}d"] = float(ar.iloc[idx-h:idx].sum())
            row[f"post_{h}d"] = float(ar.iloc[idx+1:idx+1+h].sum())
        records.append(row)

ev = pd.DataFrame(records)
sum_df = pd.DataFrame([
    {
        "horizon_days": h,
        "mean_pre_car": float(ev[f"pre_{h}d"].mean()) if len(ev) else np.nan,
        "mean_post_car": float(ev[f"post_{h}d"].mean()) if len(ev) else np.nan,
        "n_events": len(ev),
    }
    for h in horizons
])
ev.to_csv(q4_out / "data" / "q4_volume_spike_events.csv", index=False, encoding="utf-8-sig")
sum_df.to_csv(q4_out / "data" / "q4_car_summary.csv", index=False, encoding="utf-8-sig")

x = np.arange(len(horizons))
width = 0.36
fig, ax = plt.subplots(figsize=(8.2, 4.6))
ax.bar(x - width/2, sum_df["mean_pre_car"] * 100, width, label="Pre-spike CAR", color="#2b5c8f")
ax.bar(x + width/2, sum_df["mean_post_car"] * 100, width, label="Post-spike CAR", color="#d95f02")
ax.axhline(0, color="#111111", linestyle="--", linewidth=1.0)
ax.set_xticks(x)
ax.set_xticklabels([f"{h} days" for h in horizons])
ax.set_ylabel("Mean Market-Adjusted CAR (%)")
ax.set_title(f"Common 4 (Q4): Pre- vs. Post-Volume-Spike CAR (n={len(close_df.columns)} stocks)")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(q4_out / "figures" / "q4_volume_spike_car.png")
plt.close(fig)

if len(ev):
    sec_post = ev.groupby("sector")["post_10d"].mean().sort_values(ascending=True) * 100
    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    colors = ["#1b9e77" if v >= 0 else "#d95f02" for v in sec_post.values]
    ax.barh(sec_post.index, sec_post.values, color=colors, alpha=0.88)
    ax.axvline(0, color="#111111", linestyle="--", linewidth=1.1)
    ax.set_xlabel("Mean 10-Day Post-Spike Market-Adjusted CAR (%)")
    ax.set_title("Common 4 (Q4): 10-Day Post-Spike CAR by Sector")
    fig.tight_layout()
    fig.savefig(q4_out / "figures" / "q4_post10d_car_by_sector.png")
    plt.close(fig)

print(f"Q2-Q4 TAYYOR! Yuklangan aksiyalar: {len(close_df.columns)} | Events: {len(ev)}")