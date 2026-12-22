from pathlib import Path
import time
import numpy as np
import pandas as pd
import yfinance as yf

ROOT = Path(".")
OUT_DIR = ROOT / "question_9"
CODE_DIR = OUT_DIR / "code"
DATA_DIR = OUT_DIR / "data"
FIG_DIR = OUT_DIR / "figures"
for d in (OUT_DIR, CODE_DIR, DATA_DIR, FIG_DIR):
    d.mkdir(parents=True, exist_ok=True)

info_path = ROOT / "data" / "raw" / "nasdaq_company_info.csv"
panel_path = ROOT / "data" / "processed" / "common1_market_cap_panel.csv"
common_path = ROOT / "data" / "raw" / "nasdaq_common_tickers.csv"
fin_path = ROOT / "data" / "raw" / "nasdaq_annual_financials.csv"

info = pd.read_csv(info_path if info_path.exists() else panel_path)
cols = {c.lower().strip(): c for c in info.columns}
c_t = next((cols[k] for k in ["ticker", "symbol"] if k in cols), None)
c_s = next((cols[k] for k in ["sector", "gics_sector"] if k in cols), None)
c_i = next((cols[k] for k in ["industry", "hc_industry"] if k in cols), None)

hc = info[info[c_s].astype(str).str.lower().str.contains("health", na=False)].copy()
hc[c_t] = hc[c_t].astype(str).str.strip().str.upper()

if common_path.exists():
    ct = pd.read_csv(common_path)
    ct_cols = {c.lower().strip(): c for c in ct.columns}
    ct_t = next((ct_cols[k] for k in ["ticker", "symbol"] if k in ct_cols), ct.columns[0])
    valid_tickers = set(ct[ct_t].dropna().astype(str).str.strip().str.upper())
    hc = hc[hc[c_t].isin(valid_tickers)].copy()

hc["industry_clean"] = hc[c_i].fillna("Unknown").astype(str).str.strip() if c_i else "Unknown"
hc = hc[hc["industry_clean"].str.lower() != "unknown"].copy()
hc = hc.dropna(subset=[c_t]).drop_duplicates(subset=[c_t])

fin_map = {}
if fin_path.exists():
    fin = pd.read_csv(fin_path)
    fcols = {c.lower().strip(): c for c in fin.columns}
    ft = next((fcols[k] for k in ["ticker", "symbol"] if k in fcols), None)
    fe = next((fcols[k] for k in ["equity", "stockholders_equity", "total_equity", "totalequity"] if k in fcols), None)
    fn = next((fcols[k] for k in ["net_income", "netincome", "net_income_loss"] if k in fcols), None)
    fs = next((fcols[k] for k in ["shares", "common_shares", "shares_outstanding"] if k in fcols), None)
    if ft and fe:
        fin = fin.dropna(subset=[ft]).copy()
        fin[ft] = fin[ft].astype(str).str.strip().str.upper()
        if "fiscal_year" in fcols or "date" in fcols:
            fin = fin.sort_values(fcols.get("fiscal_year") or fcols.get("date"))
        fin = fin.drop_duplicates(subset=[ft], keep="last")
        for _, r in fin.iterrows():
            fin_map[r[ft]] = (
                pd.to_numeric(r[fe], errors="coerce"),
                pd.to_numeric(r[fn], errors="coerce") if fn else np.nan,
                pd.to_numeric(r[fs], errors="coerce") if fs else np.nan,
            )

ckpt_path = DATA_DIR / "q9_checkpoint.csv"
done = {}
if ckpt_path.exists():
    prev = pd.read_csv(ckpt_path)
    for _, r in prev.iterrows():
        done[str(r["ticker"]).strip().upper()] = r.to_dict()

rows = list(done.values())
tickers_list = list(zip(hc[c_t], hc["industry_clean"]))
print(f"Jami Health Care oddiy aksiyalari: {len(tickers_list)} | Tayyor: {len(done)}")

for idx, (t, ind) in enumerate(tickers_list, start=1):
    if t in done:
        continue
    try:
        tk = yf.Ticker(t)
        eq, ni, sh = fin_map.get(t, (np.nan, np.nan, np.nan))
        info_d = {}
        try:
            info_d = tk.info or {}
        except Exception:
            info_d = {}

        if pd.isna(sh):
            sh = pd.to_numeric(info_d.get("sharesOutstanding"), errors="coerce")
        if pd.isna(eq):
            bs = tk.balance_sheet
            if bs is not None and not bs.empty:
                col0 = bs.columns[0]
                e_row = next((k for k in bs.index if "stockholders equity" in str(k).lower() or "total equity" in str(k).lower()), None)
                if e_row is not None:
                    eq = pd.to_numeric(bs.loc[e_row, col0], errors="coerce")
        if pd.isna(ni):
            inc = tk.income_stmt
            if inc is not None and not inc.empty:
                col0 = inc.columns[0]
                n_row = next((k for k in inc.index if "net income" in str(k).lower()), None)
                if n_row is not None:
                    ni = pd.to_numeric(inc.loc[n_row, col0], errors="coerce")

        px = tk.history(start="2023-11-15", end="2026-12-05", auto_adjust=True)["Close"].dropna()
        if px.empty:
            rec = {
                "ticker": t, "industry": ind, "status": "disappeared",
                "p_start": np.nan, "p_end": np.nan, "equity": eq, "net_income": ni, "shares": sh,
            }
        else:
            px.index = pd.to_datetime(px.index).tz_localize(None)
            p_start = float(px.iloc[:5].mean())
            p_end = float(px.iloc[-5:].mean())
            rec = {
                "ticker": t, "industry": ind, "status": "active",
                "p_start": p_start, "p_end": p_end, "equity": eq, "net_income": ni, "shares": sh,
            }
    except Exception:
        rec = {
            "ticker": t, "industry": ind, "status": "disappeared",
            "p_start": np.nan, "p_end": np.nan, "equity": np.nan, "net_income": np.nan, "shares": np.nan,
        }
    rows.append(rec)
    if idx % 100 == 0:
        pd.DataFrame(rows).to_csv(ckpt_path, index=False, encoding="utf-8-sig")
        print(f"  Checkpoint: {idx}/{len(tickers_list)}")
    time.sleep(0.05)

out_df = pd.DataFrame(rows)
out_df.to_csv(ckpt_path, index=False, encoding="utf-8-sig")
out_df.to_csv(DATA_DIR / "q9_pbr_raw.csv", index=False, encoding="utf-8-sig")
print(f"SAQLANDI: {DATA_DIR / 'q9_pbr_raw.csv'} | qatorlar={len(out_df)}")