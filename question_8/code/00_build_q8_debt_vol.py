from pathlib import Path
import time
import numpy as np
import pandas as pd
import yfinance as yf

ROOT = Path(".")
info_path = ROOT / "data" / "raw" / "nasdaq_company_info.csv"
panel_path = ROOT / "data" / "processed" / "common1_market_cap_panel.csv"
common_path = ROOT / "data" / "raw" / "nasdaq_common_tickers.csv"
fin_path = ROOT / "data" / "raw" / "nasdaq_annual_financials.csv"

out_dir = ROOT / "question_8" / "data"
out_dir.mkdir(parents=True, exist_ok=True)
out_csv = out_dir / "debt_vol.csv"

# 1. Kompaniya ma'lumotlari (Sector + haqiqiy Industry)
info = pd.read_csv(info_path if info_path.exists() else panel_path)
cols = {c.lower().strip(): c for c in info.columns}
c_t = next((cols[k] for k in ["ticker", "symbol"] if k in cols), None)
c_s = next((cols[k] for k in ["sector", "gics_sector"] if k in cols), None)
c_i = next((cols[k] for k in ["industry", "hc_industry"] if k in cols), None)
c_m = next((cols[k] for k in ["marketcap_now", "market_cap", "marketcap", "cap_end_20d"] if k in cols), None)

hc = info[info[c_s].astype(str).str.lower().str.contains("health", na=False)].copy()
hc[c_t] = hc[c_t].astype(str).str.strip().str.upper()

# Oddiy aksiyalar ro'yxati bilan filtrlash (warrant/right/unit/preferred olib tashlash)
if common_path.exists():
    ct = pd.read_csv(common_path)
    ct_cols = {c.lower().strip(): c for c in ct.columns}
    ct_t = next((ct_cols[k] for k in ["ticker", "symbol"] if k in ct_cols), ct.columns[0])
    valid_tickers = set(ct[ct_t].dropna().astype(str).str.strip().str.upper())
    hc = hc[hc[c_t].isin(valid_tickers)].copy()

hc["industry_clean"] = hc[c_i].fillna("Unknown").astype(str).str.strip() if c_i else "Unknown"
hc = hc[hc["industry_clean"].str.lower() != "unknown"].copy()

if c_m:
    hc[c_m] = pd.to_numeric(hc[c_m], errors="coerce")
    hc = hc.sort_values(c_m, ascending=False)

# Eng yirik 150 ta Health Care oddiy aksiyasi (butun sektor uchun 'head(150)' ni olib tashlash mumkin)
hc = hc.drop_duplicates(subset=[c_t]).head(150)
print(f"Tanlangan Health Care oddiy aksiyalari: {len(hc)}")

# 2. annual_financials ichida liabilities/equity bo'lsa, oldindan olish
fin_map = {}
if fin_path.exists():
    fin = pd.read_csv(fin_path)
    fcols = {c.lower().strip(): c for c in fin.columns}
    ft = next((fcols[k] for k in ["ticker", "symbol"] if k in fcols), None)
    fl = next((fcols[k] for k in ["total_liabilities", "totalliabilities", "liabilities"] if k in fcols), None)
    fe = next((fcols[k] for k in ["equity", "stockholders_equity", "total_equity", "totalequity"] if k in fcols), None)
    if ft and fl and fe:
        fin = fin.dropna(subset=[ft]).copy()
        fin[ft] = fin[ft].astype(str).str.strip().str.upper()
        if "fiscal_year" in fcols or "date" in fcols:
            fin = fin.sort_values(fcols.get("fiscal_year") or fcols.get("date"))
        fin = fin.drop_duplicates(subset=[ft], keep="last")
        for _, r in fin.iterrows():
            fin_map[r[ft]] = (pd.to_numeric(r[fl], errors="coerce"), pd.to_numeric(r[fe], errors="coerce"))

# 3. ^IXIC (Nasdaq Composite) >=10% drawdown kunlari
ixic = yf.download("^IXIC", start="2023-11-01", end="2026-12-01", auto_adjust=True, progress=False)
ixic_close = ixic["Close"].squeeze().dropna()
dd = (ixic_close - ixic_close.cummax()) / ixic_close.cummax()
drop_dates = set(dd[dd <= -0.10].index.strftime("%Y-%m-%d"))

rows = []
for _, r in hc.iterrows():
    t = r[c_t]
    ind = r["industry_clean"]
    mcap = pd.to_numeric(r[c_m], errors="coerce") if c_m else np.nan
    try:
        tk = yf.Ticker(t)
        liab, eq = fin_map.get(t, (np.nan, np.nan))
        if pd.isna(liab) or pd.isna(eq):
            bs = tk.balance_sheet
            if bs is not None and not bs.empty:
                col0 = bs.columns[0]
                l_row = next((idx for idx in bs.index if "total liabilities" in str(idx).lower() or "liabilities net minority" in str(idx).lower()), None)
                e_row = next((idx for idx in bs.index if "stockholders equity" in str(idx).lower() or "total equity" in str(idx).lower()), None)
                if l_row is not None:
                    liab = pd.to_numeric(bs.loc[l_row, col0], errors="coerce")
                if e_row is not None:
                    eq = pd.to_numeric(bs.loc[e_row, col0], errors="coerce")

        px = tk.history(start="2023-11-01", end="2026-12-01", auto_adjust=True)["Close"].dropna()
        if len(px) < 30:
            continue
        ret = px.pct_change().dropna()
        vol_ann = float(ret.std() * np.sqrt(252))
        ret_idx = ret.index.strftime("%Y-%m-%d")
        vol_drop = float(ret[ret_idx.isin(drop_dates)].std() * np.sqrt(252)) if len(drop_dates) > 0 else np.nan
        vol_norm = float(ret[~ret_idx.isin(drop_dates)].std() * np.sqrt(252))

        rows.append({
            "ticker": t,
            "sector": "Health Care",
            "industry": ind,
            "total_liabilities": float(liab) if pd.notna(liab) else np.nan,
            "equity": float(eq) if pd.notna(eq) else np.nan,
            "market_cap": float(mcap) if pd.notna(mcap) else np.nan,
            "volatility": vol_ann,
            "vol_sharp_drop": vol_drop if np.isfinite(vol_drop) else np.nan,
            "vol_normal": vol_norm if np.isfinite(vol_norm) else vol_ann,
        })
    except Exception:
        continue
    time.sleep(0.05)

out_df = pd.DataFrame(rows)
# 5 tadan kam kompaniyali Health Care industry guruhlarini birlashtirish
ind_counts = out_df["industry"].value_counts()
small_inds = ind_counts[ind_counts < 5].index
out_df["industry"] = out_df["industry"].where(~out_df["industry"].isin(small_inds), "Other Health Care")

out_df.to_csv(out_csv, index=False, encoding="utf-8-sig")
print(f"SAQLANDI: {out_csv} | qatorlar={len(out_df)}")
print("Industry taqsimoti:", out_df["industry"].value_counts().to_dict())