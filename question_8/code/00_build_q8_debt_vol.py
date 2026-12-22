from pathlib import Path
import time
import numpy as np
import pandas as pd
import yfinance as yf

ROOT = Path(".")
q8_res_path = ROOT / "question 8" / "output" / "question8_results.csv"
fin_path = ROOT / "data" / "raw" / "nasdaq_annual_financials.csv"
out_dir = ROOT / "question_8" / "data"
out_dir.mkdir(parents=True, exist_ok=True)
out_csv = out_dir / "debt_vol.csv"

base = pd.read_csv(q8_res_path)
tickers = base["Ticker"].dropna().astype(str).str.strip().unique().tolist()
sec_map = dict(zip(base["Ticker"].astype(str).str.strip(), base["Sector"].astype(str)))

# 1. Agar annual_financials ichida liabilities/equity bo'lsa, o'shandan olamiz
fin_map = {}
if fin_path.exists():
    fin = pd.read_csv(fin_path)
    fcols = {c.lower().strip(): c for c in fin.columns}
    ft = next((fcols[k] for k in ["ticker", "symbol"] if k in fcols), None)
    fl = next((fcols[k] for k in ["total_liabilities", "totalliabilities", "liabilities"] if k in fcols), None)
    fe = next((fcols[k] for k in ["equity", "stockholders_equity", "total_equity", "totalequity"] if k in fcols), None)
    if ft and fl and fe:
        fin = fin.dropna(subset=[ft]).copy()
        fin[ft] = fin[ft].astype(str).str.strip()
        if "fiscal_year" in fcols or "date" in fcols:
            dcol = fcols.get("fiscal_year") or fcols.get("date")
            fin = fin.sort_values(dcol)
        fin = fin.drop_duplicates(subset=[ft], keep="last")
        for _, r in fin.iterrows():
            fin_map[r[ft]] = (pd.to_numeric(r[fl], errors="coerce"), pd.to_numeric(r[fe], errors="coerce"))

# 2. ^IXIC (Nasdaq Composite) kunlik daromadlari va >=10% drawdown kunlari
ixic = yf.download("^IXIC", start="2023-11-01", end="2026-12-01", auto_adjust=True, progress=False)
ixic_close = ixic["Close"].squeeze().dropna()
ixic_ret = ixic_close.pct_change().dropna()
peak = ixic_close.cummax()
dd = (ixic_close - peak) / peak
drop_dates = set(dd[dd <= -0.10].index.strftime("%Y-%m-%d"))

rows = []
sample_tickers = tickers[:120]  # tezroq yakunlanishi uchun; xohlasangiz tickers qiling
for t in sample_tickers:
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
            "sector": sec_map.get(t, "Unknown"),
            "industry": sec_map.get(t, "Unknown"),
            "total_liabilities": float(liab) if pd.notna(liab) else np.nan,
            "equity": float(eq) if pd.notna(eq) else np.nan,
            "volatility": vol_ann,
            "vol_sharp_drop": vol_drop if np.isfinite(vol_drop) else np.nan,
            "vol_normal": vol_norm if np.isfinite(vol_norm) else vol_ann,
        })
    except Exception:
        continue
    time.sleep(0.05)

out_df = pd.DataFrame(rows)
out_df.to_csv(out_csv, index=False, encoding="utf-8-sig")
print(f"SAQLANDI: {out_csv} | qatorlar={len(out_df)}")