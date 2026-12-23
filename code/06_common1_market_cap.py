from pathlib import Path
import pandas as pd
import numpy as np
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

hist_files = [
    p for p in ROOT.rglob("*")
    if p.is_file() and any(k in p.name.lower() for k in ["price", "close", "history", "cap_panel", "rank"])
    and p.suffix.lower() in {".csv", ".parquet", ".gz"}
]
print("Topilgan tarixiy fayllar:", [str(p.relative_to(ROOT)) for p in hist_files])

info = pd.read_csv(RAW / "nasdaq_company_info.csv", dtype={"Ticker": str, "Sector": str, "Industry": str})
info["Ticker"] = info["Ticker"].astype(str).str.strip()
info["Sector"] = info["Sector"].fillna("Unknown").astype(str).str.strip()
info["MarketCap_num"] = pd.to_numeric(info["MarketCap"], errors="coerce")

valid = info[info["MarketCap_num"].notna() & (info["MarketCap_num"] > 0)].copy()
valid["rank_snapshot"] = valid["MarketCap_num"].rank(ascending=False, method="min").astype(int)

top30 = valid.nsmallest(30, "rank_snapshot")[["rank_snapshot", "Ticker", "ShortName", "Sector", "Industry", "MarketCap_num"]]
top30.to_csv(PROC / "common1_top30_snapshot.csv", index=False, encoding="utf-8-sig")

sector_snap = (
    valid.groupby("Sector", as_index=False)
    .agg(
        n_firms=("Ticker", "count"),
        top30_count=("Ticker", lambda s: int(s.isin(set(top30["Ticker"])).sum())),
        total_mcap_b=("MarketCap_num", lambda s: float(s.sum() / 1e9)),
        median_mcap_b=("MarketCap_num", lambda s: float(s.median() / 1e9)),
    )
    .sort_values("total_mcap_b", ascending=False)
)
sector_snap.to_csv(PROC / "common1_sector_snapshot.csv", index=False, encoding="utf-8-sig")

summary = pd.DataFrame([{
    "total_rows_info": len(info),
    "valid_mcap_firms": len(valid),
    "missing_or_nonpos_mcap": int(len(info) - len(valid)),
    "top30_healthcare_count": int((top30["Sector"].str.contains("Health", case=False, na=False)).sum()),
    "historical_start_end_available": bool(len(hist_files) > 0),
}])
summary.to_csv(PROC / "common1_snapshot_summary.csv", index=False, encoding="utf-8-sig")

plot_df = sector_snap.head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 5), dpi=200)
ax.barh(plot_df["Sector"], plot_df["total_mcap_b"], color="#2b5c8f")
ax.set_xlabel("Jami bozor kapitallashuvi (mlrd USD, kesma)", fontsize=12)
ax.set_title("Common 1 (Kesma): Top-10 NASDAQ sektori bozor kapitallashuvi bo'yicha", fontsize=12)
ax.tick_params(axis="both", labelsize=11)
fig.text(0.01, 0.01, f"Manba: data/raw/nasdaq_company_info.csv | n={len(valid)} kompaniya (boshlanish/yakun tarixi yo'q)", fontsize=9)
plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.savefig(FIGS / "fig01_common1_sector_snapshot.png", dpi=200, facecolor="white")
plt.close()

print(summary.to_string(index=False))
print("\nTop-30 sektorlar kesimi:")
print(top30["Sector"].value_counts().to_string())
