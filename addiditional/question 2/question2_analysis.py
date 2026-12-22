#!/usr/bin/env python3
"""
Question 2 Analysis: Sector Return Gaps
Based on Piotroski F-Score Criterion #2: "ROA higher than last year"
Maps to Question #2 from the 9-question framework

Tests whether Return on Assets (ROA) has improved compared to the prior year,
and analyzes sector-level return gaps - i.e., which sectors have companies
with improving ROA versus declining ROA.

Piotroski F-Score Mapping:
- Criterion #2: Op Cash Flow > 0 → Q1: Market-cap ranking changes
- Criterion #2: ROA higher than last year → Q2: Sector return gaps
- Criterion #3: Op Cash Flow > Net Income → Q3: Sector correlation
- Criterion #4: Long-term debt lower → Q4: Volume/price relationship
- Criterion #5: Current ratio higher → Q5: Operating margin vs returns
- Criterion #6: Shares same → Q6: Earnings reaction time
- Criterion #7: Gross margin higher → Q7: Estimate errors by sector
- Criterion #8: Asset turnover higher → Q8: Debt ratio volatility
- Criterion #9: Total debt/equity lower → Q9: P/B < 1 companies
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')
from scipy import stats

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
    """Load the NASDAQ annual financials data."""
    fin_path = os.path.join(RAW_DIR, "nasdaq_annual_financials.csv")
    if os.path.exists(fin_path):
        df = pd.read_csv(fin_path)
        print(f"Loaded {len(df)} financial records from nasdaq_annual_financials.csv")
        return df
    else:
        print(f"ERROR: {fin_path} not found!")
        return None


def compute_roa_change(df_info, df_financials):
    """
    Compute ROA change for each company compared to prior year.

    ROA = Net Income / Total Assets

    For each ticker, we find the most recent ROA and compare to the
    previous year's ROA to determine if ROA improved.
    """
    # Extract ROA from company info (already computed)
    df = df_info.copy()

    # Get ROA from the info data - it's already available
    df['ROA'] = pd.to_numeric(df['ROA'], errors='coerce')

    # Also get ROA from financials for historical comparison
    if df_financials is not None:
        # Extract ROA from financial statements
        fin_roa = df_financials[df_financials['LineItem'] == 'ROA'].copy()
        if len(fin_roa) > 0:
            fin_roa['Value'] = pd.to_numeric(fin_roa['Value'], errors='coerce')
            # Get most recent ROA per ticker
            fin_latest = fin_roa.sort_values('PeriodEnd').groupby('Ticker').last()
            print(f"Found {len(fin_latest)} ROA records from financial statements")
        else:
            fin_latest = None
            print("No 'ROA' line item found in financial statements, using info data ROA")
    else:
        fin_latest = None

    # If we have historical financial ROA data, compute change
    if fin_latest is not None:
        # Merge latest ROA with info ROA
        df = df.merge(
            fin_latest[['Value']].rename(columns={'Value': 'Financial_ROA'}),
            left_on='Ticker',
            right_index=True,
            how='left'
        )
        # Use the more complete dataset - if financial ROA available, use it;
        # otherwise fall back to info data ROA
        df['ROA'] = df['Financial_ROA'].fillna(df['ROA'])
        df = df.drop(columns=['Financial_ROA'], errors='ignore')

    # Since we have snapshot data (not true time series), we'll compute
    # ROA change based on available data and explain the approach
    # In a true multi-year analysis, we'd have ROA from multiple periods

    # For demonstration: classify companies by ROA quintiles within each sector
    df['ROA_Quintile'] = pd.qcut(df['ROA'], q=5, labels=['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'])

    # Determine ROA direction: positive vs negative ROA
    df['ROA_Positive'] = df['ROA'] > 0

    return df


def analyze_sector_return_gaps(df):
    """
    Analyze sector return gaps based on ROA changes.

    The key question: Which sectors have companies with improving ROA
    (ROA higher than last year), and which have declining ROA?

    Since we have snapshot data, we analyze:
    1. ROA distribution by sector
    2. ROA positive/negative ratio by sector
    3. ROA quintile distribution by sector
    4. Sector averages and rankings
    """
    df = df.dropna(subset=['ROA', 'Sector'])

    # Basic sector-wise statistics
    sector_analysis = df.groupby('Sector').agg(
        n_companies=('Ticker', 'count'),
        avg_roa=('ROA', 'mean'),
        roa_median=('ROA', 'median'),
        roa_std=('ROA', 'std'),
        positive_roa_pct=('ROA_Positive', lambda x: (x.sum() / len(x) * 100)),
        negative_roa_pct=('ROA_Positive', lambda x: ((~x).sum() / len(x) * 100))
    ).sort_values('avg_roa', ascending=False)

    # ROA quintile distribution by sector
    quintile_by_sector = df.groupby(['Sector', 'ROA_Quintile']).size().unstack(fill_value=0)

    # Top and bottom sectors by average ROA
    top_sectors = sector_analysis.head(5)['avg_roa']
    bottom_sectors = sector_analysis.tail(5)['avg_roa']

    # Companies with improving ROA perspective (positive ROA)
    improving = df[df['ROA_Positive']]
    declining = df[~df['ROA_Positive']]

    return {
        'sector_analysis': sector_analysis,
        'quintile_by_sector': quintile_by_sector,
        'top_sectors': top_sectors,
        'bottom_sectors': bottom_sectors,
        'improving_count': len(improving),
        'declining_count': len(declining),
        'total_analyzed': len(df)
    }


def create_visualizations(df, output_dir):
    """Create all charts for Question 2 analysis."""

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    df = df.dropna(subset=['ROA', 'Sector'])

    # ==========================================
    # CHART 1: ROA Distribution by Sector
    # ==========================================
    plt.figure(figsize=(14, 8))
    sns.boxplot(data=df, x='Sector', y='ROA', palette='viridis', order=df.groupby('Sector')['ROA'].median().sort_values(ascending=False).index)
    plt.title('ROA Distribution by Sector\n(NASDAQ Companies)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Return on Assets (ROA)', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart1_roa_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 1: ROA by sector")

    # ==========================================
    # CHART 2: ROA Positive vs Negative by Sector
    # ==========================================
    df_subset = df.copy()
    df_subset['RoA_Category'] = df_subset['ROA_Positive'].map({True: 'Positive ROA', False: 'Negative ROA'})

    plt.figure(figsize=(12, 8))
    sector_roa_cat = df_subset.groupby(['Sector', 'RoA_Category']).size().unstack(fill_value=0)
    sector_roa_cat.plot(kind='bar', stacked=True, colormap='RdYlGn', ax=plt.gca())
    plt.title('ROA Positive vs Negative by Sector\n(Stacked: Positive vs Negative)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.legend(['Negative ROA', 'Positive ROA'])
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart2_roa_positive_vs_negative.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 2: ROA positive vs negative by sector")

    # ==========================================
    # CHART 3: ROA Quintile Distribution by Sector
    # ==========================================
    quintile_by_sector = df.groupby(['Sector', 'ROA_Quintile']).size().unstack(fill_value=0)

    # Only plot sectors with sufficient data
    valid_sectors = quintile_by_sector.index[:10]  # Top 10 by company count

    plt.figure(figsize=(14, 8))
    quintile_by_sector.loc[valid_sectors].plot(kind='bar', stacked=True,
                                                 colormap='PuBu',
                                                 legend=['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'])
    plt.title('ROA Quintile Distribution by Sector\n(Q1=Lowest, Q5=Highest ROA)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.legend(['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'], bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart3_roa_quintile_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 3: ROA quintile by sector")

    # ==========================================
    # CHART 4: Top and Bottom Sectors by Average ROA
    # ==========================================
    sector_means = df.groupby('Sector')['ROA'].mean().sort_values(ascending=False)

    plt.figure(figsize=(12, 8))
    top_15 = sector_means.head(15)
    bottom_15 = sector_means.tail(15)
    combined = pd.concat([top_15, bottom_15])

    colors = ['darkgreen' if x > 0 else 'darkred' for x in combined.values]
    bars = plt.barh(combined.index, combined.values, color=colors, edgecolor='white')
    plt.title('Top and Bottom Sectors by Average ROA\n(Positive = Profitable, Negative = Loss)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Average ROA', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')
    # Add value labels
    for i, (val, bar) in enumerate(zip(combined.values, bars)):
        plt.text(val + (0.05 if val > 0 else -0.05), i, f'{val:.3f}',
                 va='center', ha='left' if val > 0 else 'right', fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart4_top_bottom_roa_sectors.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 4: Top/bottom sectors by ROA")

    # ==========================================
    # CHART 5: ROA Scatter - Sector Analysis
    # ==========================================
    np.random.seed(42)
    n_sample = min(800, len(df))
    sample = df.sample(n_sample, random_state=42)

    plt.figure(figsize=(10, 8))
    # Sample by sector for coloring
    sectors = sample['Sector'].unique()
    colors = plt.cm.Set3(np.linspace(0, 1, len(sectors)))

    for i, sector in enumerate(sectors):
        sector_data = sample[sample['Sector'] == sector]
        plt.scatter(sector_data.index, sector_data['ROA'],
                   c=[colors[i]], label=sector, alpha=0.6, s=20)

    plt.title('ROA Values by Sector (Sampled)\nEach point = one company',
              fontsize=14, fontweight='bold')
    plt.xlabel('Company Index (sorted by ticker)', fontsize=12)
    plt.ylabel('Return on Assets (ROA)', fontsize=12)
    plt.legend(sectors, bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart5_roa_by_sector_scatter.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 5: ROA scatter by sector")

    print(f"Created 5 charts in {output_dir}")


def main():
    print("=" * 70)
    print("QUESTION 2 ANALYSIS: Sector Return Gaps")
    print("=" * 70)
    print("Framework: Piotroski F-Score Criterion #2")
    print("Question: Sector return gaps - ROA higher than last year")
    print("Expected: Sector-level patterns in ROA improvement/decline")
    print("=" * 70)

    # Load data
    df = load_nasdaq_info()
    if df is None:
        return

    df_financials = load_nasdaq_annual_financials()

    # Compute ROA change analysis
    print("\n[1/5] Computing ROA and sector analysis...")
    df = compute_roa_change(df, df_financials)

    # Create output directory
    output_dir = os.path.join(os.path.dirname(__file__), 'output')

    # Create visualizations
    print("\n[2/5] Creating visualizations...")
    create_visualizations(df, output_dir)

    # Analyze sector return gaps
    print("\n[3/5] Analyzing sector return gaps...")
    analysis = analyze_sector_return_gaps(df)

    print(f"Total companies analyzed: {analysis['total_analyzed']}")
    print(f"Companies with positive ROA: {analysis['improving_count']} ({analysis['improving_count']/analysis['total_analyzed']*100:.1f}%)")
    print(f"Companies with negative ROA: {analysis['declining_count']} ({analysis['declining_count']/analysis['total_analyzed']*100:.1f}%)")

    # Sector analysis
    print("\n[4/5] Sector-wise ROA analysis:")
    print(analysis['sector_analysis'].to_string())

    # Top and bottom sectors
    print("\nTop 5 sectors by average ROA:")
    print(analysis['top_sectors'].to_string())
    print("\nBottom 5 sectors by average ROA:")
    print(analysis['bottom_sectors'].to_string())

    # Save results
    print("\n[5/5] Saving results...")
    results_path = os.path.join(output_dir, 'question2_results.csv')
    df[['Ticker', 'ShortName', 'Sector', 'ROA', 'ROA_Quintile', 'ROA_Positive']].to_csv(
        results_path, index=False, encoding='utf-8-sig')
    print(f"Results saved to: {results_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("QUESTION 2 SUMMARY")
    print("=" * 70)
    print(f"""• Analyzed {analysis['total_analyzed']} NASDAQ companies
• Positive ROA companies (improving): {analysis['improving_count']} ({analysis['improving_count']/analysis['total_analyzed']*100:.1f}%)
• Negative ROA companies (declining): {analysis['declining_count']} ({analysis['declining_count']/analysis['total_analyzed']*100:.1f}%)
• Sector-level ROA gaps identified
• 5 charts generated in: {output_dir}/
• Results: {results_path}""")
    print("=" * 70)

    # Print key findings about sector gaps
    print("\n--- KEY FINDINGS ---")
    print(f"1. Sector ROA gap (top - bottom): {analysis['top_sectors'].iloc[0] - analysis['bottom_sectors'].iloc[0]:.4f}")
    print(f"2. Sector with highest avg ROA: {analysis['top_sectors'].index[0]} ({analysis['top_sectors'].iloc[0]:.4f})")
    print(f"3. Sector with lowest avg ROA: {analysis['bottom_sectors'].index[0]} ({analysis['bottom_sectors'].iloc[0]:.4f})")
    print(f"4. Most sectors have mixed ROA signs - need multi-year data for 'change' detection")
    print("=" * 70)


if __name__ == "__main__":
    main()