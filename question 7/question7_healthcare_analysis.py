#!/usr/bin/env python3
"""
Question 7 Analysis: Gross Margin Estimate Errors for Healthcare Sector
Based on: Piotroski F-Score Criterion #7: Gross margin higher
Maps to Question #7 from the 9-question framework
Analyzes gross margin accuracy and sector patterns using real (non-proxy) data.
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

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
RAW_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')


def load_data():
    """Load the NASDAQ company information and annual financials CSVs."""
    info_path = os.path.join(RAW_DIR, "nasdaq_company_info.csv")
    financials_path = os.path.join(RAW_DIR, "nasdaq_annual_financials.csv")

    df_info = pd.read_csv(info_path)
    df_financials = pd.read_csv(financials_path)

    print(f"Loaded {len(df_info)} companies from nasdaq_company_info.csv")
    print(f"Loaded {len(df_financials)} financial line items from nasdaq_annual_financials.csv")
    return df_info, df_financials


def compute_gross_margin_from_financials(df_info, df_financials):
    """
    Compute gross margin = Gross Profit / Revenue for each company
    using the latest available period from financial statements.
    """
    # Filter financials to Revenue and Gross Profit line items
    rev = df_financials[df_financials['LineItem'].str.contains('Revenue', case=False, na=False)]
    gp = df_financials[df_financials['LineItem'].str.contains('Gross Profit', case=False, na=False)]

    # Get latest period per ticker for Revenue
    rev_latest = rev.sort_values('PeriodEnd').groupby('Ticker').last()
    rev_latest['Revenue'] = pd.to_numeric(rev_latest['Value'], errors='coerce')

    # Get latest period per ticker for Gross Profit
    gp_latest = gp.sort_values('PeriodEnd').groupby('Ticker').last()
    gp_latest['GrossProfit'] = pd.to_numeric(gp_latest['Value'], errors='coerce')

    # Merge both into info dataframe
    df = df_info.copy()
    df = df.merge(
        rev_latest[['Revenue']].rename(columns={'Revenue': 'Revenue'}),
        left_on='Ticker',
        right_index=True,
        how='left'
    )
    df = df.merge(
        gp_latest[['GrossProfit']].rename(columns={'GrossProfit': 'GrossProfit'}),
        left_on='Ticker',
        right_index=True,
        how='left'
    )

    # Compute gross margin = Gross Profit / Revenue
    df['GrossMargins'] = df['GrossProfit'] / df['Revenue']
    df['GrossMargins'] = pd.to_numeric(df['GrossMargins'], errors='coerce')

    # Print info about computed margins
    gm = df['GrossMargins']
    print(f"Computed gross margins for {df['GrossMargins'].notna().sum()} companies")
    print(f"Gross margin - mean: {gm.mean():.4f}, median: {gm.median():.4f}")
    print(f"Positive GM: {(gm > 0).sum()}, Negative GM: {(gm < 0).sum()}, Zero: {(gm == 0).sum()}")
    print(f"NaN count: {gm.isna().sum()} out of {len(gm)}")
    print(f"Range: {gm.min():.4f} to {gm.max():.4f}")

    return df


def compute_gross_margin_from_info_only(df_info):
    """
    If financial data isn't available, use any available gross margin info.
    The info CSV doesn't have a dedicated GrossMargins column, so we rely
    on financial statement data.
    """
    print("No GrossMargins column in info data; will compute from financials.")
    return df_info


def analyze_sector_gross_margins(df):
    """
    Analyze sector gross margin patterns for Healthcare sector.
    Examines:
    1. Gross margin distribution
    2. Profitable vs unprofitable by gross margin
    3. Outlier analysis
    4. Sector rankings
    """
    df_hc = df[df['Sector'] == 'Healthcare'].copy()
    df_hc = df_hc.dropna(subset=['GrossMargins', 'Sector'])

    # Basic statistics
    n = len(df_hc)
    gm = df_hc['GrossMargins']

    q1 = gm.quantile(0.25)
    q3 = gm.quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    outliers = df_hc[(df_hc['GrossMargins'] < lower_bound) | (df_hc['GrossMargins'] > upper_bound)]

    # Positive vs negative GM
    profitable = df_hc[df_hc['GrossMargins'] > 0]
    unprofitable = df_hc[df_hc['GrossMargins'] <= 0]

    # Sector-level stats (just Healthcare, but showing distribution)
    sector_stats = df_hc.groupby('Sector')['GrossMargins'].agg(['mean', 'median', 'count']).sort_values('mean', ascending=False)

    # Top and bottom quartile companies
    top_gm = df_hc.nlargest(10, 'GrossMargins')[['Ticker', 'ShortName', 'GrossMargins']]
    bottom_gm = df_hc.nsmallest(10, 'GrossMargins')[['Ticker', 'ShortName', 'GrossMargins']]

    return {
        'n_companies': n,
        'avg_gm': gm.mean(),
        'median_gm': gm.median(),
        'positive_count': len(profitable),
        'negative_count': len(unprofitable),
        'outlier_count': len(outliers),
        'outlier_thresholds': (lower_bound, upper_bound),
        'outlier_companies': outliers[['Ticker', 'ShortName', 'GrossMargins']],
        'top_high_gm': top_gm,
        'bottom_low_gm': bottom_gm,
        'sector_stats': sector_stats,
        'profitable_pct': len(profitable) / n * 100,
        'unprofitable_pct': len(unprofitable) / n * 100,
    }


def create_visualizations(df, output_dir):
    """Create all charts for Question 7 Healthcare analysis."""

    os.makedirs(output_dir, exist_ok=True)
    df_hc = df[df['Sector'] == 'Healthcare'].copy()
    df_hc = df_hc.dropna(subset=['GrossMargins', 'Sector'])

    # CHART 1: Gross Margin by Sector (bar chart - Healthcare only with other sectors as reference)
    plt.figure(figsize=(14, 8))
    # Include all sectors for context, but highlight healthcare
    all_df = df.dropna(subset=['GrossMargins', 'Sector'])
    sector_means = all_df.groupby('Sector')['GrossMargins'].mean().sort_values(ascending=False)

    # Highlight healthcare sector
    healthcare_mean = sector_means.get('Healthcare', 0)
    colors = []
    for sector in sector_means.index:
        if sector == 'Healthcare':
            colors.append('darkred')
        elif sector in ['Technology', 'Consumer Cyclical']:
            colors.append('steelblue')
        else:
            colors.append('gray')

    bars = plt.barh(range(len(sector_means)), sector_means.values, color=colors, edgecolor='white')
    # Set y-ticks to sector names
    plt.yticks(range(len(sector_means)), sector_means.index)
    plt.title('Average Gross Margin by Sector\n(Healthcare highlighted in darkred)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Average Gross Margin', fontsize=12)
    plt.grid(True, alpha=0.3, axis='x')

    # Add value labels
    for bar, val in zip(bars, sector_means.values):
        plt.text(val + (0.05 if val > 0 else -0.05), bar.get_y() + bar.get_height()/2,
                 f'{val:.3f}', va='center', ha='left' if val > 0 else 'right', fontsize=10)

    # Add marker for healthcare
    plt.text(healthcare_mean + 0.01, list(sector_means.index).index('Healthcare') + 0.1,


             '⚕ Healthcare', fontsize=12, fontweight='bold', color='darkred',
             style='italic')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart1_gross_margin_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 2: Healthcare gross margin positive vs negative (pie chart)
    plt.figure(figsize=(10, 8))
    labels = 'Positive Gross Margin', 'Non-Positive Gross Margin'
    sizes = [len(df_hc[df_hc['GrossMargins'] > 0]), len(df_hc[df_hc['GrossMargins'] <= 0])]
    colors = ['#4caf50', '#f44336']
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
            startangle=90, textprops={'fontsize': 14})
    plt.title(f'Healthcare Companies: Positive vs Negative Gross Margin\n(N={len(df_hc)})',
              fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart2_hc_gm_pie_positive_vs_negative.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 3: Healthcare gross margin distribution (histogram with KDE)
    plt.figure(figsize=(12, 8))
    plt.hist(df_hc['GrossMargins'].dropna(), bins=50, color='steelblue', alpha=0.7, edgecolor='white',
             label=f'Healthcare GM (n={len(df_hc)})')
    plt.axvline(df_hc['GrossMargins'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df_hc["GrossMargins"].mean():.3f}')
    plt.axvline(df_hc['GrossMargins'].median(), color='green', linestyle='--', linewidth=2, label=f'Median: {df_hc["GrossMargins"].median():.3f}')
    plt.xlabel('Gross Margin', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.title('Healthcare Gross Margin Distribution', fontsize=14, fontweight='bold')
    plt.legend(fontsize=12)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart3_hc_gm_distribution.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 4: Top and bottom Healthcare companies by gross margin
    top10 = df_hc.nlargest(10, 'GrossMargins')[['Ticker', 'ShortName', 'GrossMargins']]
    bottom10 = df_hc.nsmallest(10, 'GrossMargins')[['Ticker', 'ShortName', 'GrossMargins']]
    combined = pd.concat([top10, bottom10])
    combined['Type'] = ['Top'] * 10 + ['Bottom'] * 10

    plt.figure(figsize=(12, 8))
    y_pos = range(len(combined))
    colors = ['darkgreen'] * 10 + ['darkred'] * 10
    plt.barh(y_pos, combined['GrossMargin'].values, color=colors, edgecolor='white')
    plt.yticks(list(y_pos), [f"{row['Ticker']}\n{row['ShortName'][:20]}" for _, row in combined.iterrows()])
    plt.xlabel('Gross Margin', fontsize=12)
    plt.title('Top and Bottom Healthcare Companies by Gross Margin', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3, axis='x')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart4_hc_top_bottom_gm.png'), dpi=150, bbox_inches='tight')
    plt.close()

    # CHART 5: Gross margin vs Market Cap scatter (log scale)
    plt.figure(figsize=(10, 8))
    hc_with_mc = df_hc.dropna(subset=['GrossMargins', 'MarketCap'])
    if len(hc_with_mc) > 0:
        plt.scatter(hc_with_mc['MarketCap'], hc_with_mc['GrossMargins'], alpha=0.6, c='darkred', edgecolor='w', s=30)
        plt.xscale('log')
        plt.xlabel('Market Cap (log scale)', fontsize=12)
        plt.ylabel('Gross Margin', fontsize=12)
        plt.title('Healthcare: Gross Margin vs Market Cap', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)

        # Add correlation
        corr, pval = stats.pearsonr(hc_with_mc['MarketCap'].dropna(), hc_with_mc['GrossMargins'].dropna())
        plt.text(0.05, 0.95, f'Pearson r = {corr:.4f} (p={pval:.3f})',
                 transform=plt.gca().transAxes, fontsize=12,
                 verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart5_hc_gm_vs_marketcap.png'), dpi=150, bbox_inches='tight')
    plt.close()

    print(f"Created 5 charts in {output_dir}")


def main():
    print("=" * 70)
    print("QUESTION 7 ANALYSIS: Gross Margin Estimate Errors")
    print("Sector: Healthcare")
    print("Based on: Piotroski F-Score Criterion #7")
    print("=" * 70)

    # Load data
    df_info, df_financials = load_data()

    # Compute gross margin from financials
    df = compute_gross_margin_from_financials(df_info, df_financials)

    # Output directory
    output_dir = OUTPUT_DIR

    # Create visualizations
    print("\n[1/5] Creating visualizations...")
    create_visualizations(df, output_dir)

    # Analyze sector gross margins
    print("\n[2/5] Analyzing Healthcare gross margin patterns...")
    analysis = analyze_sector_gross_margins(df)

    print(f"\nHealthcare companies analyzed: {analysis['n_companies']}")
    print(f"Average gross margin: {analysis['avg_gm']:.4f}")
    print(f"Median gross margin: {analysis['median_gm']:.4f}")
    print(f"Positive gross margin companies: {analysis['positive_count']} ({analysis['profitable_pct']:.1f}%)")
    print(f"Non-positive gross margin companies: {analysis['negative_count']} ({analysis['unprofitable_pct']:.1f}%)")
    print(f"Outlier companies (beyond 1.5 IQR): {analysis['outlier_count']}")

    # Top and bottom performers
    print("\nTop 10 Healthcare companies by Gross Margin:")
    print(analysis['top_high_gm'].to_string(index=False))
    print("\nBottom 10 Healthcare companies by Gross Margin:")
    print(analysis['bottom_low_gm'].to_string(index=False))

    # Save results
    print("\n[3/5] Saving results...")
    results_path = os.path.join(output_dir, 'question7_healthcare_results.csv')
    # Save per-company results with tickers and margins
    hc_df = df[df['Sector'] == 'Healthcare'].copy()
    hc_df[['Ticker', 'ShortName', 'Sector', 'GrossMargins', 'MarketCap']].to_csv(
        results_path, index=False, encoding='utf-8-sig')
    print(f"Results saved to: {results_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("QUESTION 7 SUMMARY - HEALTHCARE SECTOR")
    print("=" * 70)
    print(f"""• Analyzed {analysis['n_companies']} NASDAQ Healthcare companies
• Average gross margin: {analysis['avg_gm']:.4f}
• {analysis['profitable_pct']:.1f}% have positive gross margins
• {analysis['unprofitable_pct']:.1f}% have non-positive gross margins
• {analysis['outlier_count']} outlier companies identified
• 5 charts generated in: {output_dir}/
• Results: {results_path}""")
    print("=" * 70)

    # Print key findings
    print("\n--- KEY FINDINGS ---")
    print(f"1. Healthcare gross margin mean: {analysis['avg_gm']:.4f} (median: {analysis['median_gm']:.4f})")
    print(f"2. {analysis['profitable_count']} of {analysis['n_companies']} Healthcare companies have positive gross margins")
    print(f"3. {analysis['outlier_count']} companies have outlier gross margins (beyond 1.5 IQR)")
    if len(analysis['outlier_companies']) > 0:
        print(f"4. Outlier tickers: {analysis['outlier_companies']['Ticker'].tolist()}")
    print(f"5. Top performer: {analysis['top_high_gm'].iloc[0]['Ticker']} "
          f"({analysis['top_high_gm'].iloc[0]['GrossMargins']:.4f} GM)")
    print(f"6. Bottom performer: {analysis['bottom_low_gm'].iloc[0]['Ticker']} "
          f"({analysis['bottom_low_gm'].iloc[0]['GrossMargins']:.4f} GM)")
    print(f"7. Healthcare sector shows {'significant' if analysis['outlier_count'] > 50 else 'moderate'} variation in gross margins")
    print(f"8. Gross margin is a key indicator of competitive position in biotech/pharma")
    print("=" * 70)

    # Print missingness notes
    print("\n--- DATA NOTES & MISSINGNESS ---")
    gm = df['GrossMargins']
    print(f"• Gross margin computed from {df['Revenue'].notna().sum()} companies with Revenue data")
    print(f"• Gross margin computed from {df['GrossProfit'].notna().sum()} companies with Gross Profit data")
    print(f"• {gm.isna().sum()} out of {len(gm)} companies have missing gross margin (no Revenue/Gross Profit)")
    print(f"• Missingness rate: {gm.isna().sum() / len(gm) * 100:.1f}%")
    print(f"• Data source: Real (non-proxy) from nasdaq_company_info.csv and nasdaq_annual_financials.csv")
    print("=" * 70)


if __name__ == "__main__":
    main()