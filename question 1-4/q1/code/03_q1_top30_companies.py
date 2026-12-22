from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

ROOT = Path(".")
OUT = ROOT / "question 1-4" / "q1"
DATA, FIG = OUT / "data", OUT / "figures"
DATA.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA / "q1_market_cap_ranks.csv")
df["cap_end"] = pd.to_numeric(df["cap_end"], errors="coerce")
df = df.dropna(subset=["cap_end"]).copy()

# Eng yirik 100 ta nomzodni tekshiramiz (Top-30 start va end to'liq qamrab olinadi)
cand = df.sort_values("cap_end", ascending=False).head(100).copy()
tickers = cand["ticker"].tolist()

px = yf.download(tickers, start="2023-11-20", end="2026-12-05", auto_adjust=True, progress=False)["Close"]
p_start_map, p_end_map = {}, {}
for t in tickers:
    if t in px.columns:
        s = px[t].dropna()
        if len(s) >= 20:
            p_start_map[t] = float(s.iloc[:5].mean())
            p_end_map[t] = float(s.iloc[-5:].mean())

cand["p_start"] = cand["ticker"].map(p_start_map)
cand["p_end"] = cand["ticker"].map(p_end_map)
cand = cand.dropna(subset=["p_start", "p_end"]).copy()
cand["cap_start_est"] = cand["cap_end"] * (cand["p_start"] / cand["p_end"])

cand["rank_start"] = cand["cap_start_est"].rank(ascending=False, method="min").astype(int)
cand["rank_end"] = cand["cap_end"].rank(ascending=False, method="min").astype(int)
cand["rank_change"] = cand["rank_start"] - cand["rank_end"]  # + bo'lsa ko'tarilgan

top30_start = set(cand.nsmallest(30, "rank_start")["ticker"])
top30_end = set(cand.nsmallest(30, "rank_end")["ticker"])
union_top = cand[cand["ticker"].isin(top30_start | top30_end)].copy()

def status_fn(t):
    if t in top30_start and t in top30_end:
        return "Survivor"
    if t in top30_end:
        return "Newcomer"
    return "Dropped Out"

union_top["status"] = union_top["ticker"].apply(status_fn)
union_top = union_top.sort_values("rank_end")
union_top.to_csv(DATA / "q1_top30_company_comparison.csv", index=False, encoding="utf-8-sig")

n_surv = int((union_top["status"] == "Survivor").sum())
n_new = int((union_top["status"] == "Newcomer").sum())
n_drop = int((union_top["status"] == "Dropped Out").sum())

# Chan et al. (2003) permutation check (1,000 shuffles)
obs_abs = float((cand["rank_end"] - cand["rank_start"]).abs().mean())
rng = np.random.default_rng(42)
perms = [float(np.mean(np.abs(rng.permutation(cand["rank_end"].values) - cand["rank_start"].values))) for _ in range(1000)]
perm_mean = float(np.mean(perms))
p_val = float(np.mean([x <= obs_abs for x in perms]))

# Grafik: Top-30 kompaniyalar dumbbell grafigi (Start Rank -> End Rank)
plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

plot_df = union_top.sort_values("rank_end", ascending=False).copy()
fig, ax = plt.subplots(figsize=(10, max(7.5, 0.28 * len(plot_df) + 1.8)))
y = np.arange(len(plot_df))

for i, (_, r) in enumerate(plot_df.iterrows()):
    color = "#1b9e77" if r["status"] == "Survivor" else ("#d95f02" if r["status"] == "Newcomer" else "#7570b3")
    ax.plot([r["rank_start"], r["rank_end"]], [i, i], color=color, alpha=0.65, linewidth=1.8)

ax.scatter(plot_df["rank_start"], y, color="#2b5c8f", s=34, zorder=3, label="Start Rank (~Dec 2023)")
ax.scatter(plot_df["rank_end"], y, color="#d95f02", s=34, zorder=3, label="End Rank (Dec 2026)")
ax.axvline(30.5, color="#111111", linestyle="--", linewidth=1.1, label="Top-30 Cutoff")

ax.set_yticks(y)
ax.set_yticklabels([f"{r['ticker']} ({r['status'][0]})" for _, r in plot_df.iterrows()], fontsize=8)
ax.invert_xaxis()  # 1-o'rin o'ngda emas, chapda bo'lishi uchun
ax.set_xlabel("Market-Cap Rank (1 = Largest)")
ax.set_title(f"Common 1 (Q1): Top-30 Start vs. End Company Ranks\nSurvivors={n_surv}, Newcomers={n_new}, Dropped Out={n_drop}")
ax.legend(frameon=False, loc="lower left", fontsize=8.5)
fig.tight_layout()
fig.savefig(FIG / "q1_top30_company_rank_comparison.png")
plt.close(fig)

# summary.md ga qo'shish
md_path = OUT / "summary.md"
extra = (
    f"\n\n## Top-30 Company-Level Comparison (~Dec 2023 vs. Dec 2026)\n"
    f"- **Survivors (in both Top-30):** {n_surv}\n"
    f"- **Newcomers (entered Top-30):** {n_new}\n"
    f"- **Dropped Out (left Top-30):** {n_drop}\n"
    f"- **Observed mean |rank move| (Top-100 pool):** {obs_abs:.2f}\n"
    f"- **1,000-shuffle random baseline:** {perm_mean:.2f} (empirical p-value: **{p_val:.4f}**)\n"
    f"- **Company-level chart:** `figures/q1_top30_company_rank_comparison.png`\n"
    f"- **Company-level table:** `data/q1_top30_company_comparison.csv`\n"
)
txt = md_path.read_text(encoding="utf-8") if md_path.exists() else ""
if "Top-30 Company-Level Comparison" not in txt:
    md_path.write_text(txt + extra, encoding="utf-8")

print(f"TAYYOR! Survivors={n_surv}, Newcomers={n_new}, Dropped={n_drop}, obs={obs_abs:.2f}, perm={perm_mean:.2f}")