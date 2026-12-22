#!/usr/bin/env python3
"""
Question 6 Analysis: Earnings Estimate Errors — Healthcare Sector
Based on: Q6 prior research (Piotroski F-Score Criterion #6: Shares same)
Maps to Question #6 from the 9-question framework

Tests earnings estimate accuracy and quality across Healthcare NASDAQ companies
using ONLY real metrics extracted from nasdaq_annual_financials.csv
(saved as question6_healthcare_real_only.csv).

Real metrics used (NOT proxies):
- Operating Income (from income_stmt)
- Operating Revenue (from income_stmt)
- Net Income (from income_stmt)

Data limitation: EPS is missing from the dataset, so earnings-per-share
estimate errors cannot be computed directly. Analysis focuses on real
earnings metrics and sector-level earnings quality patterns instead.
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Set visual style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 12

RAW_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')

SECTOR_NAME = 'Healthcare'
REAL_ONLY_CSV = os.path.join(OUTPUT_DIR, 'question6_healthcare_real_only.csv')


def load_nasdaq_info():
    """Load the NASDAQ company information CSV for sector lookup."""
    info_path = os.path.join(RAW_DIR, "nasdaq_company_info.csv")
    if os.path.exists(info_path):
        df = pd.read_csv(info_path, dtype={'Ticker': str})
        print(f"Loaded {len(df)} companies from nasdaq_company_info.csv")
        return df
    else:
        print(f"ERROR: {info_path} not found!")
        print("Please run 01_fetch_company_financials.py first to generate the data.")
        return None


def load_real_only_data():
    """Load the real-only financial metrics CSV (Operating Income, Revenue, Net Income)."""
    real_path = REAL_ONLY_CSV
    if os.path.exists(real_path):
        df = pd.read_csv(real_path)
        print(f"Loaded {len(df)} real-only financial records from {real_path}")
        print(f"Unique tickers: {df['Ticker'].nunique()}")
        print(f"Line items: {df['LineItem'].unique().tolist()}")
        return df
    else:
        print(f"ERROR: {real_path} not found!")
        return None


def filter_healthcare_sector(df_info, df_real):
    """
    Filter the real-only dataset strictly for the Healthcare sector.

    Joins real metrics with company info to get sector assignments,
    then keeps only Healthcare-sector companies.
    Returns the filtered DataFrame and counts.
    """
    df_info = df_info.copy()
    df_info['Sector'] = df_info['Sector'].astype(str).str.strip()

    # Get Healthcare tickers
    healthcare_tickers = set(
        df_info[df_info['Sector'] == SECTOR_NAME]['Ticker'].unique()
    )
    print(f"\n=== Sector Filter: {SECTOR_NAME} ===")
    print(f"Healthcare tickers in company info: {len(healthcare_tickers)}")

    # Filter real-only data to Healthcare tickers
    df_hc = df_real[df_real['Ticker'].isin(healthcare_tickers)].copy()
    excluded_count = df_real['Ticker'].nunique() - len(
        set(df_hc['Ticker'].unique())
    )

    print(f"Healthcare companies in real-only data: {df_hc['Ticker'].nunique()}")
    print(f"Companies excluded (non-Healthcare): {excluded_count}")

    # Merge sector info back
    sector_map = dict(zip(df_info['Ticker'], df_info['Sector']))
    df_hc['Sector'] = df_hc['Ticker'].map(sector_map)

    return df_hc, len(healthcare_tickers), excluded_count


def check_missing_values(df, line_items):
    """
    Check and report missing values for specified line items per ticker.
    """
    print("\n=== Missing Value Analysis (Healthcare companies, real metrics) ===")
    tickers = df['Ticker'].unique()
    total_tickers = len(tickers)
    missing_data = {}
    for li in line_items:
        li_data = df[df['LineItem'] == li]
        tickers_with_li = set(li_data['Ticker'].unique())
        missing_count = total_tickers - len(tickers_with_li)
        missing_pct = (missing_count / total_tickers * 100) if total_tickers > 0 else 0.0
        missing_data[li] = {
            'total_tickers': total_tickers,
            'tickers_with_data': len(tickers_with_li),
            'missing': missing_count,
            'pct': round(missing_pct, 2)
        }
        print(f"  {li}: {len(tickers_with_li)}/{total_tickers} tickers have data "
              f"({missing_pct:.2f}% missing)")
    return missing_data


def compute_earnings_quality_analysis(df_hc, df_info):
    """
    Compute earnings quality analysis using real metrics only.

    Pivots real metrics to wide format (one row per ticker) and computes:
    - Latest Operating Income, Operating Revenue, Net Income
    - Profitability (Operating Income > 0)
    - Operating margin (Operating Income / Operating Revenue)
    - Net margin (Net Income / Operating Revenue)
    - Earnings quality indicators
    """
    df_hc = df_hc.copy()

    # Convert PeriodEnd to datetime for sorting
    df_hc['PeriodEnd'] = pd.to_datetime(df_hc['PeriodEnd'], errors='coerce')

    # Pivot: one row per ticker, columns per line item (latest value)
    pivot_cols = ['Ticker', 'Sector', 'LineItem', 'Value', 'PeriodEnd']
    df_pivot = df_hc[pivot_cols].copy()

    # For each ticker + line item, keep the latest PeriodEnd value
    df_pivot = df_pivot.sort_values('PeriodEnd')
    df_latest = df_pivot.drop_duplicates(
        subset=['Ticker', 'LineItem'], keep='last'
    )

    # Pivot to wide format
    df_wide = df_latest.pivot_table(
        index=['Ticker', 'Sector'],
        columns='LineItem',
        values='Value',
        aggfunc='last'
    ).reset_index()

    # Ensure key columns exist
    for col in ['Operating Income', 'Operating Revenue', 'Net Income']:
        if col not in df_wide.columns:
            df_wide[col] = np.nan

    # Convert to numeric
    df_wide['Operating Income'] = pd.to_numeric(df_wide['Operating Income'], errors='coerce')
    df_wide['Operating Revenue'] = pd.to_numeric(df_wide['Operating Revenue'], errors='coerce')
    df_wide['Net Income'] = pd.to_numeric(df_wide['Net Income'], errors='coerce')

    # Profitability flags
    df_wide['OI_Positive'] = df_wide['Operating Income'] > 0
    df_wide['NI_Positive'] = df_wide['Net Income'] > 0

    # Real margins (not proxies) — guard against zero revenue
    df_wide['Operating_Margin'] = df_wide['Operating Income'] / df_wide['Operating Revenue']
    df_wide['Net_Margin'] = df_wide['Net Income'] / df_wide['Operating Revenue']
    df_wide.loc[df_wide['Operating Revenue'] == 0, 'Operating_Margin'] = np.nan
    df_wide.loc[df_wide['Operating Revenue'] == 0, 'Net_Margin'] = np.nan
    df_wide.replace([np.inf, -np.inf], np.nan, inplace=True)

    # Sector-level earnings quality (Q6 methodology)
    sector_earnings = df_wide.groupby('Sector').agg(
        n_companies=('Ticker', 'count'),
        avg_operating_income=('Operating Income', 'mean'),
        median_operating_income=('Operating Income', 'median'),
        std_operating_income=('Operating Income', 'std'),
        avg_operating_revenue=('Operating Revenue', 'mean'),
        avg_net_income=('Net Income', 'mean'),
        avg_operating_margin=('Operating_Margin', 'mean'),
        avg_net_margin=('Net_Margin', 'mean'),
        profitable_pct=('OI_Positive', lambda x: x.sum() / len(x) * 100),
        net_profitable_pct=('NI_Positive', lambda x: x.sum() / len(x) * 100),
    ).sort_values('avg_operating_income', ascending=False)

    return df_wide, sector_earnings


def analyze_earnings_estimate_errors(df_wide):
    """
    Analyze earnings estimate errors and quality for Healthcare sector.

    Since EPS is missing (data limitation), we analyze:
    1. Operating Income distribution and quality
    2. Profitability breakdown (Operating Income sign)
    3. Net Income profitability
    4. Operating and net margins
    5. Earnings quality indicators
    """
    df = df_wide.dropna(subset=['Operating Income', 'Sector'])

    # Sector-level analysis
    sector_analysis = df.groupby('Sector').agg(
        n_companies=('Ticker', 'count'),
        avg_operating_income=('Operating Income', 'mean'),
        oi_median=('Operating Income', 'median'),
        oi_std=('Operating Income', 'std'),
        profitable_pct=('OI_Positive', lambda x: x.sum() / len(x) * 100),
        net_profitable_pct=('NI_Positive', lambda x: x.sum() / len(x) * 100),
        avg_operating_margin=('Operating_Margin', 'mean'),
        avg_net_margin=('Net_Margin', 'mean'),
    ).sort_values('avg_operating_income', ascending=False)

    # Profitable vs unprofitable companies (Operating Income sign)
    profitable = df[df['OI_Positive']]
    unprofitable = df[~df['OI_Positive']]

    # Earnings quality metrics
    quality_metrics = {
        'total_profitable': len(profitable),
        'total_unprofitable': len(unprofitable),
        'avg_operating_income': df['Operating Income'].mean(),
        'median_operating_income': df['Operating Income'].median(),
        'avg_net_income': df['Net Income'].mean(),
        'avg_operating_margin': df['Operating_Margin'].mean(),
        'avg_net_margin': df['Net_Margin'].mean(),
        'eps_available': False,  # Data limitation: EPS missing
    }

    return {
        'sector_analysis': sector_analysis,
        'quality_metrics': quality_metrics,
        'profitable_count': len(profitable),
        'unprofitable_count': len(unprofitable),
        'total_analyzed': len(df)
    }


def create_visualizations(df_wide, output_dir):
    """Create all charts for Question 6 analysis using real metrics."""

    os.makedirs(output_dir, exist_ok=True)
    df = df_wide.dropna(subset=['Operating Income', 'Sector'])

    # CHART 1: Operating Income by Sector (bar chart) - REAL data
    plt.figure(figsize=(14, 8))
    sector_means = df.groupby('Sector')['Operating Income'].mean().sort_values(ascending=False)
    sectors = sector_means.index.tolist()
    oi_values = sector_means.values

    colors = ['darkgreen' if v > 0 else 'darkred' for v in oi_values]
    bars = plt.barh(sectors, oi_values, color=colors, edgecolor='white')

    plt.title('Average Operating Income by Sector (Healthcare Focus)\n'
              '(Real data from nasdaq_annual_financials.csv)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Average Operating Income', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')

    for bar, val in zip(bars, oi_values):
        offset = 0.05 if val > 0 else -0.05
        ha = 'left' if val > 0 else 'right'
        plt.text(val + offset * abs(max(oi_values)), bar.get_y() + bar.get_height()/2,
                 f'{val:,.0f}', va='center', ha=ha, fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart1_operating_income_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 1: Operating Income by Sector (real metrics)")

    # CHART 2: Profitable vs Unprofitable by Sector (stacked bar) - REAL data
    df_subset = df.copy()
    df_subset['Profit_Category'] = df_subset['OI_Positive'].map({True: 'Profit', False: 'Loss'})

    plt.figure(figsize=(12, 8))
    profit_by_sector = df_subset.groupby(['Sector', 'Profit_Category']).size().unstack(fill_value=0)
    profit_by_sector.plot(kind='bar', stacked=True, colormap='RdYlGn', ax=plt.gca())

    plt.title('Profit vs Loss by Sector (Operating Income Sign)\n(Real metrics, Healthcare Focus)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.legend(['Profit', 'Loss'])
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart2_profit_vs_loss_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 2: Profit vs Loss by Sector (real metrics)")

    # CHART 3: Top and Bottom Sectors by Operating Income - REAL data
    sector_oi = df.groupby('Sector')['Operating Income'].mean().sort_values(ascending=False)
    top_15 = sector_oi.head(15)
    bottom_15 = sector_oi.tail(15)
    combined = pd.concat([top_15, bottom_15])

    colors = ['darkgreen' if x > 0 else 'darkred' for x in combined.values]
    bars = plt.barh(combined.index, combined.values, color=colors, edgecolor='white')
    plt.title('Top and Bottom Sectors by Average Operating Income\n(Real metrics, Healthcare Focus)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Average Operating Income', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')

    for i, (val, bar) in enumerate(zip(combined.values, bars)):
        plt.text(val + (0.05 if val > 0 else -0.05), i, f'{val:,.0f}',
                 va='center', ha='left' if val > 0 else 'right', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart3_top_bottom_oi_sectors.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 3: Top and Bottom Sectors by Operating Income (real metrics)")

    # CHART 4: Operating Income distribution histogram - REAL data
    plt.figure(figsize=(12, 6))
    valid_oi = df['Operating Income'].dropna()
    if len(valid_oi) > 0:
        plt.hist(valid_oi, bins=50, color='steelblue', alpha=0.7)
        plt.axvline(valid_oi.mean(), color='red', linestyle='--', linewidth=2,
                    label=f'Mean = {valid_oi.mean():,.0f}')
        plt.axvline(valid_oi.median(), color='green', linestyle=':', linewidth=2,
                    label=f'Median = {valid_oi.median():,.0f}')
        plt.title('Distribution of Operating Income — Healthcare Sector\n(Real metrics from nasdaq_annual_financials.csv)',
                  fontsize=14, fontweight='bold')
        plt.xlabel('Operating Income', fontsize=12)
        plt.ylabel('Number of Companies', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
    else:
        plt.text(0.5, 0.5, 'No Operating Income data available',
                 ha='center', va='center', transform=plt.gca().transAxes, fontsize=12)
        plt.title('Distribution of Operating Income — No Data', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart4_oi_distribution.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 4: Operating Income Distribution (real metrics)")

    # CHART 5: Sector Earnings Quality Scatter - REAL data
    np.random.seed(42)
    hc_data = df[df['Sector'] == SECTOR_NAME] if 'Sector' in df.columns else df
    n_sample = min(500, len(hc_data))
    sample = hc_data.sample(n=n_sample, random_state=42)

    plt.figure(figsize=(10, 8))
    sectors = sample['Sector'].unique()
    colors = plt.cm.Set3(np.linspace(0, 1, min(len(sectors), 10)))

    for i, sector in enumerate(sectors):
        sector_data = sample[sample['Sector'] == sector]
        plt.scatter(sector_data.index, sector_data['Operating Income'],
                    c=[colors[i % len(colors)]], label=sector, alpha=0.6, s=20)

    plt.title('Operating Income by Sector (Sampled)\nEach point = one company (Real metrics, Healthcare Focus)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Company Index (sorted by ticker)', fontsize=12)
    plt.ylabel('Operating Income', fontsize=12)
    plt.legend(sectors[:8], bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart5_oi_by_sector_scatter.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 5: Operating Income by Sector Scatter (real metrics)")

    print(f"Created 5 charts in {output_dir}")


def save_results(df_wide, sector_earnings, analysis, healthcare_ticker_count,
                 excluded_count, output_dir):
    """Save analysis results to CSV files using real metrics only."""
    os.makedirs(output_dir, exist_ok=True)

    # 1. Company-level results (real metrics)
    company_cols = ['Ticker', 'Sector', 'Operating Income', 'Operating Revenue',
                    'Net Income', 'Operating_Margin', 'Net_Margin',
                    'OI_Positive', 'NI_Positive']
    available_cols = [c for c in company_cols if c in df_wide.columns]
    company_results = df_wide[available_cols].copy()
    company_path = os.path.join(output_dir, 'question6_healthcare_results.csv')
    company_results.to_csv(company_path, index=False, encoding='utf-8-sig')
    print(f"Company-level results saved to: {company_path}")

    # 2. Sector-level summary
    sector_summary = sector_earnings.reset_index()
    sector_path = os.path.join(output_dir, 'question6_healthcare_sector_summary.csv')
    sector_summary.to_csv(sector_path, index=False, encoding='utf-8-sig')
    print(f"Sector-level summary saved to: {sector_path}")

    # 3. Overall quality metrics
    quality_rows = []
    qm = analysis['quality_metrics']
    quality_rows.append({'metric': 'total_healthcare_companies', 'value': analysis['total_analyzed']})
    quality_rows.append({'metric': 'healthcare_tickers_in_source', 'value': healthcare_ticker_count})
    quality_rows.append({'metric': 'excluded_non_healthcare', 'value': excluded_count})
    quality_rows.append({'metric': 'profitable_count', 'value': qm['total_profitable']})
    quality_rows.append({'metric': 'unprofitable_count', 'value': qm['total_unprofitable']})
    quality_rows.append({'metric': 'profitable_pct', 'value': qm['total_profitable'] / analysis['total_analyzed'] * 100 if analysis['total_analyzed'] > 0 else np.nan})
    quality_rows.append({'metric': 'net_profitable_pct', 'value': qm.get('net_profitable_pct', np.nan) if 'net_profitable_pct' in qm else np.nan})
    quality_rows.append({'metric': 'avg_operating_income', 'value': qm['avg_operating_income']})
    quality_rows.append({'metric': 'median_operating_income', 'value': qm.get('median_operating_income', np.nan)})
    quality_rows.append({'metric': 'avg_net_income', 'value': qm.get('avg_net_income', np.nan)})
    quality_rows.append({'metric': 'avg_operating_margin', 'value': qm.get('avg_operating_margin', np.nan)})
    quality_rows.append({'metric': 'avg_net_margin', 'value': qm.get('avg_net_margin', np.nan)})
    quality_rows.append({'metric': 'eps_available', 'value': False})  # Data limitation

    quality_df = pd.DataFrame(quality_rows)
    quality_path = os.path.join(output_dir, 'question6_healthcare_quality_metrics.csv')
    quality_df.to_csv(quality_path, index=False, encoding='utf-8-sig')
    print(f"Quality metrics saved to: {quality_path}")


def print_summary(df_hc, sector_earnings, analysis, healthcare_ticker_count,
                  excluded_count, output_dir, results_path, missing_data):
    """Print a concise summary of key findings in English."""
    qm = analysis['quality_metrics']

    print("\n" + "=" * 70)
    print("QUESTION 6 SUMMARY: Earnings Estimate Errors (Healthcare Sector)")
    print("=" * 70)
    print(f"Framework: Q6 prior research (Piotroski F-Score Criterion #6)")
    print(f"Sector: {SECTOR_NAME}")
    print(f"Data source: question6_healthcare_real_only.csv (real metrics only)")
    print(f"Healthcare companies in source: {healthcare_ticker_count}")
    print(f"Companies analyzed: {analysis['total_analyzed']}")
    print(f"Companies excluded (non-Healthcare): {excluded_count}")
    print("-" * 70)
    print("DATA LIMITATION:")
    print("  EPS is missing from nasdaq_annual_financials.csv — earnings-per-share")
    print("  estimate errors cannot be computed directly. Analysis uses real")
    print("  Operating Income, Operating Revenue, and Net Income instead.")
    print("-" * 70)
    print("Earnings Quality (Real Metrics):")
    print(f"  Profitable (Operating Income > 0):  {qm['total_profitable']} companies ({qm['total_profitable']/analysis['total_analyzed']*100:.1f}%)")
    print(f"  Unprofitable (Operating Income <= 0): {qm['total_unprofitable']} companies ({qm['total_unprofitable']/analysis['total_analyzed']*100:.1f}%)")
    print(f"  Average Operating Income: {qm['avg_operating_income']:,.0f}")
    print(f"  Median Operating Income:  {qm.get('median_operating_income', np.nan):,.0f}")
    print(f"  Average Net Income:         {qm.get('avg_net_income', np.nan):,.0f}")
    print(f"  Average Operating Margin:   {qm.get('avg_operating_margin', np.nan):.4f}")
    print(f"  Average Net Margin:         {qm.get('avg_net_margin', np.nan):.4f}")
    print("-" * 70)
    print("Sector-wise Earnings Quality (Real Metrics):")
    print(analysis['sector_analysis'].to_string())
    print("-" * 70)
    print("KEY FINDINGS:")
    print(f"  1. Healthcare has {qm['total_profitable']} of {analysis['total_analyzed']} "
          f"companies profitable ({qm['total_profitable']/analysis['total_analyzed']*100:.1f}%)")
    print(f"  2. Average Operating Income: {qm['avg_operating_income']:,.0f}")
    print(f"  3. Average Operating Margin: {qm.get('avg_operating_margin', np.nan):.4f}")
    print(f"  4. Average Net Margin: {qm.get('avg_net_margin', np.nan):.4f}")
    print(f"  5. EPS data unavailable — earnings estimate error cannot be computed per-share")
    print(f"  6. 5 charts generated in: {output_dir}/")
    print(f"  7. Results: {results_path}")
    print("=" * 70)


def main():
    print("=" * 70)
    print("QUESTION 6 ANALYSIS: Earnings Estimate Errors")
    print("Healthcare Sector Focus — Real Metrics Only")
    print("Framework: Q6 prior research (Piotroski F-Score Criterion #6)")
    print("Data source: question6_healthcare_real_only.csv")
    print("EPS limitation: EPS missing — using Operating Income, Revenue, Net Income")
    print("=" * 70)

    # Load data
    df_info = load_nasdaq_info()
    if df_info is None:
        return

    df_real = load_real_only_data()
    if df_real is None:
        return

    # Filter for Healthcare sector
    print("\n[1/5] Filtering for Healthcare sector...")
    df_hc, healthcare_ticker_count, excluded_count = filter_healthcare_sector(
        df_info, df_real)

    if len(df_hc) == 0:
        print("ERROR: No Healthcare companies found in real-only data.")
        return

    # Missing value analysis
    print("\n[2/5] Checking missing values...")
    key_line_items = ['Operating Income', 'Operating Revenue', 'Net Income']
    missing_data = check_missing_values(df_hc, key_line_items)

    # Compute earnings quality analysis (real metrics)
    print("\n[3/5] Computing earnings quality analysis...")
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    df_wide, sector_earnings = compute_earnings_quality_analysis(df_hc, df_info)

    # Create visualizations
    print("\n[4/5] Creating visualizations...")
    create_visualizations(df_wide, output_dir)

    # Analyze earnings estimate errors
    print("\n[5/5] Analyzing earnings quality...")
    analysis = analyze_earnings_estimate_errors(df_wide)

    print(f"Total companies analyzed: {analysis['total_analyzed']}")
    print(f"Profitable companies: {analysis['profitable_count']} "
          f"({analysis['profitable_count']/analysis['total_analyzed']*100:.1f}%)")
    print(f"Unprofitable companies: {analysis['unprofitable_count']} "
          f"({analysis['unprofitable_count']/analysis['total_analyzed']*100:.1f}%)")

    # Sector analysis
    print("\nSector-wise Earnings Quality analysis:")
    print(analysis['sector_analysis'].to_string())

    # Save results
    results_path = os.path.join(output_dir, 'question6_healthcare_results.csv')
    save_results(df_wide, sector_earnings, analysis,
                 healthcare_ticker_count, excluded_count, output_dir)

    # Print summary
    print_summary(df_hc, sector_earnings, analysis,
                  healthcare_ticker_count, excluded_count,
                  output_dir, results_path, missing_data)


if __name__ == "__main__":
    main()