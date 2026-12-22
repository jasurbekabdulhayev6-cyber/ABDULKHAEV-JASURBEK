from pathlib import Path
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

ROOT = Path(".")
BASE = ROOT / "question 5-6"
for q in ("q5", "q6"):
    for sub in ("code", "data", "figures"):
        (BASE / q / sub).mkdir(parents=True, exist_ok=True)

plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# =========================================================
# 0. Health Care oddiy aksiyalar ro'yxatini yuklash
# =========================================================
info_path = ROOT / "data" / "raw" / "nasdaq_company_info.csv"
panel_path = ROOT / "data" / "processed" / "common1_market_cap_panel.csv"
common_path = ROOT / "data" / "raw" / "nasdaq_common_tickers.csv"

src = info_path if info_path.exists() else panel_path
info = pd.read_csv(src)
cols = {c.lower().strip(): c for c in info.columns}
c_t = next((cols[k] for k in ["ticker", "symbol"] if k in cols), info.columns[0])
c_s = next((cols[k] for k in ["sector", "gics_sector"] if k in cols), None)
c_i = next((cols[k] for k in ["industry", "hc_industry"] if k in cols), None)

hc = info[info[c_s].astype(str).str.lower().str.contains("health", na=False)].copy()
hc[c_t] = hc[c_t].astype(str).str.strip().str.upper()

if common_path.exists():
    ct = pd.read_csv(common_path)
    ct_cols = {c.lower().strip(): c for c in ct.columns}
    ct_t = next((ct_cols[k] for k in ["ticker", "symbol"] if k in ct_cols), ct.columns[0])
    valid_t = set(ct[ct_t].dropna().astype(str).str.strip().str.upper())
    hc = hc[hc[c_t].isin(valid_t)].copy()

hc["industry_clean"] = hc[c_i].fillna("Unknown").astype(str).str.strip() if c_i else "Unknown"
hc = hc[hc["industry_clean"].str.lower() != "unknown"].drop_duplicates(subset=[c_t]).copy()
tickers = hc[c_t].tolist()
ind_map = dict(zip(hc[c_t], hc["industry_clean"]))
print(f"Health Care oddiy aksiyalari: {len(tickers)}")

# =========================================================
# 1. Q5 (Financial 1): Operating Margin & Returns (Novy-Marx, 2013)
# =========================================================
q5_out = BASE / "q5"
q5_raw_path = q5_out / "data" / "q5_hc_raw.csv"

done5 = {}
if q5_raw_path.exists():
    prev = pd.read_csv(q5_raw_path)
    for _, r in prev.iterrows():
        done5[str(r["ticker"]).strip().upper()] = r.to_dict()

rows5 = list(done5.values())
for idx, t in enumerate(tickers, start=1):
    if t in done5:
        continue
    try:
        tk = yf.Ticker(t)
        inf = tk.info or {}
        opm = pd.to_numeric(inf.get("operatingMargins"), errors="coerce")
        gp = pd.to_numeric(inf.get("grossProfits"), errors="coerce")
        ta = np.nan
        bs = tk.balance_sheet
        if bs is not None and not bs.empty:
            r_ta = next((k for k in bs.index if "total assets" in str(k).lower()), None)
            if r_ta is not None:
                ta = pd.to_numeric(bs.loc[r_ta, bs.columns[0]], errors="coerce")
        gpa = (gp / ta) if (pd.notna(gp) and pd.notna(ta) and ta > 0) else np.nan

        px = tk.history(start="2023-11-15", end="2026-12-05", auto_adjust=True)["Close"].dropna()
        ret_3y = float((px.iloc[-5:].mean() / px.iloc[:5].mean()) - 1.0) if len(px) >= 20 else np.nan
        rows5.append({
            "ticker": t, "industry": ind_map.get(t, "Unknown"),
            "opm": opm, "gpa": gpa, "ret_3y": ret_3y,
        })
    except Exception:
        rows5.append({"ticker": t, "industry": ind_map.get(t, "Unknown"), "opm": np.nan, "gpa": np.nan, "ret_3y": np.nan})

    if idx % 100 == 0:
        pd.DataFrame(rows5).to_csv(q5_raw_path, index=False, encoding="utf-8-sig")
        print(f"  Q5 checkpoint: {idx}/{len(tickers)}")
    time.sleep(0.03)

df5 = pd.DataFrame(rows5)
df5.to_csv(q5_raw_path, index=False, encoding="utf-8-sig")

v5 = df5.dropna(subset=["opm", "ret_3y"]).copy()
# Winzorize 1%-99% extreme returns for clean averages
lo, hi = v5["ret_3y"].quantile(0.01), v5["ret_3y"].quantile(0.99)
v5["ret_3y_w"] = v5["ret_3y"].clip(lo, hi)
v5["opm_group"] = pd.qcut(v5["opm"], 3, labels=["Low OPM", "Mid OPM", "High OPM"], duplicates="drop")

g5 = v5.groupby("opm_group", observed=False, as_index=False).agg(
    n_firms=("ticker", "count"),
    median_opm=("opm", "median"),
    mean_ret_3y=("ret_3y_w", "mean"),
    median_ret_3y=("ret_3y_w", "median"),
)
g5.to_csv(q5_out / "data" / "q5_opm_tertiles_summary.csv", index=False, encoding="utf-8-sig")

# Grafik 5A: OPM guruhlari bo'yicha 3 yillik daromad
fig, ax = plt.subplots(figsize=(7.6, 4.6))
bars = ax.bar(g5["opm_group"].astype(str), g5["mean_ret_3y"] * 100, color=["#d95f02", "#2b5c8f", "#1b9e77"], alpha=0.88)
ax.axhline(0, color="#111111", linestyle="--", linewidth=1.1)
for b, val, n in zip(bars, g5["mean_ret_3y"] * 100, g5["n_firms"]):
    ax.text(b.get_x() + b.get_width()/2, val + (1.5 if val >= 0 else -3.0), f"{val:+.1f}%\n(n={n})", ha="center", fontsize=8.5)
ax.set_ylabel("Mean 3Y Return, 1%-99% winsorized (%)")
ax.set_title("Financial 1 (Q5): 3-Year Returns by Operating Margin Tertile (Health Care)")
fig.tight_layout()
fig.savefig(q5_out / "figures" / "q5_returns_by_opm_tertile.png")
plt.close(fig)

# Grafik 5B: GPA (Novy-Marx, 2013) uchtaliklari bo'yicha 3 yillik daromad
vgpa = v5.dropna(subset=["gpa"]).copy()
if len(vgpa) >= 30:
    vgpa["gpa_group"] = pd.qcut(vgpa["gpa"], 3, labels=["Low GPA", "Mid GPA", "High GPA"], duplicates="drop")
    gg = vgpa.groupby("gpa_group", observed=False, as_index=False).agg(n_firms=("ticker", "count"), mean_ret=("ret_3y_w", "mean"))
    gg.to_csv(q5_out / "data" / "q5_gpa_tertiles_summary.csv", index=False, encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    bars = ax.bar(gg["gpa_group"].astype(str), gg["mean_ret"] * 100, color=["#7570b3", "#2b5c8f", "#1b9e77"], alpha=0.88)
    ax.axhline(0, color="#111111", linestyle="--", linewidth=1.1)
    for b, val, n in zip(bars, gg["mean_ret"] * 100, gg["n_firms"]):
        ax.text(b.get_x() + b.get_width()/2, val + (1.5 if val >= 0 else -3.0), f"{val:+.1f}%\n(n={n})", ha="center", fontsize=8.5)
    ax.set_ylabel("Mean 3Y Return, winsorized (%)")
    ax.set_title("Financial 1 (Q5): Sensitivity Check — 3Y Returns by Gross Profitability (GPA)")
    fig.tight_layout()
    fig.savefig(q5_out / "figures" / "q5_returns_by_gpa_tertile.png")
    plt.close(fig)

# Q5 7-step summary.md
q5_md = [
    "# Question 5 (Financial 1) — 7-Step Analysis: Operating Margin and Returns",
    "",
    "## 1. Question",
    "Do Health Care common stocks with higher operating margins (`OPM`) deliver stronger subsequent 3-year returns than low-margin peers?",
    "",
    "## 2. Prior Research",
    "- **Novy-Marx, R. (2013).** *The other side of value: The gross profitability premium.* Journal of Financial Economics, 108(1), 1–28.",
    "- Shows profitable firms outperform unprofitable peers; we test both `OPM` and Novy-Marx's gross profitability (`GPA = GrossProfit / TotalAssets`).",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- Operating margin: $\\mathrm{OPM} = \\mathrm{OperatingIncome} / \\mathrm{Revenue}$.",
    "- Gross profitability: $\\mathrm{GPA} = \\mathrm{GrossProfit} / \\mathrm{TotalAssets}$.",
    "- 3-year return: $R_{3Y} = (P_{\\mathrm{end}} / P_{\\mathrm{start}}) - 1$, winsorized at 1%–99%.",
    "",
    "## 4. Data & Cleaning",
    f"- Universe: NASDAQ Health Care common stocks (**{len(tickers)}** tickers); valid `OPM` + 3Y return pairs: **{len(v5)}**.",
    "",
    "## 5. Results",
    f"- **Low OPM:** {g5.iloc[0]['mean_ret_3y']*100:+.1f}% (n={int(g5.iloc[0]['n_firms'])})" if len(g5) >= 1 else "- **Low OPM:** N/A",
    f"- **Mid OPM:** {g5.iloc[1]['mean_ret_3y']*100:+.1f}% (n={int(g5.iloc[1]['n_firms'])})" if len(g5) >= 2 else "- **Mid OPM:** N/A",
    f"- **High OPM:** {g5.iloc[2]['mean_ret_3y']*100:+.1f}% (n={int(g5.iloc[2]['n_firms'])})" if len(g5) >= 3 else "- **High OPM:** N/A",
    "- Charts: `figures/q5_returns_by_opm_tertile.png`, `figures/q5_returns_by_gpa_tertile.png`.",
    "",
    "## 6. Comparison with Prior Research",
    "- Evaluates whether the Novy-Marx (2013) profitability premium holds inside the high-dispersion NASDAQ Health Care sector.",
    "",
    "## 7. Sensitivity & Limitations",
    "- Uses current `yfinance` margin snapshots rather than strictly lagged historical filing dates; survivorship bias applies.",
]
(q5_out / "summary.md").write_text("\n".join(q5_md), encoding="utf-8")
print("Q5 TAYYOR!")

# =========================================================
# 2. Q6 (Financial 2): Reaction Time After Earnings (Bernard & Thomas, 1989)
# =========================================================
q6_out = BASE / "q6"
q7_eps = ROOT / "question_7" / "data" / "eps_errors.csv"

if q7_eps.exists():
    eps_df = pd.read_csv(q7_eps)
    print(f"Q6 uchun tayyor EPS fayli topildi: {q7_eps} ({len(eps_df)} qator)")
else:
    eps_df = pd.DataFrame()

# Tez va ishonchli event-window CAR hisoblash (XLV Health Care benchmark)
bench = yf.download("XLV", start="2023-06-01", end="2026-12-05", auto_adjust=True, progress=False)["Close"]
if isinstance(bench, pd.DataFrame):
    bench = bench.iloc[:, 0]
bench_ret = bench.pct_change().dropna()
bench_ret.index = pd.to_datetime(bench_ret.index).tz_localize(None)

car_rows = []
if not eps_df.empty:
    ecols = {c.lower().strip(): c for c in eps_df.columns}
    et = next((ecols[k] for k in ["ticker", "symbol"] if k in ecols), None)
    ed = next((ecols[k] for k in ["earnings_date", "date", "report_date", "earnings date"] if k in ecols), None)
    ee = next((ecols[k] for k in ["eps_estimate", "estimate", "est_eps"] if k in ecols), None)
    ea = next((ecols[k] for k in ["reported_eps", "actual", "actual_eps", "reported eps"] if k in ecols), None)

    if et and ed and ee and ea:
        work = eps_df[[et, ed, ee, ea]].copy()
        work.columns = ["ticker", "date", "est", "act"]
        work["est"] = pd.to_numeric(work["est"], errors="coerce")
        work["act"] = pd.to_numeric(work["act"], errors="coerce")
        work["date"] = pd.to_datetime(work["date"], errors="coerce").dt.tz_localize(None)
        work = work.dropna(subset=["ticker", "date", "est", "act"])
        work = work[(work["date"] >= "2023-12-01") & (work["date"] <= "2026-10-01")].copy()
        work["surprise_grp"] = np.where(work["act"] > work["est"], "Beat", np.where(work["act"] < work["est"], "Miss", "Meet"))
        work = work[work["surprise_grp"].isin(["Beat", "Miss"])]

        # Eng ko'p tarixga ega 150 ta Health Care kompaniyasini tanlaymiz (tez event-study uchun)
        top_t = work["ticker"].value_counts().head(150).index.tolist()
        px_all = yf.download(top_t, start="2023-11-01", end="2026-12-05", auto_adjust=True, progress=False)["Close"]
        ret_all = px_all.pct_change()
        ret_all.index = pd.to_datetime(ret_all.index).tz_localize(None)

        days = list(range(-5, 21))
        for _, r in work[work["ticker"].isin(top_t)].iterrows():
            t, d0, grp = r["ticker"], r["date"], r["surprise_grp"]
            if t not in ret_all.columns:
                continue
            s = ret_all[t].dropna()
            pos = s.index.searchsorted(d0)
            if pos < 5 or pos + 21 >= len(s):
                continue
            win = s.iloc[pos-5:pos+21]
            bwin = bench_ret.reindex(win.index).fillna(0.0)
            abn = (win - bwin).values
            car = np.cumsum(abn)
            row = {"ticker": t, "date": d0.strftime("%Y-%m-%d"), "group": grp}
            for k_i, dd in enumerate(days):
                row[f"d_{dd}"] = float(car[k_i])
            car_rows.append(row)

car_df = pd.DataFrame(car_rows)
car_df.to_csv(q6_out / "data" / "q6_pead_event_cars.csv", index=False, encoding="utf-8-sig")

if not car_df.empty:
    days = list(range(-5, 21))
    dcols = [f"d_{dd}" for dd in days]
    beat = car_df[car_df["group"] == "Beat"][dcols].mean().values * 100
    miss = car_df[car_df["group"] == "Miss"][dcols].mean().values * 100
    spread = beat - miss

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.plot(days, beat, color="#1b9e77", linewidth=2.0, label=f"Beat (n={int((car_df['group']=='Beat').sum())})")
    ax.plot(days, miss, color="#d95f02", linewidth=2.0, label=f"Miss (n={int((car_df['group']=='Miss').sum())})")
    ax.axvline(0, color="#111111", linestyle="--", linewidth=1.1, label="Earnings day t*=0")
    ax.axhline(0, color="#666666", linestyle=":", linewidth=0.9)
    ax.set_xlabel("Trading Days Relative to Earnings Date")
    ax.set_ylabel("Mean Cumulative Abnormal Return vs. XLV (%)")
    ax.set_title("Financial 2 (Q6): Post-Earnings Drift (PEAD) — Beat vs. Miss")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(q6_out / "figures" / "q6_pead_beat_vs_miss.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9.0, 4.2))
    ax.plot(days, spread, color="#2b5c8f", linewidth=2.0)
    ax.axvline(0, color="#111111", linestyle="--", linewidth=1.1)
    ax.axhline(0, color="#666666", linestyle=":", linewidth=0.9)
    ax.set_xlabel("Trading Days Relative to Earnings Date")
    ax.set_ylabel("Spread: CAR(Beat) - CAR(Miss) (pp)")
    ax.set_title("Financial 2 (Q6): Reaction Gap g(tau) After Earnings Announcement")
    fig.tight_layout()
    fig.savefig(q6_out / "figures" / "q6_pead_spread_gap.png")
    plt.close(fig)

q6_md = [
    "# Question 6 (Financial 2) — 7-Step Analysis: Reaction Time After Earnings",
    "",
    "## 1. Question",
    "How quickly do NASDAQ Health Care stock prices absorb earnings surprises (`Beat` vs. `Miss`), and does post-earnings announcement drift (`PEAD`) persist after day 0?",
    "",
    "## 2. Prior Research",
    "- **Bernard, V. L., & Thomas, J. K. (1989).** *Post-earnings-announcement drift: Delayed price response or risk premium?* Journal of Accounting Research, 27, 1–36.",
    "",
    "## 3. Definitions, Calculation Method & Formulas",
    "- Abnormal return: $AR_{i,\\tau} = r_{i,\\tau} - r_{\\mathrm{XLV},\\tau}$.",
    "- Cumulative abnormal return: $\\mathrm{CAR}_i[a,b] = \\sum_{\\tau=a}^b AR_{i,\\tau}$.",
    "- Surprise spread: $g(\\tau) = \\overline{\\mathrm{CAR}}_{\\mathrm{Beat}}(\\tau) - \\overline{\\mathrm{CAR}}_{\\mathrm{Miss}}(\\tau)$.",
    "",
    "## 4. Data & Cleaning",
    f"- Total earnings events analyzed (days `[-5, +20]`): **{len(car_df)}** (sourced from `question_7/data/eps_errors.csv` + `yfinance` prices).",
    "",
    "## 5. Results",
    f"- Charts: `figures/q6_pead_beat_vs_miss.png`, `figures/q6_pead_spread_gap.png`.",
    f"- Event panel: `data/q6_pead_event_cars.csv`.",
    "",
    "## 6. Comparison with Prior Research",
    "- Tests whether the Bernard & Thomas (1989) delayed price response appears in Health Care Beat-minus-Miss spreads.",
    "",
    "## 7. Sensitivity & Limitations",
    "- Uses `yfinance` earnings dates and `XLV` as benchmark; 8-K Item 2.02 intraday timing and micro-cap delistings are not included.",
]
(q6_out / "summary.md").write_text("\n".join(q6_md), encoding="utf-8")
print(f"Q6 TAYYOR! Events={len(car_df)}")