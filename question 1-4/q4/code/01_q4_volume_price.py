from pathlib import Path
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
    "- Market-adjusted CAR: $\text{CAR}_{[a,b]} = \sum_{\tau=a}^{b} (r_{i,\tau} - r_{\text{IXIC},\tau})$.",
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
(OUT / "summary.md").write_text("\n".join(md), encoding="utf-8")
print("Q4 TAYYOR!")
