import os
import time
import pandas as pd
import yfinance as yf

NASDAQ_LISTED_URL = "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt"

RAW_DIR = os.path.join("data", "raw")
CKPT_DIR = os.path.join(RAW_DIR, "checkpoints")
os.makedirs(CKPT_DIR, exist_ok=True)

INFO_CKPT = os.path.join(CKPT_DIR, "info_ckpt.csv")
FIN_CKPT = os.path.join(CKPT_DIR, "annual_fin_ckpt.csv")
DONE_FILE = os.path.join(CKPT_DIR, "done_tickers.txt")

BATCH_SIZE = 50


def get_nasdaq_common_tickers() -> pd.DataFrame:
    df = pd.read_csv(NASDAQ_LISTED_URL, sep="|")
    df = df[df["Symbol"].notna()].copy()
    df = df[~df["Symbol"].astype(str).str.startswith("File Creation Time")].copy()

    if "ETF" in df.columns:
        df = df[df["ETF"] == "N"]
    if "Test Issue" in df.columns:
        df = df[df["Test Issue"] == "N"]

    df["Ticker"] = df["Symbol"].astype(str).str.strip().str.replace(".", "-", regex=False)
    df = df.drop_duplicates(subset=["Ticker"]).reset_index(drop=True)
    return df[["Ticker", "Security Name", "Market Category", "Financial Status"]]


def load_done_tickers() -> set:
    if os.path.exists(DONE_FILE):
        with open(DONE_FILE, "r", encoding="utf-8") as f:
            return {line.strip() for line in f if line.strip()}
    return set()


def append_done_tickers(tickers: list):
    with open(DONE_FILE, "a", encoding="utf-8") as f:
        for t in tickers:
            f.write(t + "\n")


def save_batch(info_rows: list, fin_rows: list):
    if info_rows:
        df_info = pd.DataFrame(info_rows)
        header = not os.path.exists(INFO_CKPT)
        df_info.to_csv(INFO_CKPT, mode="a", header=header, index=False, encoding="utf-8-sig")

    if fin_rows:
        df_fin = pd.DataFrame(fin_rows)
        header = not os.path.exists(FIN_CKPT)
        df_fin.to_csv(FIN_CKPT, mode="a", header=header, index=False, encoding="utf-8-sig")


def extract_annual_rows(ticker: str, stmt_df: pd.DataFrame, statement_type: str) -> list:
    rows = []
    if stmt_df is None or stmt_df.empty:
        return rows
    for line_item, series in stmt_df.iterrows():
        for period_col, val in series.items():
            if pd.notna(val):
                rows.append({
                    "Ticker": ticker,
                    "Statement": statement_type,
                    "LineItem": str(line_item),
                    "PeriodEnd": str(getattr(period_col, "date", lambda: period_col)()),
                    "Value": float(val),
                })
    return rows


def fetch_one_ticker(ticker: str, retries: int = 2):
    for attempt in range(retries + 1):
        try:
            tk = yf.Ticker(ticker)
            info = tk.info or {}

            if not info.get("sector") and not info.get("marketCap") and attempt < retries:
                time.sleep(1.5)
                continue

            info_row = {
                "Ticker": ticker,
                "ShortName": info.get("shortName"),
                "Sector": info.get("sector"),
                "Industry": info.get("industry"),
                "Country": info.get("country"),
                "MarketCap": info.get("marketCap"),
                "TrailingPE": info.get("trailingPE"),
                "ForwardPE": info.get("forwardPE"),
                "PriceToBook": info.get("priceToBook"),
                "ROE": info.get("returnOnEquity"),
                "ROA": info.get("returnOnAssets"),
                "ProfitMargins": info.get("profitMargins"),
                "OperatingMargins": info.get("operatingMargins"),
                "RevenueGrowth": info.get("revenueGrowth"),
                "EarningsGrowth": info.get("earningsGrowth"),
                "DebtToEquity": info.get("debtToEquity"),
                "CurrentRatio": info.get("currentRatio"),
                "Beta": info.get("beta"),
                "DividendYield": info.get("dividendYield"),
            }

            fin_rows = []
            fin_rows.extend(extract_annual_rows(ticker, tk.income_stmt, "income_stmt"))
            fin_rows.extend(extract_annual_rows(ticker, tk.balance_sheet, "balance_sheet"))
            fin_rows.extend(extract_annual_rows(ticker, tk.cashflow, "cashflow"))

            return info_row, fin_rows
        except Exception as e:
            if attempt < retries:
                time.sleep(2.0 * (attempt + 1))
            else:
                print(f"  [WARN] {ticker}: {e}")
                return {"Ticker": ticker, "Error": str(e)}, []


def finalize_outputs():
    if os.path.exists(INFO_CKPT):
        df_info = pd.read_csv(INFO_CKPT, low_memory=False).drop_duplicates(subset=["Ticker"], keep="last")
        df_info.to_csv(os.path.join(RAW_DIR, "nasdaq_company_info.csv"), index=False, encoding="utf-8-sig")
        print(f"Yakuniy info fayl: data/raw/nasdaq_company_info.csv ({len(df_info)} qator)")

    if os.path.exists(FIN_CKPT):
        df_fin = pd.read_csv(FIN_CKPT, low_memory=False).drop_duplicates()
        df_fin.to_csv(os.path.join(RAW_DIR, "nasdaq_annual_financials.csv"), index=False, encoding="utf-8-sig")
        print(f"Yakuniy moliyaviy fayl: data/raw/nasdaq_annual_financials.csv ({len(df_fin)} qator)")


def main():
    os.makedirs("code", exist_ok=True)
    listed_df = get_nasdaq_common_tickers()
    listed_path = os.path.join(RAW_DIR, "nasdaq_common_tickers.csv")
    listed_df.to_csv(listed_path, index=False, encoding="utf-8-sig")

    all_tickers = listed_df["Ticker"].tolist()
    done = load_done_tickers()
    remaining = [t for t in all_tickers if t not in done]

    print(f"Jami oddiy aksiya: {len(all_tickers)} | Tayyor: {len(done)} | Qolgan: {len(remaining)}")

    info_buf, fin_buf, done_buf = [], [], []

    for idx, ticker in enumerate(remaining, 1):
        info_row, fin_rows = fetch_one_ticker(ticker)
        if info_row:
            info_buf.append(info_row)
        fin_buf.extend(fin_rows)
        done_buf.append(ticker)

        if len(done_buf) >= BATCH_SIZE or idx == len(remaining):
            save_batch(info_buf, fin_buf)
            append_done_tickers(done_buf)
            total_done = len(done) + idx
            print(f"Checkpoint saqlandi: {total_done}/{len(all_tickers)} kompaniya yakunlandi.")
            info_buf, fin_buf, done_buf = [], [], []

        time.sleep(0.15)

    finalize_outputs()
    print("1-bosqich yakunlandi!")


if __name__ == "__main__":
    main()
