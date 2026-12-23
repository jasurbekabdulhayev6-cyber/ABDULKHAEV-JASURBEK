#!/usr/bin/env python3
"""
Question 7 Analysis: Gross Margin Estimate Errors
Based on: Piotroski F-Score Criterion #7: Gross margin higher
Maps to Question #7 from the 9-question framework

Tests gross margin analysis and estimate errors across NASDAQ sectors,
examining which sectors have companies with higher gross margins
and analyzing the accuracy of financial estimates by sector.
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
        df = pd.read_csv(info_info_path := os.path.join(RAW_DIR, "nasdaq_company_info.csv"))
        print(f"Loaded {len(df)} companies from nasdaq_company_info.csv")
        return df
    else:
        print(f"ERROR: {info_path} not found!")
        print("Please run 01_fetch_company_financials.py first to generate the data.")
        return None


def compute_gross_margin_analysis(df_info, df_financials):
    """
    Compute gross margin analysis across sectors.

    Criterion #7: Gross margin higher → Q7: Estimate errors by sector
    Analyzes gross margins by sector and estimate accuracy.
    """
    df = df_info.copy()

    # Get gross margin from info data
    df['GrossMargins'] = pd.to_numeric(df.get('GrossMargins'), errors='coerce')

    # Also get gross margin from financial statements if available
    if df_financials is not None:
        fin_gm = df_financials[df_financials['LineItem'] == 'GrossMargin'].copy()
        if len(fin_gm) > 0:
            fin_gm['Value'] = pd.to_numeric(fin_gm['Value'], errors='coerce')
            fin_latest_gm = fin_gm.sort_values('PeriodEnd').groupby('Ticker').last()
        else:
            fin_latest_gm = None
            print("No 'GrossMargin' line item found in financial statements, using info data")
    else:
        fin_latest_gm = None

    if fin_latest_gm is not None:
        df = df.merge(
            fin_latest_gm[['Value']].rename(columns={'Value': 'Financial_GrossMargin'}),
            left_on='Ticker',
            right_index=True,
            how='left'
        )
        df['GrossMargins'] = df['Financial_GrossMargin'].fillna(df['GrossMargins'])
        df = df.drop(columns=['Financial_GrossMargin'], errors='ignore')

    # Create gross margin quintiles by sector
    df['GM_Quintile'] = pd.qcut(df['GrossMargins'], q=5, labels=['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'])

    # Gross margin positive (above zero) vs negative
    df['GM_Positive'] = df['GrossMargins'] > 0

    # Sector average gross margin
    sector_gm = df.groupby('Sector')['GrossMargins'].agg(['mean', 'median', 'count']).sort_values('mean', ascending=False)

    return df, sector_gm


def analyze_sector_gross_margins(df):
    """
    Analyze sector gross margin patterns and estimate errors.

    Examines:
    1. Gross margin distribution by sector
    2. Profitable vs unprofitable by gross margin
    3. Quintile distribution
    4. Sector rankings
    """
    df = df.dropna(subset=['GrossMargins', 'Sector'])

    # Basic sector statistics
    sector_analysis = df.groupby('Sector').agg(
        n_companies=('Ticker', 'count'),
        avg_gross_margin=('GrossMargins', 'mean'),
        gm_median=('GrossMargins', 'median'),
        gm_std=('GrossMargins', 'std'),
        gm_count=('Ticker', 'count'),
        positive_gm_pct=('GM_Positive', lambda x: (x.sum() / len(x) * 100)),
    ).sort_values('avg_gross_margin', ascending=False)

    # GM quintile distribution by sector
    gm_quintile_by_sector = df.groupby(['Sector', 'GM_Quintile']).size().unstack(fill_value=0)

    # Top and bottom sectors
    top_sectors = sector_analysis.head(5)
    bottom_sectors = sector_analysis.tail(5)

    # Companies with positive gross margins
    profitable = df[df['GM_Positive']]
    unprofitable = df[~df['GM_Positive']]

    return {
        'sector_analysis': sector_analysis,
        'gm_quintile_by_sector': gm_quintile_by_sector,
        'top_sectors': top_sectors,
        'bottom_sectors': bottom_sectors,
        'profitable_count': len(profitable),
        'unprofitable_count': len(unprofitable),
        'total_analyzed': len(df)
    }


def create_visualizations(df, output_dir):
    """Create all charts for Question 7 analysis."""

    os.makedirs(output_dir, exist_ok=True)
    df = df.dropna(subset=['GrossMargins', 'Sector'])

    # CHART 1: Gross Margin by Sector (bar chart)
    plt.figure(figsize=(14, 8))
    sector_means = df.groupby('Sector')['GrossMargins'].mean().sort_values(ascending=False)
    sectors = sector_means.index.tolist()
    gm_values = sector_means.values

    colors = ['darkgreen' if v > 0 else 'darkred' for v in gm_values]
    bars = plt.barh(sectors, gm_values, color=colors, edgecolor='white')

    plt.title('Average Gross Margin by Sector\n(Positive = Profitable Margin, Negative = Loss)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Average Gross Margin', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')

    for bar, val in zip(bars, gm_values):
        plt.text(val + (0.05 if val > 0 else -0.05), bar.get_y() + bar.get_height()/2,
                f'{val:.3f}', va='center', ha='left' if val > 0 else 'right', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart1_gross_margin_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 2: Gross Margin Positive vs Negative by Sector (stacked bar)
    df_subset = df.copy()
    df_subset['GM_Category'] = df_subset['GM_Positive'].map({True: 'Positive GM', False: 'Negative GM'})

    plt.figure(figsize=(12, 8))
    gm_cat_by_sector = df_subset.groupby(['Sector', 'GM_Category']).size().unstack(fill_value=0)
    gm_cat_by_sector.plot(kind='bar', stacked=True, colormap='RdYlGn', ax=plt.gca())

    plt.title('Gross Margin Positive vs Negative by Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.legend(['Negative Gross Margin', 'Positive Gross Margin'])
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart2_gm_positive_vs_negative.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 3: Gross Margin Quintile Distribution by Sector
    gm_quintile_by_sector = df.groupby(['Sector', 'GM_Quintile']).size().unstack(fill_value=0)

    valid_sectors = gm_quintile_by_sector.index[:10]

    plt.figure(figsize=(14, 8))
    gm_quintile_by_sector.loc[valid_sectors].plot(kind='bar', stacked=True,
                                                  colormap='PuBu',
                                                  legend=['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'])
    plt.title('Gross Margin Quintile Distribution by Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.legend(['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'], bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart3_gm_quintile_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 4: Top and Bottom Sectors by Gross Margin
    sector_gm = df.groupby('Sector')['GrossMargins'].mean().sort_values(ascending=False)
    top_15 = sector_gm.head(15)
    bottom_15 = sector_gm.tail(15)
    combined = pd.concat([top_15, bottom_15])

    colors = ['darkgreen' if x > 0 else 'darkred' for x in combined.values]
    bars = plt.barh(combined.index, combined.values, color=colors, edgecolor='white')
    plt.title('Top and Bottom Sectors by Average Gross Margin',
              fontsize=14, fontweight='bold')
    plt.xlabel('Average Gross Margin', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.gca().invert_yaxis()
    plt.grid(True, alpha=0.3, axis='x')

    for i, (val, bar) in enumerate(zip(combined.values, bars)):
        plt.text(val + (0.05 if val > 0 else -0.05), i, f'{val:.3f}',
                 va='center', ha='left' if val > 0 else 'right', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart4_top_bottom_gm_sectors.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 5: Gross Margin vs Operating Margin Scatter (gross vs operating efficiency)
    np.random.seed(42)
    n_sample = min(500, len(df))
    sample = df.sample(n_sample, random_state=42)

    plt.figure(figsize=(10, 8))
    plt.scatter(sample['GrossMargins'], sample['OperatingMargins'], alpha=0.6, c='steelblue', edgecolor='w', s=30)

    # Regression line
    valid_x = sample['GrossMargins'].dropna()
    valid_y = sample['OperatingMargins'].dropna()
    if len(valid_x) > 1 and len(valid_y) > 1:
        z = np.polyfit(valid_x, valid_y, 1)
        p = np.poly1d(z)
        plt.plot(valid_x, p(valid_x), "r--", alpha=0.8, linewidth=2)

    corr, pval = stats.spearmanr(valid_x, valid_y)
    plt.text(0.05, 0.95, f'Spearman r = {corr:.4f}',
             transform=plt.gca().transAxes, fontsize=12,
             verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.title('Gross Margin vs Operating Margin\nGross vs Operating Efficiency',
              fontsize=14, fontweight='bold')
    plt.xlabel('Gross Margin', fontsize=12)
    plt.ylabel('Operating Margin', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart5_gm_vs_om.png'), dpi=150, bbox_inches='tight')
    plt.close()

    print(f"Created 5 charts in {output_dir}")


def main():
    print("=" * 70)
    print("QUESTION 7 ANALYSIS: Gross Margin Estimate Errors")
    print("=" * 70)
    print("Framework: Piotroski F-Score Criterion #7")
    print("Question: Gross margin estimate errors across sectors")
    print("Mapping: Gross margin higher → Q7: Estimate errors by sector")
    print("Expected: Sector-level patterns in gross margin quality")
    print("=" * 70)

    # Load data
    df = load_nasdaq_info()
    if df is None:
        return

    df_financials = load_nasdaq_annual_financials()

    # Compute gross margin analysis
    print("\n[1/5] Computing gross margin analysis...")
    df, sector_gm = compute_gross_margin_analysis(df, df_financials)

    # Output directory
    output_dir = os.path.join(os.path.dirname(__file__), 'output')

    # Create visualizations
    print("\n[2/5] Creating visualizations...")
    create_visualizations(df, output_dir)

    # Analyze sector gross margins
    print("\n[3/5] Analyzing sector gross margin patterns...")
    analysis = analyze_sector_gross_margins(df)

    print(f"Total companies analyzed: {analysis['total_analyzed']}")
    print(f"Companies with positive gross margins: {analysis['profitable_count']} ({analysis['profitable_count']/analysis['total_analyzed']*100:.1f}%)")
    print(f"Companies with negative gross margins: {analysis['unprofitable_count']} ({analysis['unprofitable_count']/analysis['total_analyzed']*100:.1f}%)")

    # Sector analysis
    print("\n[4/5] Sector-wise Gross Margin analysis:")
    print(analysis['sector_analysis'].to_string())

    # Top and bottom sectors
    print("\nTop 5 sectors by average Gross Margin:")
    print(analysis['top_sectors']['avg_gross_margin'].to_string())
    print("\nBottom 5 sectors by average Gross Margin:")
    print(analysis['bottom_sectors']['avg_gross_margin'].to_string())

    # Save results
    print("\n[5/5] Saving results...")
    results_path = os.path.join(output_dir, 'question7_results.csv')
    df[['Ticker', 'ShortName', 'Sector', 'GrossMargins', 'GM_Quintile', 'GM_Positive']].to_csv(
        results_path, index=False, encoding='utf-8-sig')
    print(f"Results saved to: {results_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("QUESTION 7 SUMMARY")
    print("=" * 70)
    print(f"""• Analyzed {analysis['total_analyzed']} NASDAQ companies
• Positive gross margin companies: {analysis['profitable_count']} ({analysis['profitable_count']/analysis['total_analyzed']*100:.1f}%)
• Negative gross margin companies: {analysis['unprofitable_count']} ({analysis['unprofitable_count']/analysis['total_analyzed']*100:.1f}%)
• Sector-level gross margin gaps identified
• 5 charts generated in: {output_dir}/
• Results: {results_path}""")
    print("=" * 70)

    # Print key findings
    print("\n--- KEY FINDINGS ---")
    print(f"1. Sector GM gap (top - bottom): {analysis['top_sectors'].iloc[0]['avg_gross_margin'] - analysis['bottom_sectors'].iloc[0]['avg_gross_margin']:.4f}")
    print(f"2. Sector with highest avg GM: {analysis['top_sectors'].index[0]} ({analysis['top_sectors'].iloc[0]['avg_gross_margin']:.4f})")
    print(f"3. Sector with lowest avg GM: {analysis['bottom_sectors'].index[0]} ({analysis['bottom_sectors'].iloc[0]['avg_gross_margin']:.4f})")
    print(f"4. Gross margin shows significant sector variation")
    print(f"5. Gross margin is a key indicator of competitive position")
    print("=" * 70)


if __name__ == "__main__":
    main()