from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(".")
OUT_DIR = ROOT / "reports" / "common2"
(OUT_DIR / "data").mkdir(parents=True, exist_ok=True)
(ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)

panel = pd.read_csv(ROOT / "data" / "processed" / "common1_market_cap_panel.csv")
panel = panel[panel["Sector"].notna() & (panel["Sector"].astype(str).str.strip().str.lower() != "unknown")].copy()

# Period return proxy from 20d-averaged start/end prices (fallback to cap ratio)
if {"price_start_20d", "price_end_20d"}.issubset(panel.columns):
    panel["ret_period"] = panel["price_end_20d"] / panel["price_start_20d"] - 1.0
else:
    panel["ret_period"] = panel["cap_end_20d"] / panel["cap_start_20d"] - 1.0

panel["w_start"] = panel["cap_start_20d"].clip(lower=0)

sec = (
    panel.groupby("Sector", as_index=False)
    .apply(
        lambda g: pd.Series({
            "n_stocks": len(g),
            "cap_weighted_ret": np.average(g["ret_period"], weights=g["w_start"]) if g["w_start"].sum() > 0 else g["ret_period"].mean(),
            "equal_weighted_ret": g["ret_period"].mean(),
            "cap_start_sum": g["cap_start_20d"].sum(),
            "cap_end_sum": g["cap_end_20d"].sum(),
        }),
        include_groups=False,
    )
)

mean_cr = sec["cap_weighted_ret"].mean()
denom = float(((sec["cap_weighted_ret"] - mean_cr) ** 2).sum())
sec["gap_share"] = ((sec["cap_weighted_ret"] - mean_cr) ** 2) / denom if denom > 0 else 0.0
sec["dispersion_contrib"] = (sec["cap_weighted_ret"] - mean_cr) ** 2
disp_cross = float(np.sqrt(sec["dispersion_contrib"].mean()))

sec = sec.sort_values("cap_weighted_ret", ascending=False)
sec.to_csv(ROOT / "data" / "processed" / "common2_sector_summary.csv", index=False)
sec.to_csv(OUT_DIR / "data" / "common2_sector_summary.csv", index=False)

# Create a 2-period monthly-compatible placeholder only if needed by 08 script
rows = []
for m, col in [("t_start", "cap_start_20d"), ("t_end", "cap_end_20d")]:
    for _, r in sec.iterrows():
        ret_m = 0.0 if m == "t_start" else float(r["cap_weighted_ret"])
        rows.append({"month": m, "sector": r["Sector"], "ret_m": ret_m, "cum_ret": ret_m})
pd.DataFrame(rows).to_csv(ROOT / "data" / "processed" / "common2_sector_monthly.csv", index=False)

print(f"DONE. Cross-sector dispersion (period proxy): {disp_cross:.4f}, sectors={len(sec)}")