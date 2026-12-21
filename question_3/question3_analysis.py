#!/usr/bin/env python3
"""
Question 3 Analysis: Sector Correlation
Based on: Solnik (2000) - "Dispersion as Cross-Sectional Correlation"
Maps to Question #3 from the 9-question framework

Tests cross-sectional dispersion of financial metrics within each sector,
measuring sector correlation - lower dispersion indicates higher correlation
within a sector, higher dispersion indicates lower correlation.

Piotroski F-Score Mapping:
- Criterion #3: Op Cash Flow > Net Income → Q3: Sector correlation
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


def compute_sector_dispersion(df, metric_column='RevenueGrowth'):
    """
    Compute cross-sectional dispersion within each sector.

    Solnik (2000) framework: Dispersion = σ(r_i - r̄)
    where r_i are individual metric values, r̄ is mean metric value within sector.

    This measures how concentrated or dispersed the metric is within each sector.
    Lower dispersion = higher correlation within sector.
    Higher dispersion = lower correlation within sector.
    """
    df = df.copy()

    # Ensure the metric column is numeric
    df[metric_column] = pd.to_numeric(df[metric_column], errors='coerce')

    # Remove rows with missing metric values
    df_valid = df[df[metric_column].notna()].copy()

    # Compute dispersion within each sector
    # Dispersion = standard deviation of the metric within each sector
    sector_dispersion = df_valid.groupby('Sector')[metric_column].agg([
        'count',
        'mean',
        'std',  # This is our dispersion measure σ(r_i - r̄)
        'min',
        'max'
    ]).reset_index()

    # Also compute coefficient of variation (relative dispersion)
    sector_dispersion['cv'] = sector_dispersion['std'] / sector_dispersion['mean'].replace(0, np.nan)

    # Sort by dispersion (highest to lowest)
    sector_dispersion = sector_dispersion.sort_values('std', ascending=False)

    return df_valid, sector_dispersion


def compute_quartile_dispersion(df, metric_column='RevenueGrowth'):
    """
    Compute dispersion within each sector using quartiles.
    This provides a robust dispersion measure less sensitive to outliers.
    """
    df = df.copy()
    df[metric_column] = pd.to_numeric(df[metric_column], errors='coerce')
    df_valid = df[df[metric_column].notna()].copy()

    # Compute IQR-based dispersion within each sector
    dispersion_stats = df_valid.groupby('Sector')[metric_column].agg(
        q25=lambda x: x.quantile(0.25),
        q50=lambda x: x.quantile(0.50),
        q75=lambda x: x.quantile(0.75),
        count='size'
    ).reset_index()

    # IQR = Q3 - Q1
    dispersion_stats['iqr'] = dispersion_stats['q75'] - dispersion_stats['q25']

    # Relative dispersion using IQR/median
    dispersion_stats['iqr_over_median'] = dispersion_stats['iqr'] / dispersion_stats['q50'].replace(0, np.nan)

    dispersion_stats = dispersion_stats.sort_values('iqr', ascending=False)

    return dispersion_stats


def check_missing_values(df, columns):
    """Check and report missing values for specified columns."""
    print("\n=== Missing Value Analysis ===")
    missing_data = {}
    for col in columns:
        if col in df.columns:
            total = len(df)
            missing_count = df[col].isna().sum()
            missing_pct = (missing_count / total) * 100
            missing_data[col] = {
                'total': total,
                'missing': int(missing_count),
                'pct': round(missing_pct, 2)
            }
            print(f"  {col}: {missing_count}/{total} = {missing_pct:.2f}% missing")
        else:
            print(f"  {col}: Column not found in dataset")
    return missing_data


def create_visualizations(df, sector_dispersion, dispersion_stats, output_dir):
    """Create all 5 charts for Question 3 analysis."""

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    df_analysis = df.copy()

    # ==========================================
    # CHART 1: Sector Dispersion Bar Chart
    # ==========================================
    plt.figure(figsize=(14, 8))
    sectors = sector_dispersion['Sector'].tolist()
    dispersions = sector_dispersion['std'].values

    colors = ['darkred' if d > sector_dispersion['std'].median() else 'steelblue' for d in dispersions]
    bars = plt.bar(sectors, dispersions, color=colors, edgecolor='white', alpha=0.7)

    plt.title('Cross-Sectional Dispersion by Sector\n(Standard Deviation of Revenue Growth)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Dispersion (Std Dev of Revenue Growth)', fontsize=12)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.grid(True, alpha=0.3, axis='y')

    # Add value labels on top of bars
    for bar, val in zip(bars, dispersions):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05 * max(dispersions),
                f'{val:.2f}', ha='center', va='bottom', fontsize=8)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart1_sector_dispersion.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 1: Sector dispersion bar chart")

    # ==========================================
    # CHART 2: Coefficient of Variation by Sector
    # ==========================================
    plt.figure(figsize=(14, 8))
    cv_values = dispersion_stats['iqr_over_median'].values

    colors = ['darkred' if cv > dispersion_stats['iqr_over_median'].median() else 'steelblue' for cv in cv_values]
    bars = plt.bar(dispersion_stats['Sector'], cv_values, color=colors, edgecolor='white', alpha=0.7)

    plt.title('Relative Dispersion (IQR/Median) by Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('IQR / Median (Relative Dispersion)', fontsize=12)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.grid(True, alpha=0.3, axis='y')

    for bar, val in zip(bars, cv_values):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01 * max(cv_values),
                f'{val:.3f}', ha='center', va='bottom', fontsize=8)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart2_cv_by_sector.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 2: Coefficient of variation by sector")

    # ==========================================
    # CHART 3: Sector-wise Boxplot of Metric
    # ==========================================
    plt.figure(figsize=(14, 8))
    # Only plot top 10 sectors by company count for readability
    sector_counts = df_analysis.groupby('Sector').size().sort_values(ascending=False).head(10).index
    df_top = df_analysis[df_analysis['Sector'].isin(sector_counts)]

    sns.boxplot(data=df_top, x='Sector', y=('RevenueGrowth' if 'RevenueGrowth' in df_analysis.columns else df_analysis.columns[8]),
                palette='viridis', order=sector_counts)
    plt.title('Revenue Growth Distribution by Sector (Top 10 Sectors)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Sector', fontsize=12)
    plt.ylabel('Revenue Growth', fontsize=12)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart3_sector_boxplot.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 3: Sector-wise boxplot of revenue growth")

    # ==========================================
    # CHART 4: Scatter - Sector Dispersion vs Company Count
    # ==========================================
    plt.figure(figsize=(14, 8))
    scatter_data = sector_dispersion.merge(
        df_analysis.groupby('Sector').size().reset_index(name='company_count'),
        on='Sector'
    )

    plt.scatter(scatter_data['company_count'], scatter_data['std'],
                s=100, c=scatter_data['std'], cmap='RdYlBu_r', alpha=0.7, edgecolor='white')

    # Add sector labels
    for _, row in scatter_data.iterrows():
        plt.annotate(row['Sector'], (row['company_count'], row['std']),
                    xytext=(5, 5), textcoords='offset points', fontsize=9)

    plt.colorbar(label='Dispersion (Std Dev)')
    plt.title('Dispersion vs. Number of Companies per Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Number of Companies per Sector', fontsize=12)
    plt.ylabel('Dispersion (Std Dev of Revenue Growth)', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart4_dispersion_vs_count.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 4: Dispersion vs. company count scatter")

    # ==========================================
    # CHART 5: Histogram of Dispersion Values
    # ==========================================
    plt.figure(figsize=(12, 6))
    # Use all valid data points' deviations from sector mean
    sector_means = df_analysis.groupby('Sector')['RevenueGrowth'].mean()
    df_analysis['Sector_Mean'] = df_analysis['Sector'].map(sector_means)
    df_analysis['Deviation'] = df_analysis['RevenueGrowth'] - df_analysis['Sector_Mean']

    # Only plot companies with valid data
    valid_df = df_analysis[df_analysis['RevenueGrowth'].notna()]

    plt.hist(valid_df['Deviation'], bins=50, color='steelblue', alpha=0.7)
    plt.title('Distribution of Deviations from Sector Mean Revenue Growth',
              fontsize=14, fontweight='bold')
    plt.xlabel('Deviation from Sector Mean (Revenue Growth)', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'chart5_deviation_histogram.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 5: Histogram of deviations from sector mean")

    print(f"Created 5 charts in {output_dir}")


def main():
    print("=" * 70)
    print("QUESTION 3 ANALYSIS: Sector Correlation")
    print("=" * 70)
    print("Framework: Solnik (2000) - 'Dispersion as Cross-Sectional Correlation'")
    print("Journal of Financial Analysts Journal, 2000")
    print("Question: Cross-sectional dispersion within NASDAQ sectors")
    print("Expected finding: Varying dispersion levels across sectors")
    print("=" * 70)

    # Load data
    df = load_nasdaq_info()
    if df is None:
        return

    # Check missing values for key columns used in analysis
    key_columns = ['RevenueGrowth', 'EarningsGrowth', 'ROA', 'ROE', 'MarketCap', 'Sector']
    check_missing_values(df, key_columns)

    # Compute sector dispersion
    print("\n[1/5] Computing sector dispersion metrics...")
    df_valid, sector_dispersion = compute_sector_dispersion(df, metric_column='RevenueGrowth')

    print(f"  Valid companies with RevenueGrowth data: {len(df_valid)} out of {len(df)}")
    print(f"  Sectors analyzed: {len(sector_dispersion['Sector'].unique())}")
    print(f"  Overall dispersion (mean std): {sector_dispersion['std'].mean():.4f}")
    print(f"  Highest dispersion sector: {sector_dispersion.iloc[0]['Sector']} (std={sector_dispersion.iloc[0]['std']:.4f})")
    print(f"  Lowest dispersion sector: {sector_dispersion.iloc[-1]['Sector']} (std={sector_dispersion.iloc[-1]['std']:.4f})")

    # Compute quartile-based dispersion
    print("\n[2/5] Computing quartile-based dispersion...")
    dispersion_stats = compute_quartile_dispersion(df, metric_column='RevenueGrowth')

    # Create output directory
    output_dir = os.path.join(os.path.dirname(__file__), 'output')

    # Create visualizations
    print("\n[3/5] Creating visualizations...")
    create_visualizations(df, sector_dispersion, dispersion_stats, output_dir)

    # Analyze and report sector patterns
    print("\n[4/5] Analyzing sector correlation patterns...")

    # Summary statistics
    print(f"\nSector Dispersion Ranking (Highest to Lowest):")
    for i, (_, row) in enumerate(sector_dispersion.iterrows(), 1):
        print(f"  {i}. {row['Sector']}: std={row['std']:.4f} (n={int(row['count'])})")

    # Compute correlation between sector dispersion and sector concentration
    # (more companies in sector might affect dispersion)
    sector_stats = df_valid.groupby('Sector').agg(
        n_companies=('Ticker', 'count'),
        mean_revenue_growth=('RevenueGrowth', 'mean'),
        dispersion_std=('RevenueGrowth', 'std')
    ).reset_index()

    # Correlation between company count and dispersion
    if len(sector_stats) > 1:
        corr_count_disp = sector_stats['n_companies'].corr(sector_stats['dispersion_std'])
        print(f"\nCorrelation between company count and dispersion: {corr_count_disp:.4f}")

    # Top and bottom sectors
    print(f"\nHighest dispersion sectors (lower correlation):")
    for _, row in sector_dispersion.head(5).iterrows():
        print(f"  {row['Sector']}: std={row['std']:.4f}, n={int(row['count'])} companies")

    print(f"\nLowest dispersion sectors (higher correlation):")
    for _, row in sector_dispersion.tail(5).iterrows():
        print(f"  {row['Sector']}: std={row['std']:.4f}, n={int(row['count'])} companies")

    # Save results
    print("\n[5/5] Saving results...")
    results_path = os.path.join(output_dir, 'question3_results.csv')

    # Save sector dispersion results
    sector_dispersion.to_csv(results_path, index=False, encoding='utf-8-sig')
    print(f"Sector dispersion results saved to: {results_path}")

    # Also save detailed analysis
    detailed_path = os.path.join(output_dir, 'question3_detailed.csv')
    df_valid[['Ticker', 'ShortName', 'Sector', 'RevenueGrowth']].to_csv(
        detailed_path, index=False, encoding='utf-8-sig')
    print(f"Detailed company-level data saved to: {detailed_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("QUESTION 3 SUMMARY")
    print("=" * 70)
    print(f"""• Analyzed {len(df_valid)} NASDAQ companies with RevenueGrowth data
• Sector dispersion computed using standard deviation of Revenue Growth
• {len(sector_dispersion['Sector'].unique())} sectors analyzed
• Highest dispersion: {sector_dispersion.iloc[0]['Sector']} (std={sector_dispersion.iloc[0]['std']:.4f})
• Lowest dispersion: {sector_dispersion.iloc[-1]['Sector']} (std={sector_dispersion.iloc[-1]['std']:.4f})
• 5 charts generated in: {output_dir}/
• Results: {results_path}""")
    print("=" * 70)

if __name__ == "__main__":
    main()
