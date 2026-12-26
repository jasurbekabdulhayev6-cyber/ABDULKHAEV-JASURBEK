from pathlib import Path
import time
import numpy as np
import pandas as pd
import yfinance as yf

ROOT = Path(".")
OUT_DATA = ROOT / "question_7" / "data"
OUT_DATA.mkdir(parents=True, exist_ok=True)
out_csv = OUT_DATA / "eps_errors.csv"

# 1. Mavjud Health Care kompaniyalari ro'yxatini olish
info_path = ROOT / "data" / "raw" / "nasdaq_company_info.csv"
panel_path = ROOT / "data" / "processed" / "common1_market_cap_panel.csv"

if info_path.exists():
    info = pd.read_csv(info_path)
else:
    info = pd.read_csv(panel_path)

cols = {c.lower().strip(): c for c in info.columns}
c_t = next((cols[k] for k in ["ticker", "symbol"] if k in cols), None)
c_s = next((cols[k] for k in ["sector", "gics_sector"] if k in cols), None)
c_i = next((cols[k] for k in ["industry", "hc_industry"] if k in cols), None)
c_m = next((cols[k] for k in ["marketcap_now", "market_cap", "marketcap", "cap_end_20d"] if k in cols), None)

hc = info[info[c_s].astype(str).str.lower().str.contains("health", na=False)].copy()
if c_m:
    hc[c_m] = pd.to_numeric(hc[c_m], errors="coerce")
    hc = hc.sort_values(c_m, ascending=False)

common_path = ROOT / "data" / "raw" / "nasdaq_common_tickers.csv"
if common_path.exists():
    ct = pd.read_csv(common_path)
    ct_cols = {c.lower().strip(): c for c in ct.columns}
    ct_t = next((ct_cols[k] for k in ["ticker", "symbol"] if k in ct_cols), ct.columns[0])
    valid_tickers = set(ct[ct_t].dropna().astype(str).str.strip().str.upper())
    hc[c_t] = hc[c_t].astype(str).str.strip().str.upper()
    hc = hc[hc[c_t].isin(valid_tickers)].copy()
hc = hc.dropna(subset=[c_t]).drop_duplicates(subset=[c_t])
print(f"Tanlangan Health Care kompaniyalari: {len(hc)}")

rows = []
for idx, r in hc.iterrows():
    ticker = str(r[c_t]).strip()
    industry = str(r[c_i]).strip() if c_i and pd.notna(r[c_i]) else "Health Care"
    if industry.lower() == "unknown":
        continue
    try:
        tk = yf.Ticker(ticker)
        ed = tk.get_earnings_dates(limit=20)
        if ed is None or ed.empty:
            continue
        est_col = next((c for c in ed.columns if "estimate" in c.lower()), None)
        act_col = next((c for c in ed.columns if "reported" in c.lower() or "actual" in c.lower()), None)
        if not (est_col and act_col):
            continue

        ed = ed.dropna(subset=[est_col, act_col]).copy()
        if ed.empty:
            continue

        # Narxlar: e'londan 11 kun oldingi yopilish narxi uchun
        ed_dates = pd.to_datetime(ed.index).tz_localize(None)
        start_d = (ed_dates.min() - pd.Timedelta(days=25)).strftime("%Y-%m-%d")
        end_d = (ed_dates.max() + pd.Timedelta(days=5)).strftime("%Y-%m-%d")
        px = tk.history(start=start_d, end=end_d)["Close"]
        px.index = pd.to_datetime(px.index).tz_localize(None)

        for dt_idx, erow in ed.iterrows():
            dt = pd.to_datetime(dt_idx).tz_localize(None)
            est = pd.to_numeric(erow[est_col], errors="coerce")
            act = pd.to_numeric(erow[act_col], errors="coerce")
            if pd.isna(est) or pd.isna(act):
                continue
            target_dt = dt - pd.Timedelta(days=11)
            px_before = px[px.index <= target_dt]
            price_11 = float(px_before.iloc[-1]) if not px_before.empty else np.nan
            rows.append({
                "ticker": ticker,
                "industry": industry,
                "earnings_date": dt.strftime("%Y-%m-%d"),
                "est_eps": float(est),
                "actual_eps": float(act),
                "price_t_minus_11": price_11,
            })
    except Exception:
        continue
    if len(rows) % 200 == 0 and len(rows) > 0:
        print(f"  Yig'ildi: {len(rows)} ta EPS yozuv...")
    time.sleep(0.05)

out_df = pd.DataFrame(rows)
out_df.to_csv(out_csv, index=False, encoding="utf-8-sig")
print(f"SAQLANDI: {out_csv} | jami qatorlar: {len(out_df)}")