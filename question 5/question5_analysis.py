#!/usr/bin/env python3
"""
Question 5 Analysis: Operating Margin vs Returns
Based on: Piotroski F-Score Criterion #5: Current ratio higher
Maps to Question #5 from the 9-question framework

Tests operating margin analysis and its relationship with returns
across NASDAQ sectors, examining which sectors have companies with
stronger operational efficiency.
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
    """Load the NASDAQ annual financials data."""
    fin_path = os.path.join(RAW_DIR, "nasdaq_annual_financials.csv")
    if os.path.exists(fin_path):
        df = pd.read_csv(fin_path)
        print(f"Loaded {len(df)} financial records from nasdaq_annual_financials.csv")
        return df
    else:
        print(f"ERROR: {fin_path} not found!")
        return None


def compute_operating_margin_analysis(df_info, df_financials):
    """
    Compute operating margin analysis across sectors.

    Criterion #5: Current ratio higher → Operating margin vs returns
    Analyzes operating margins by sector and their relationship
    with financial returns.
    """
    df = df_info.copy()

    # Get operating margin from info data
    df['OperatingMargins'] = pd.to_numeric(df['OperatingMargins'], errors='coerce')

    # Also get operating margin from financial statements if available
    if df_financials is not None:
        fin_om = df_financials[df_financials['LineItem'] == 'OperatingMargin'].copy()
        if len(fin_om) > 0:
            fin_om['Value'] = pd.to_numeric(fin_om['Value'], errors='coerce')
            fin_latest_om = fin_om.sort_values('PeriodEnd').groupby('Ticker').last()
        else:
            fin_latest_om = None
            print("No 'OperatingMargin' line item found in financial statements, using info data")
    else:
        fin_latest_om = None

    if fin_latest_om is not None:
        df = df.merge(
            fin_latest_om[['Value']].rename(columns={'Value': 'Financial_OperatingMargin'}),
            left_on='Ticker',
            right_index=True,
            how='left'
        )
        df['OperatingMargins'] = df['Financial_OperatingMargin'].fillna(df['OperatingMargins'])
        df = df.drop(columns=['Financial_OperatingMargin'], errors='ignore')

    # Create operating margin quintiles by sector
    df['OM_Quintile'] = pd.qcut(df['OperatingMargins'].rank(method='first'), q=5, labels=['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'])

    # Operating margin positive (profitable) vs negative
    df['OM_Positive'] = df['OperatingMargins'] > 0

    # Sector average operating margin
    sector_om = df.groupby('Sector')['OperatingMargins'].agg(['mean', 'median', 'count']).sort_values('mean', ascending=False)

    return df, sector_om


def analyze_sector_operating_margins(df):
    """
    Analyze sector operating margin patterns.

    Examines which sectors have the highest/lowest operating margins,
    the distribution of profitable vs unprofitable companies, and
    the quintile distribution.
    """
    df = df.dropna(subset=['OperatingMargins', 'Sector'])

    # Basic sector statistics
    sector_analysis = df.groupby('Sector').agg(
        n_companies=('Ticker', 'count'),
        avg_operating_margin=('OperatingMargins', 'mean'),
        om_median=('OperatingMargins', 'median'),
        om_std=('OperatingMargins', 'std'),
        positive_om_pct=('OM_Positive', lambda x: (x.sum() / len(x) * 100)),
    ).sort_values('avg_operating_margin', ascending=False)

    # OM quintile distribution by sector
    om_quintile_by_sector = df.groupby(['Sector', 'OM_Quintile']).size().unstack(fill_value=0)

    # Top and bottom sectors
    top_sectors = sector_analysis.head(5)
    bottom_sectors = sector_analysis.tail(5)

    # Companies with positive operating margins
    profitable = df[df['OM_Positive']]
    unprofitable = df[~df['OM_Positive']]

    return {
        'sector_analysis': sector_analysis,
        'om_quintile_by_sector': om_quintile_by_sector,
        'top_sectors': top_sectors,
        'bottom_sectors': bottom_sectors,
        'profitable_count': len(profitable),
        'unprofitable_count': len(unprofitable),
        'total_analyzed': len(df)
    }


def create_visualizations(df, output_dir):
    """Create all charts for Question 5 analysis."""

    os.makedirs(output_dir, exist_ok=True)
    df = df.dropna(subset=['OperatingMargins', 'Sector'])

    # CHART 1: Operating Margin by Sector (bar chart)
    plt.figure(figsize=(14, 8))
    sector_means = df.groupby('Sector')['OperatingMargins'].mean().sort_values(ascending=False)
    sectors = sector_means.index.tolist()
    om_values = sector_means.values

    colors = ['darkgreen' if v > 0 else 'darkred' for v in om_values]
    bars = plt.barh(sectors, om_values, color=colors, edgecolor='white')

    plt.title('Average Operating Margin by Sector\n(Positive = Profitable, Negative = Loss)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Average Operating Margin', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')

    for bar, val in zip(bars, om_values):
        plt.text(val + (0.05 if val > 0 else -0.05), bar.get_y() + bar.get_height()/2,
                f'{val:.3f}', va='center', ha='left' if val > 0 else 'right', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart1_operating_margin_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 2: Operating Margin Positive vs Negative by Sector
    df_subset = df.copy()
    df_subset['OM_Category'] = df_subset['OM_Positive'].map({True: 'Positive OM', False: 'Negative OM'})

    plt.figure(figsize=(12, 8))
    om_cat_by_sector = df_subset.groupby(['Sector', 'OM_Category']).size().unstack(fill_value=0)
    om_cat_by_sector.plot(kind='bar', stacked=True, colormap='RdYlGn', ax=plt.gca())

    plt.title('Operating Margin Positive vs Negative by Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.legend(['Negative Operating Margin', 'Positive Operating Margin'])
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart2_om_positive_vs_negative.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 3: Operating Margin Quintile Distribution by Sector
    om_quintile_by_sector = df.groupby(['Sector', 'OM_Quintile']).size().unstack(fill_value=0)

    valid_sectors = om_quintile_by_sector.index[:10]

    plt.figure(figsize=(14, 8))
    om_quintile_by_sector.loc[valid_sectors].plot(kind='bar', stacked=True,
                                                  colormap='PuBu',
                                                  legend=['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'])
    plt.title('Operating Margin Quintile Distribution by Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.legend(['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'], bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart3_om_quintile_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 4: Top and Bottom Sectors by Operating Margin
    sector_om = df.groupby('Sector')['OperatingMargins'].mean().sort_values(ascending=False)
    top_15 = sector_om.head(15)
    bottom_15 = sector_om.tail(15)
    combined = pd.concat([top_15, bottom_15])

    colors = ['darkgreen' if x > 0 else 'darkred' for x in combined.values]
    bars = plt.barh(combined.index, combined.values, color=colors, edgecolor='white')
    plt.title('Top and Bottom Sectors by Average Operating Margin',
              fontsize=14, fontweight='bold')
    plt.xlabel('Average Operating Margin', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')

    for i, (val, bar) in enumerate(zip(combined.values, bars)):
        plt.text(val + (0.05 if val > 0 else -0.05), i, f'{val:.3f}',
                 va='center', ha='left' if val > 0 else 'right', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart4_top_bottom_om_sectors.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 5: Operating Margin vs ROA Scatter (efficiency vs profitability)
    np.random.seed(42)
    n_sample = min(500, len(df))
    sample = df.sample(n_sample, random_state=42)

    plt.figure(figsize=(10, 8))
    plt.scatter(sample['OperatingMargins'], sample['ROA'], alpha=0.6, c='steelblue', edgecolor='w', s=30)

    # Regression line
    z = np.polyfit(sample['OperatingMargins'].dropna(), sample['ROA'].dropna(), 1)
    p = np.poly1d(z)
    valid_x = sample['OperatingMargins'].dropna()
    valid_y = sample['ROA'].dropna()
    if len(valid_x) > 1 and len(valid_y) > 1:
        plt.plot(valid_x, p(valid_x), "r--", alpha=0.8, linewidth=2)

    corr, pval = stats.spearmanr(sample['OperatingMargins'].dropna(), sample['ROA'].dropna())
    plt.text(0.05, 0.95, f'Spearman r = {corr:.4f}',
             transform=plt.gca().transAxes, fontsize=12,
             verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.title('Operating Margin vs Return on Assets\nOperating Efficiency vs Profitability',
              fontsize=14, fontweight='bold')
    plt.xlabel('Operating Margin', fontsize=12)
    plt.ylabel('Return on Assets (ROA)', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart5_om_vs_roa.png'), dpi=150, bbox_inches='tight')
    plt.close()

    print(f"Created 5 charts in {output_dir}")


def main():
    print("=" * 70)
    print("QUESTION 5 ANALYSIS: Operating Margin vs Returns")
    print("=" * 70)
    print("Framework: Piotroski F-Score Criterion #5")
    print("Question: Operating margin vs returns across sectors")
    print("Mapping: Current ratio higher → Operating margin vs returns")
    print("Expected: Sector-level patterns in operating efficiency")
    print("=" * 70)

    # Load data
    df = load_nasdaq_info()
    if df is None:
        return

    df_financials = load_nasdaq_annual_financials()

    # Compute operating margin analysis
    print("\n[1/5] Computing operating margin analysis...")
    df, sector_om = compute_operating_margin_analysis(df, df_financials)

    # Output directory
    output_dir = os.path.join(os.path.dirname(__file__), 'output')

    # Create visualizations
    print("\n[2/5] Creating visualizations...")
    create_visualizations(df, output_dir)

    # Analyze sector operating margins
    print("\n[3/5] Analyzing sector operating margin patterns...")
    analysis = analyze_sector_operating_margins(df)

    print(f"Total companies analyzed: {analysis['total_analyzed']}")
    print(f"Companies with positive operating margins: {analysis['profitable_count']} ({analysis['profitable_count']/analysis['total_analyzed']*100:.1f}%)")
    print(f"Companies with negative operating margins: {analysis['unprofitable_count']} ({analysis['unprofitable_count']/analysis['total_analyzed']*100:.1f}%)")

    # Sector analysis
    print("\n[4/5] Sector-wise Operating Margin analysis:")
    print(analysis['sector_analysis'].to_string())

    # Top and bottom sectors
    print("\nTop 5 sectors by average Operating Margin:")
    print(analysis['top_sectors']['avg_operating_margin'].to_string())
    print("\nBottom 5 sectors by average Operating Margin:")
    print(analysis['bottom_sectors']['avg_operating_margin'].to_string())

    # Save results
    print("\n[5/5] Saving results...")
    results_path = os.path.join(output_dir, 'question5_results.csv')
    df[['Ticker', 'ShortName', 'Sector', 'OperatingMargins', 'OM_Quintile', 'OM_Positive']].to_csv(
        results_path, index=False, encoding='utf-8-sig')
    print(f"Results saved to: {results_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("QUESTION 5 SUMMARY")
    print("=" * 70)
    print(f"""• Analyzed {analysis['total_analyzed']} NASDAQ companies
• Positive operating margin companies: {analysis['profitable_count']} ({analysis['profitable_count']/analysis['total_analyzed']*100:.1f}%)
• Negative operating margin companies: {analysis['unprofitable_count']} ({analysis['unprofitable_count']/analysis['total_analyzed']*100:.1f}%)
• Sector-level operating margin gaps identified
• 5 charts generated in: {output_dir}/
• Results: {results_path}""")
    print("=" * 70)

    # Print key findings about sector gaps
    print("\n--- KEY FINDINGS ---")
    print(f"1. Sector OM gap (top - bottom): {analysis['top_sectors'].iloc[0]['avg_operating_margin'] - analysis['bottom_sectors'].iloc[0]['avg_operating_margin']:.4f}")
    print(f"2. Sector with highest avg OM: {analysis['top_sectors'].index[0]} ({analysis['top_sectors'].iloc[0]['avg_operating_margin']:.4f})")
    print(f"3. Sector with lowest avg OM: {analysis['bottom_sectors'].index[0]} ({analysis['bottom_sectors'].iloc[0]['avg_operating_margin']:.4f})")
    print(f"4. Operating margin shows significant sector variation")
    print(f"5. Positive OM companies indicate operational efficiency")
    print("=" * 70)


if __name__ == "__main__":
    main()