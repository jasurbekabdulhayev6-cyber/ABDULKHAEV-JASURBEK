from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(".")
panel_path = ROOT / "data" / "processed" / "common1_market_cap_panel.csv"
out_path = ROOT / "data" / "processed" / "common2_sector_monthly.csv"

df = pd.read_csv(panel_path)
cols = {c.lower(): c for c in df.columns}

date_col = next((cols[k] for k in ["date", "dt", "timestamp"] if k in cols), None)
sec_col = next((cols[k] for k in ["sector", "gics_sector"] if k in cols), None)
ret_col = next((cols[k] for k in ["ret", "return", "daily_ret", "r"] if k in cols), None)
cap_col = next((cols[k] for k in ["cap", "market_cap", "mkt_cap", "prev_cap"] if k in cols), None)
ticker_col = next((cols[k] for k in ["ticker", "symbol"] if k in cols), None)

if not (date_col and sec_col and ret_col):
    raise ValueError(f"Panel columns not matched. Found: {list(df.columns)}")

df[date_col] = pd.to_datetime(df[date_col])
df = df.sort_values([ticker_col, date_col] if ticker_col else [date_col]).copy()
df = df[df[sec_col].notna() & (df[sec_col].astype(str).str.strip().str.lower() != "unknown")].copy()

if cap_col:
    df["w_prev"] = df.groupby(ticker_col)[cap_col].shift(1) if ticker_col else df[cap_col].shift(1)
    df["w_prev"] = df["w_prev"].fillna(df[cap_col])
    df["weighted_ret"] = df["w_prev"] * df[ret_col]
    grp = df.groupby([sec_col, date_col], as_index=False).agg(
        weighted_ret=("weighted_ret", "sum"),
        w_sum=("w_prev", "sum"),
    )
    grp["r_s"] = np.where(grp["w_sum"] > 0, grp["weighted_ret"] / grp["w_sum"], 0.0)
else:
    grp = df.groupby([sec_col, date_col], as_index=False).agg(r_s=(ret_col, "mean"))

grp["month"] = grp[date_col].dt.to_period("M").astype(str)
monthly = (
    grp.groupby(["month", sec_col], as_index=False)["r_s"]
    .agg(ret_m=lambda s: float(np.prod(1.0 + s.to_numpy()) - 1.0))
)
monthly = monthly.rename(columns={sec_col: "sector"})
monthly["cum_ret"] = monthly.groupby("sector")["ret_m"].transform(lambda s: (1.0 + s).prod() - 1.0)
monthly.to_csv(out_path, index=False)
print("CREATED:", out_path, "rows=", len(monthly))