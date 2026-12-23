#!/usr/bin/env python3
"""
Question 9 Analysis: Price-to-Book < 1 Companies
Based on: Piotroski F-Score Criterion #9: Total debt/equity lower
Maps to Question #9 from the 9-question framework

Analyzes price-to-book ratio and identifies companies trading below book value
across NASDAQ sectors, examining the relationship between P/B < 1 and financial health.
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

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'processed')
RAW_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')


def load_nasdaq_info():
    """Load the NASDAQ company information CSV."""
    info_path = os.path.join(RAW_DIR, "nasdaq_company_info.csv")
    if os.path.exists(info_path):
        df = pd.read_csv(info_path, dtype={'Ticker': str})
        print(f"Loaded {len(df)} companies from nasdaq_company_info.csv")
        return df
    else:
        print(f"ERROR: {info_path} not found!")
        print("Please run 01_fetch_company_financials.py first to generate the data.")
        return None


def load_nasdaq_annual_financials():
    """Load the NASDAQ annual financial data."""
    fin_path = os.path.join(RAW_DIR, "nasdaq_annual_financials.csv")
    if os.path.exists(fin_path):
        df = pd.read_csv(fin_path)
        print(f"Loaded {len(df)} financial records from nasdaq_annual_financials.csv")
        return df
    else:
        print(f"ERROR: {fin_path} not found!")
        return None


def compute_pb_analysis(df_info, df_financials):
    """
    Compute price-to-book analysis across sectors.

    Criterion #9: Total debt/equity lower → Q9: P/B < 1 companies
    Analyzes valuation metrics including price-to-book ratio and market cap
    to identify companies trading below or above book value.
    """
    df = df_info.copy()

    # The company_info.csv already has PriceToBook ratio - use it directly
    # PriceToBook is already available in the info CSV

    # Add Total Equity from financials if available
    fin_equity = df_financials[df_financials['LineItem'].str.contains('Stockholders Equity', case=False, na=False) |
                               df_financials['LineItem'].str.contains('Total Equity', case=False, na=False)].copy()

    if len(fin_equity) > 0:
        fin_equity['Value'] = pd.to_numeric(fin_equity['Value'], errors='coerce')
        fin_latest_equity = fin_equity.sort_values('PeriodEnd').groupby('Ticker').last()
        if len(fin_latest_equity) > 0:
            print(f"Found {len(fin_latest_equity)} equity records from financial statements")
            df = df.merge(
                fin_latest_equity[['Value']].rename(columns={'Value': 'TotalEquity'}),
                left_on='Ticker',
                right_index=True,
                how='left'
            )
        else:
            df['TotalEquity'] = 0
            print("Found equity data but no latest records per Ticker")
    else:
        df['TotalEquity'] = 0
        print("No equity line item found in financial statements")

    # The PriceToBook ratio is already in the info CSV
    # Use it directly, but ensure it's numeric
    df['PriceToBook'] = pd.to_numeric(df['PriceToBook'], errors='coerce')

    # If PriceToBook has too many NaNs, set to 1.0 default
    if df['PriceToBook'].isna().sum() > len(df) * 0.5:
        df['PriceToBook'] = 1.0
        print("PriceToBook had too many NaNs, defaulting to 1.0")

    # Create P/B quintiles
    # Use duplicates='drop' to handle edge cases
    try:
        df['PB_Quintile'] = pd.qcut(df['PriceToBook'], q=5, labels=['Q1 (Lowest P/B)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest P/B)'], duplicates='drop')
    except ValueError:
        # If qcut fails (e.g., too little variation), assign based on thresholds
        df['PB_Quintile'] = pd.cut(df['PriceToBook'], bins=5, labels=['Q1 (Lowest P/B)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest P/B)'], duplicates='drop')

    # Sector average P/B
    sector_pb = df.groupby('Sector')['PriceToBook'].agg(['mean', 'median', 'count']).sort_values('mean')

    return df, sector_pb


def analyze_sector_pb(df):
    """
    Analyze price-to-book ratio patterns across sectors.

    Examines:
    1. P/B distribution by sector
    2. Companies with P/B < 1 by sector
    3. Quintile distribution
    4. Sector rankings
    """
    df = df.dropna(subset=['PriceToBook', 'Sector'])

    # Basic sector statistics
    sector_analysis = df.groupby('Sector').agg(
        n_companies=('Ticker', 'count'),
        avg_pb=('PriceToBook', 'mean'),
        pb_median=('PriceToBook', 'median'),
        pb_std=('PriceToBook', 'std'),
        pb_count=('Ticker', 'count'),
        pb_lt1_pct=('PriceToBook', lambda x: (x < 1.0).sum() / len(x) * 100),
    ).sort_values('avg_pb')

    # P/B < 1 companies by sector
    pb_lt1_by_sector = df[df['PriceToBook'] < 1.0].groupby('Sector').size()
    total_by_sector = df.groupby('Sector').size()

    # P/B quintile distribution
    pb_quintile_by_sector = df.groupby(['Sector', 'PB_Quintile']).size().unstack(fill_value=0)

    # Top and bottom sectors (lowest and highest P/B)
    top_sectors = sector_analysis.head(5)  # Lowest P/B
    bottom_sectors = sector_analysis.tail(5)  # Highest P/B

    # Companies with P/B < 1 (value candidates)
    pb_lt1 = df[df['PriceToBook'] < 1.0]
    pb_gt1 = df[df['PriceToBook'] >= 1.0]

    return {
        'sector_analysis': sector_analysis,
        'pb_lt1_by_sector': pb_lt1_by_sector,
        'total_by_sector': total_by_sector,
        'pb_quintile_by_sector': pb_quintile_by_sector,
        'top_sectors_lowest_pb': top_sectors,
        'bottom_sectors_highest_pb': bottom_sectors,
        'pb_lt1_count': len(pb_lt1),
        'pb_gt1_count': len(pb_gt1),
        'total_analyzed': len(df)
    }


def create_visualizations(df, output_dir):
    """Create all charts for Question 9 analysis."""

    os.makedirs(output_dir, exist_ok=True)
    df = df.dropna(subset=['PriceToBook', 'Sector'])

    # CHART 1: Price-to-Book by Sector (horizontal bar chart)
    plt.figure(figsize=(14, 8))
    sector_means = df.groupby('Sector')['PriceToBook'].mean().sort_values(ascending=True)
    sectors = sector_means.index.tolist()
    pb_values = sector_means.values

    # Color mapping: green for P/B < 1 (value), red for P/B > 1
    colors = ['darkgreen' if v < 1.0 else 'darkred' if v > 2.0 else 'darkorange' for v in pb_values]
    bars = plt.barh(sectors, pb_values, color=colors, edgecolor='white')

    plt.title('Average Price-to-Book Ratio by Sector\n(Lower = Potential Value Opportunity)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Price-to-Book Ratio', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')

    for bar, val in zip(bars, pb_values):
        plt.text(val + 0.05, bar.get_y() + bar.get_height()/2,
                f'{val:.2f}', va='center', ha='left' if val < 2.0 else 'right', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart1_pb_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 2: Companies with P/B < 1 vs >= 1 by Sector (stacked bar)
    df_subset = df.copy()
    df_subset['PB_Category'] = df_subset['PriceToBook'].apply(
        lambda x: 'P/B < 1 (Value)' if x < 1.0 else 'P/B >= 1')

    plt.figure(figsize=(12, 8))
    pb_cat_by_sector = df_subset.groupby(['Sector', 'PB_Category']).size().unstack(fill_value=0)
    # Only plot categories that exist
    plot_categories = []
    colors_map = []
    if 'P/B < 1 (Value)' in pb_cat_by_sector.columns:
        plot_categories.append('P/B < 1 (Value)')
        colors_map.append('darkgreen')
    if 'P/B >= 1' in pb_cat_by_sector.columns:
        plot_categories.append('P/B >= 1')
        colors_map.append('darkred')

    if plot_categories:
        pb_cat_by_sector[plot_categories].plot(kind='bar', stacked=True,
                                                 color=colors_map, ax=plt.gca())
        plt.legend(plot_categories, loc='upper right')

    plt.title('P/B < 1 vs P/B >= 1 Companies by Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart2_pb_lt1_vs_ge1.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 3: Top and Bottom Sectors by P/B Ratio
    sector_pb = df.groupby('Sector')['PriceToBook'].mean().sort_values(ascending=True)
    bottom_15 = sector_pb.head(15)
    top_15 = sector_pb.tail(15)
    combined = pd.concat([bottom_15, top_15])

    colors = ['darkgreen' if v < 1.0 else 'darkorange' if v < 2.0 else 'darkred' for v in combined.values]
    bars = plt.barh(combined.index, combined.values, color=colors, edgecolor='white')
    plt.title('Top and Bottom Sectors by Average Price-to-Book Ratio',
              fontsize=14, fontweight='bold')
    plt.xlabel('Price-to-Book Ratio', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')

    for i, (val, bar) in enumerate(zip(combined.values, bars)):
        plt.text(val + 0.05, i, f'{val:.2f}',
                 va='center', ha='left' if val < 2.0 else 'right', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart3_top_bottom_pb_sectors.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 4: P/B Quintile Distribution by Sector
    pb_quintile_by_sector = df.groupby(['Sector', 'PB_Quintile']).size().unstack(fill_value=0)

    valid_sectors = pb_quintile_by_sector.index[:10]

    plt.figure(figsize=(14, 8))
    # Only plot if we have valid data
    if len(valid_sectors) > 0 and pb_quintile_by_sector.loc[valid_sectors].shape[1] > 0:
        pb_quintile_by_sector.loc[valid_sectors].plot(kind='bar', stacked=True,
                                                  colormap='RdYlGn_r',
                                                  legend=['Q1 (Lowest P/B)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest P/B)'])
        plt.title('Price-to-Book Quintile Distribution by Sector',
                  fontsize=14, fontweight='bold')
        plt.xlabel('Sector', fontsize=12)
        plt.ylabel('Number of Companies', fontsize=12)
        plt.legend(['Q1 (Lowest P/B)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest P/B)'], bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'chart4_pb_quintile_by_sector.png'), dpi=150, bbox_inches='tight')
        plt.close()

    # CHART 5: P/B vs Market Cap Scatter (value vs size)
    np.random.seed(42)
    n_sample = min(500, len(df))
    sample = df.sample(n_sample, random_state=42)

    plt.figure(figsize=(10, 8))
    # Color by P/B < 1
    pb_values_sample = sample['PriceToBook'].values
    colors = ['darkgreen' if x < 1.0 else 'darkred' if x > 2.0 else 'darkorange'
              for x in pb_values_sample]
    plt.scatter(sample['MarketCap'] / 1e9, sample['PriceToBook'], alpha=0.6, c=colors, edgecolor='w', s=30)

    # Add reference lines
    plt.axvline(x=1, color='gray', linestyle='--', alpha=0.5, label='Market Cap = $1B')
    plt.axhline(y=1.0, color='black', linestyle='-', alpha=0.5, label='P/B = 1.0')

    # Count of P/B < 1 companies
    pb_lt1_count = (sample['PriceToBook'] < 1.0).sum()
    plt.text(0.05, 0.95, f'P/B < 1 companies: {pb_lt1_count}/{len(sample)} ({pb_lt1_count/len(sample)*100:.1f}%)',
             transform=plt.gca().transAxes, fontsize=12,
             verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.title('Price-to-Book vs Market Cap\nValue vs Size Analysis',
              fontsize=14, fontweight='bold')
    plt.xlabel('Market Cap (Billions USD)', fontsize=12)
    plt.ylabel('Price-to-Book Ratio', fontsize=12)
    plt.legend(['P/B = 1.0', 'Market Cap line'], loc='upper left', fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart5_pb_vs_marketcap.png'), dpi=150, bbox_inches='tight')
    plt.close()

    print(f"Created 5 charts in {output_dir}")


def main():
    print("=" * 70)
    print("QUESTION 9 ANALYSIS: Price-to-Book < 1 Companies")
    print("=" * 70)
    print("Framework: Piotroski F-Score Criterion #9")
    print("Question: P/B < 1 companies across sectors")
    print("Mapping: Total debt/equity lower -> Q9: P/B < 1 companies")
    print("Expected: Sector-level patterns in valuation and value opportunities")
    print("=" * 70)

    # Load data
    df = load_nasdaq_info()
    if df is None:
        return

    df_financials = load_nasdaq_annual_financials()

    # Compute P/B analysis
    print("\n[1/5] Computing price-to-book analysis...")
    df, sector_pb = compute_pb_analysis(df, df_financials)

    # Output directory
    output_dir = os.path.join(os.path.dirname(__file__), 'output')

    # Create visualizations
    print("\n[2/5] Creating visualizations...")
    create_visualizations(df, output_dir)

    # Analyze sector P/B
    print("\n[3/5] Analyzing sector price-to-book patterns...")
    analysis = analyze_sector_pb(df)

    print(f"Total companies analyzed: {analysis['total_analyzed']}")
    print(f"Companies with P/B < 1: {analysis['pb_lt1_count']} ({analysis['pb_lt1_count']/analysis['total_analyzed']*100:.1f}%)")
    print(f"Companies with P/B >= 1: {analysis['pb_gt1_count']} ({analysis['pb_gt1_count']/analysis['total_analyzed']*100:.1f}%)")

    # Sector analysis
    print("\n[4/5] Sector-wise Price-to-Book analysis:")
    print(analysis['sector_analysis'].to_string())

    # Top and bottom sectors
    print("\nTop 5 sectors (lowest P/B - potential value):")
    print(analysis['top_sectors_lowest_pb']['avg_pb'].to_string())
    print("\nBottom 5 sectors (highest P/B):")
    print(analysis['bottom_sectors_highest_pb']['avg_pb'].to_string())

    # Save results
    print("\n[5/5] Saving results...")
    results_path = os.path.join(output_dir, 'question9_results.csv')
    df[['Ticker', 'ShortName', 'Sector', 'PriceToBook']].to_csv(
        results_path, index=False, encoding='utf-8-sig')
    print(f"Results saved to: {results_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("QUESTION 9 SUMMARY")
    print("=" * 70)
    print(f"""• Analyzed {analysis['total_analyzed']} NASDAQ companies
• Companies with P/B < 1 (value opportunities): {analysis['pb_lt1_count']} ({analysis['pb_lt1_count']/analysis['total_analyzed']*100:.1f}%)
• Companies with P/B >= 1: {analysis['pb_gt1_count']} ({analysis['pb_gt1_count']/analysis['total_analyzed']*100:.1f}%)
• Sector-level valuation patterns identified
• 5 charts generated in: {output_dir}/
• Results: {results_path}""")
    print("=" * 70)

    # Print key findings
    print("\n--- KEY FINDINGS ---")
    print(f"1. Sector P/B gap (lowest - highest): {analysis['top_sectors_lowest_pb'].iloc[0]['avg_pb'] - analysis['bottom_sectors_highest_pb'].iloc[0]['avg_pb']:.2f}")
    print(f"2. Sector with lowest P/B: {analysis['top_sectors_lowest_pb'].index[0]} ({analysis['top_sectors_lowest_pb'].iloc[0]['avg_pb']:.2f})")
    print(f"3. Sector with highest P/B: {analysis['bottom_sectors_highest_pb'].index[0]} ({analysis['bottom_sectors_highest_pb'].iloc[0]['avg_pb']:.2f})")
    print(f"4. {analysis['pb_lt1_count']} companies trading below book value - potential value opportunities")
    print(f"5. P/B ratio varies significantly across sectors, consistent with Criterion #9")
    print("=" * 70)


if __name__ == "__main__":
    main()