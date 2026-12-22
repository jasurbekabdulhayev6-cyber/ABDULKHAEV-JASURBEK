from pathlib import Path
import time
import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path.cwd()
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
FIGS = ROOT / "figures"
PROC.mkdir(parents=True, exist_ok=True)
FIGS.mkdir(parents=True, exist_ok=True)

info = pd.read_csv(RAW / "nasdaq_company_info.csv", dtype={"Ticker": str, "Sector": str, "Industry": str})
info["Ticker"] = info["Ticker"].astype(str).str.strip()
info["Sector"] = info["Sector"].fillna("Unknown").astype(str).str.strip()
info["MarketCap_now"] = pd.to_numeric(info["MarketCap"], errors="coerce")

valid_info = info[info["MarketCap_now"].notna() & (info["MarketCap_now"] > 0)].copy()
tickers = valid_info["Ticker"].dropna().unique().tolist()
print(f"Downloading historical prices for {len(tickers)} tickers...")

# Download in batches to avoid timeouts
batch_size = 200
close_frames = []
for i in range(0, len(tickers), batch_size):
    batch = tickers[i : i + batch_size]
    print(f"Batch {i // batch_size + 1}/{(len(tickers) - 1) // batch_size + 1} ({len(batch)} tickers)...")
    try:
        data = yf.download(
            batch,
            start="2023-11-01",
            end="2026-12-05",
            auto_adjust=False,
            progress=False,
            threads=True,
        )
        if data is not None and not data.empty:
            if isinstance(data.columns, pd.MultiIndex):
                if "Close" in data.columns.get_level_values(0):
                    c = data["Close"].copy()
                else:
                    continue
            else:
                if "Close" in data.columns and len(batch) == 1:
                    c = data[["Close"]].rename(columns={"Close": batch[0]})
                else:
                    continue
            close_frames.append(c)
    except Exception as e:
        print(f"  Batch failed: {e}")
    time.sleep(0.5)

prices = pd.concat(close_frames, axis=1)
prices = prices.loc[:, ~prices.columns.duplicated()]
prices.index = pd.to_datetime(prices.index)
prices = prices.sort_index()

# Restrict to main window 2023-12-01 to 2026-11-30
win = prices.loc["2023-12-01":"2026-11-30"]
if win.empty:
    raise RuntimeError("No trading days found between 2023-12-01 and 2026-11-30.")

start_20 = win.iloc[:20].mean(axis=0)
end_20 = win.iloc[-20:].mean(axis=0)
start_1d = win.iloc[0]
end_1d = win.iloc[-1]

panel = valid_info[["Ticker", "ShortName", "Sector", "Industry", "MarketCap_now"]].copy()
panel["price_start_20d"] = panel["Ticker"].map(start_20)
panel["price_end_20d"] = panel["Ticker"].map(end_20)
panel["price_start_1d"] = panel["Ticker"].map(start_1d)
panel["price_end_1d"] = panel["Ticker"].map(end_1d)

# Approximate historical market cap using current MarketCap and split-adjusted price ratio
# (Shares assumed constant on split-adjusted basis; note as approximation if EDGAR shares not merged yet)
panel["cap_end_20d"] = panel["MarketCap_now"]
panel["cap_start_20d"] = panel["MarketCap_now"] * (panel["price_start_20d"] / panel["price_end_20d"])
panel["cap_end_1d"] = panel["MarketCap_now"] * (panel["price_end_1d"] / panel["price_end_20d"])
panel["cap_start_1d"] = panel["MarketCap_now"] * (panel["price_start_1d"] / panel["price_end_20d"])

panel.to_csv(PROC / "common1_market_cap_panel.csv", index=False, encoding="utf-8-sig")
print("Saved data/processed/common1_market_cap_panel.csv")

def run_common1(df: pd.DataFrame, top_k: int = 30, use_1d: bool = False, min_price: float = 1.0, n_perm: int = 1000, seed: int = 42):
    cs = "cap_start_1d" if use_1d else "cap_start_20d"
    ce = "cap_end_1d" if use_1d else "cap_end_20d"
    ps = "price_start_1d" if use_1d else "price_start_20d"

    sub = df[df[ps].notna() & (df[ps] >= min_price)].copy()
    sub = sub[sub[cs].notna() & (sub[cs] > 0) & sub[ce].notna() & (sub[ce] > 0)].copy()

    sub["rank_start"] = sub[cs].rank(ascending=False, method="min")
    sub["rank_end"] = sub[ce].rank(ascending=False, method="min")
    sub["abs_rank_change"] = (sub["rank_start"] - sub["rank_end"]).abs()

    top_start = set(sub.nsmallest(top_k, "rank_start")["Ticker"])
    top_end = set(sub.nsmallest(top_k, "rank_end")["Ticker"])
    retained = len(top_start & top_end)

    sector_moves = (
        sub.groupby("Sector", as_index=False)
        .agg(n_stocks=("Ticker", "count"), mean_abs_rank_change=("abs_rank_change", "mean"))
        .sort_values("mean_abs_rank_change", ascending=False)
    )

    growth = (sub[ce] / sub[cs]).to_numpy()
    start_caps = sub[cs].to_numpy()
    tickers_arr = sub["Ticker"].to_numpy()
    rng = np.random.default_rng(seed)
    perm_ret = np.empty(n_perm, dtype=int)
    for b in range(n_perm):
        sim_end = start_caps * rng.permutation(growth)
        sim_top_end = set(tickers_arr[np.argsort(-sim_end)[:top_k]])
        perm_ret[b] = len(top_start & sim_top_end)

    return {
        "top_k": top_k,
        "retained": retained,
        "n_stocks": len(sub),
        "overall_mean_abs_rank_change": float(sub["abs_rank_change"].mean()),
        "perm_mean": float(perm_ret.mean()),
        "perm_p025": float(np.percentile(perm_ret, 2.5)),
        "perm_p975": float(np.percentile(perm_ret, 97.5)),
        "sub": sub,
        "sector_moves": sector_moves,
        "top_start": top_start,
        "top_end": top_end,
    }

main_res = run_common1(panel, top_k=30, use_1d=False, min_price=1.0, n_perm=1000)
main_res["sub"].to_csv(PROC / "common1_rank_changes.csv", index=False, encoding="utf-8-sig")
main_res["sector_moves"].to_csv(PROC / "common1_sector_moves.csv", index=False, encoding="utf-8-sig")

newcomers = main_res["sub"][
    main_res["sub"]["Ticker"].isin(main_res["top_end"] - main_res["top_start"])
][["Ticker", "ShortName", "Sector", "rank_start", "rank_end", "abs_rank_change"]].sort_values("rank_end")
newcomers.to_csv(PROC / "common1_top30_newcomers.csv", index=False, encoding="utf-8-sig")

sens_rows = []
for name, kw in [
    ("main_top30_20d_p1", dict(top_k=30, use_1d=False, min_price=1.0)),
    ("sens_top20", dict(top_k=20, use_1d=False, min_price=1.0)),
    ("sens_top50", dict(top_k=50, use_1d=False, min_price=1.0)),
    ("sens_1day_cap", dict(top_k=30, use_1d=True, min_price=1.0)),
    ("sens_price_5usd", dict(top_k=30, use_1d=False, min_price=5.0)),
]:
    r = run_common1(panel, n_perm=1000, **kw)
    sens_rows.append({
        "spec": name,
        "n_stocks": r["n_stocks"],
        "retained": r["retained"],
        "perm_mean": round(r["perm_mean"], 2),
        "perm_p025": round(r["perm_p025"], 2),
        "perm_p975": round(r["perm_p975"], 2),
        "mean_abs_rank_change": round(r["overall_mean_abs_rank_change"], 2),
    })
sens_df = pd.DataFrame(sens_rows)
sens_df.to_csv(PROC / "common1_sensitivity.csv", index=False, encoding="utf-8-sig")

# Figure 1: Slope chart
union_t = main_res["top_start"] | main_res["top_end"]
slope_df = main_res["sub"][main_res["sub"]["Ticker"].isin(union_t)].copy()
fig, ax = plt.subplots(figsize=(8, 5), dpi=200)
for _, row in slope_df.iterrows():
    is_surv = (row["Ticker"] in main_res["top_start"]) and (row["Ticker"] in main_res["top_end"])
    ax.plot(
        [0, 1],
        [row["rank_start"], row["rank_end"]],
        color="#1f77b4" if is_surv else "#d62728",
        alpha=0.85 if is_surv else 0.65,
        linewidth=1.6 if is_surv else 1.2,
    )
ax.invert_yaxis()
ax.set_xticks([0, 1])
ax.set_xticklabels(["Start (20d avg)", "End (20d avg)"], fontsize=12)
ax.set_ylabel("Market-cap rank (lower = larger)", fontsize=12)
ax.set_title("Common 1: Top-30 NASDAQ rank transitions (blue = retained, red = shifted)", fontsize=12)
ax.grid(axis="y", linestyle="--", alpha=0.4)
fig.text(0.01, 0.01, f"Source: yfinance + nasdaq_company_info.csv | 2023-12-01 to 2026-11-30 | N={main_res['retained']}/30 retained", fontsize=9)
plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.savefig(FIGS / "fig01_top30_slope.png", dpi=200, facecolor="white")
plt.close()

# Figure 2: Sector rank moves
sm = main_res["sector_moves"].head(12).iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 5), dpi=200)
ax.barh(sm["Sector"], sm["mean_abs_rank_change"], color="#2b5c8f")
ax.axvline(main_res["overall_mean_abs_rank_change"], color="#d62728", linestyle="--", linewidth=1.8, label="All-stock mean")
ax.set_xlabel("Mean absolute rank change (ranks)", fontsize=12)
ax.set_title("Common 1: Average rank movement by sector", fontsize=12)
ax.tick_params(axis="both", labelsize=11)
ax.legend(fontsize=11)
fig.text(0.01, 0.01, f"Source: yfinance + nasdaq_company_info.csv | 2023-12-01 to 2026-11-30 | n={main_res['n_stocks']} stocks", fontsize=9)
plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.savefig(FIGS / "fig02_sector_rank_moves.png", dpi=200, facecolor="white")
plt.close()

print("\n=== SENSITIVITY SUMMARY ===")
print(sens_df.to_string(index=False))
print("\n=== SECTOR MOVES ===")
print(main_res["sector_moves"].to_string(index=False))
print("\n=== TOP-30 NEWCOMERS ===")
print(newcomers.to_string(index=False))
