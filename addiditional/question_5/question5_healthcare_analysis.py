#!/usr/bin/env python3
"""
Question 5 Healthcare Analysis: Operating Margin vs Returns
Sector-specific focus: Healthcare
Maps to Question #5 from the 9-question framework (Piotroski F-Score Criterion #5)

This script analyzes operating margins and their relationship with returns
strictly for Healthcare-sector NASDAQ companies, following the methodology
from the prior Question 5 research.

Methodology:
- Operating Margin (OperatingMargins): operating efficiency measure
- Returns proxies: ROA (Return on Assets), ProfitMargins
- Operating margin quintiles (qcut) within Healthcare
- Scatter + regression: Operating Margin vs ROA
- Spearman correlation between Operating Margin and returns
- Comparison: profitable (OM > 0) vs unprofitable (OM <= 0) companies

Graceful error handling:
- Missing values: dropped and counted (included vs excluded reported)
- qcut duplicate bin edges: handled via rank(method='first') + errors='ignore'
- polyfit errors: wrapped in try/except with informative fallback
"""

import os
import sys
import numpy as np
import pandas as pd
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

# Sector name as it appears in the dataset (verified: 'Healthcase'/'Healthcare')
SECTOR_NAME = 'Healthcare'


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
        print(f"WARNING: {fin_path} not found — proceeding with company info data only.")
        return None


def filter_healthcare_sector(df):
    """
    Filter the dataset strictly for the Healthcare sector.

    Checks exact sector name spelling. The dataset uses 'Healthcare'.
    Returns the filtered DataFrame and a count of excluded companies.
    """
    df = df.copy()
    df['Sector'] = df['Sector'].astype(str).str.strip()

    total_companies = len(df)
    healthcare_df = df[df['Sector'] == SECTOR_NAME].copy()
    excluded_count = total_companies - len(healthcare_df)

    print(f"\n=== Sector Filter: {SECTOR_NAME} ===")
    print(f"Total companies in dataset: {total_companies}")
    print(f"Healthcare companies found: {len(healthcare_df)}")
    print(f"Companies excluded (non-Healthcare): {excluded_count}")

    return healthcare_df, excluded_count


def check_missing_values(df, columns):
    """
    Check and report missing values for specified columns.
    Returns a dict with missing counts per column.
    """
    print("\n=== Missing Value Analysis (Healthcare companies) ===")
    missing_data = {}
    for col in columns:
        if col in df.columns:
            total = len(df)
            missing_count = int(df[col].isna().sum())
            missing_pct = (missing_count / total * 100) if total > 0 else 0.0
            missing_data[col] = {
                'total': total,
                'missing': missing_count,
                'pct': round(missing_pct, 2)
            }
            print(f"  {col}: {missing_count}/{total} = {missing_pct:.2f}% missing")
        else:
            print(f"  {col}: Column not found in dataset")
            missing_data[col] = {
                'total': len(df),
                'missing': len(df),
                'pct': 100.0
            }
    return missing_data


def compute_operating_margin_analysis(df):
    """
    Compute operating margin analysis for Healthcare companies.

    Follows the Question 5 methodology:
    - OperatingMargin from company info (primary source)
    - Operating margin quintiles within Healthcare (qcut, rank-safe)
    - Positive vs negative operating margin flag
    - Summary statistics: mean, median, count, std
    """
    df = df.copy()

    # Ensure OperatingMargins is numeric
    df['OperatingMargins'] = pd.to_numeric(df['OperatingMargins'], errors='coerce')

    # Also ensure ROA and ProfitMargins are numeric (returns proxies)
    if 'ROA' in df.columns:
        df['ROA'] = pd.to_numeric(df['ROA'], errors='coerce')
    if 'ProfitMargins' in df.columns:
        df['ProfitMargins'] = pd.to_numeric(df['ProfitMargins'], errors='coerce')

    # Operating margin quintiles within Healthcare
    # Use rank(method='first') to avoid qcut duplicate-bin-edge errors
    valid_om = df['OperatingMargins'].dropna()
    if len(valid_om) > 0:
        try:
            df['OM_Quintile'] = pd.qcut(
                df['OperatingMargins'].rank(method='first'),
                q=5,
                labels=['Q1 (Lowest)', 'Q2', 'Q3', 'Q4', 'Q5 (Highest)'],
                duplicates='drop'
            )
        except ValueError as e:
            print(f"WARNING: qcut failed ({e}); assigning single quintile.")
            df['OM_Quintile'] = 'Q3 (Middle)'
    else:
        df['OM_Quintile'] = 'Q3 (Middle)'

    # Operating margin positive (profitable operations) vs negative
    df['OM_Positive'] = df['OperatingMargins'] > 0

    # Sector-level summary statistics
    om_summary = {
        'n_companies': len(df),
        'om_mean': df['OperatingMargins'].mean(),
        'om_median': df['OperatingMargins'].median(),
        'om_std': df['OperatingMargins'].std(),
        'om_min': df['OperatingMargins'].min(),
        'om_max': df['OperatingMargins'].max(),
        'positive_om_count': int(df['OM_Positive'].sum()),
        'negative_om_count': int((~df['OM_Positive']).sum()),
        'positive_om_pct': float(df['OM_Positive'].mean() * 100),
    }

    return df, om_summary


def analyze_om_vs_returns(df):
    """
    Analyze the relationship between Operating Margin and returns (ROA).

    Computes:
    - Spearman correlation between Operating Margin and ROA
    - Linear regression (polyfit) slope/intercept with error handling
    - Grouped analysis by OM quintile: avg ROA per quintile
    - Comparison of profitable vs unprofitable ROA
    """
    results = {}

    # Valid pairs for correlation/regression
    valid = df.dropna(subset=['OperatingMargins', 'ROA'])
    results['n_valid_pairs'] = len(valid)

    if len(valid) >= 2:
        # Spearman correlation (robust to outliers)
        corr, pval = stats.spearmanr(valid['OperatingMargins'], valid['ROA'])
        results['spearman_corr'] = float(corr)
        results['spearman_pval'] = float(pval)
    else:
        results['spearman_corr'] = np.nan
        results['spearman_pval'] = np.nan

    # Linear regression via polyfit with graceful error handling
    try:
        if len(valid) >= 2 and valid['OperatingMargins'].nunique() > 1:
            z = np.polyfit(valid['OperatingMargins'], valid['ROA'], 1)
            results['regression_slope'] = float(z[0])
            results['regression_intercept'] = float(z[1])
            results['regression_formula'] = f"ROA = {z[0]:.6f} × OperatingMargin + {z[1]:.6f}"
        else:
            results['regression_slope'] = np.nan
            results['regression_intercept'] = np.nan
            results['regression_formula'] = "ROA = N/A (insufficient variance)"
    except (np.linalg.LinAlgError, ValueError, TypeError) as e:
        results['regression_slope'] = np.nan
        results['regression_intercept'] = np.nan
        results['regression_formula'] = f"ROA = N/A (polyfit error: {e})"

    # ROA by OM quintile
    if 'OM_Quintile' in valid.columns and valid['OM_Quintile'].notna().any():
        roa_by_quintile = valid.groupby('OM_Quintile', observed=True)['ROA'].agg(['mean', 'median', 'count'])
        results['roa_by_quintile'] = roa_by_quintile
    else:
        results['roa_by_quintile'] = None

    # Profitable vs unprofitable comparison
    profitable = valid[valid['OM_Positive']]
    unprofitable = valid[~valid['OM_Positive']]
    results['profitable_count'] = len(profitable)
    results['unprofitable_count'] = len(unprofitable)
    results['profitable_avg_roa'] = float(profitable['ROA'].mean()) if len(profitable) > 0 else np.nan
    results['unprofitable_avg_roa'] = float(unprofitable['ROA'].mean()) if len(unprofitable) > 0 else np.nan

    # Operating margin vs ProfitMargins (another returns proxy)
    valid_pm = df.dropna(subset=['OperatingMargins', 'ProfitMargins'])
    if len(valid_pm) >= 2:
        corr_pm, pval_pm = stats.spearmanr(valid_pm['OperatingMargins'], valid_pm['ProfitMargins'])
        results['spearman_corr_om_profitmargin'] = float(corr_pm)
        results['spearman_pval_om_profitmargin'] = float(pval_pm)
    else:
        results['spearman_corr_om_profitmargin'] = np.nan
        results['spearman_pval_om_profitmargin'] = np.nan

    return results, valid


def create_visualizations(df, results, output_dir):
    """
    Create clear, well-labeled charts for Healthcare Operating Margin analysis.

    Charts:
    1. Operating Margin distribution (histogram) for Healthcare
    2. Operating Margin by quintile (bar chart)
    3. Operating Margin vs ROA scatter with regression line + formula
    4. Positive vs Negative Operating Margin (pie/bar)
    5. Avg ROA by OM quintile
    """
    os.makedirs(output_dir, exist_ok=True)
    df_plot = df.dropna(subset=['OperatingMargins'])

    # --- CHART 1: Operating Margin distribution ---
    plt.figure(figsize=(14, 8))
    plt.hist(df_plot['OperatingMargins'], bins=40, color='steelblue',
             edgecolor='white', alpha=0.7)
    plt.axvline(df_plot['OperatingMargins'].mean(), color='red', linestyle='--',
                linewidth=2, label=f"Mean = {df_plot['OperatingMargins'].mean():.4f}")
    plt.axvline(df_plot['OperatingMargins'].median(), color='green', linestyle=':',
                linewidth=2, label=f"Median = {df_plot['OperatingMargins'].median():.4f}")
    plt.title(f'Operating Margin Distribution — {SECTOR_NAME} Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Operating Margin', fontsize=12)
    plt.ylabel('Number of Companies', fontsize=12)
    plt.legend()
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'hc_chart1_om_distribution.png'),
                dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 1: Operating Margin distribution")

    # --- CHART 2: Operating Margin by Quintile ---
    if 'OM_Quintile' in df_plot.columns and df_plot['OM_Quintile'].notna().any():
        plt.figure(figsize=(12, 8))
        quintile_order = ['Q1 (Lowest)', 'Q2', 'Q3', 'Q3 (Middle)', 'Q4', 'Q5 (Highest)']
        om_by_q = df_plot.groupby('OM_Quintile', observed=True)['OperatingMargins'].mean()
        # Reindex to preferred order, dropping missing
        om_by_q = om_by_q.reindex([q for q in quintile_order if q in om_by_q.index])

        colors = plt.cm.RdYlGn(np.linspace(0.2, 0.8, len(om_by_q)))
        bars = plt.bar(om_by_q.index.astype(str), om_by_q.values,
                       color=colors, edgecolor='white', alpha=0.8)

        plt.title(f'Average Operating Margin by Quintile — {SECTOR_NAME} Sector',
                  fontsize=14, fontweight='bold')
        plt.xlabel('Operating Margin Quintile', fontsize=12)
        plt.ylabel('Average Operating Margin', fontsize=12)
        plt.xticks(rotation=0)
        plt.grid(True, alpha=0.3, axis='y')

        for bar, val in zip(bars, om_by_q.values):
            plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                     f'{val:.4f}', ha='center', va='bottom', fontsize=10,
                     fontweight='bold')

        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'hc_chart2_om_by_quintile.png'),
                    dpi=150, bbox_inches='tight')
        plt.close()
        print("Created chart 2: Operating Margin by quintile")

    # --- CHART 3: Operating Margin vs ROA scatter with regression ---
    valid = df.dropna(subset=['OperatingMargins', 'ROA'])
    plt.figure(figsize=(12, 8))

    if len(valid) > 0:
        n_sample = min(600, len(valid))
        sample = valid.sample(n=n_sample, random_state=42)

        plt.scatter(sample['OperatingMargins'], sample['ROA'],
                    c='steelblue', alpha=0.6, s=30, edgecolor='white',
                    label='Healthcare companies')

        # Regression line with formula annotation
        try:
            if len(valid) >= 2 and valid['OperatingMargins'].nunique() > 1:
                z = np.polyfit(valid['OperatingMargins'], valid['ROA'], 1)
                p = np.poly1d(z)
                x_line = np.linspace(valid['OperatingMargins'].min(),
                                     valid['OperatingMargins'].max(), 100)
                plt.plot(x_line, p(x_line), "r--", alpha=0.8, linewidth=2,
                         label=f"Fit: ROA = {z[0]:.6f}×OM + {z[1]:.6f}")
        except (np.linalg.LinAlgError, ValueError, TypeError) as e:
            print(f"WARNING: polyfit failed for chart 3 ({e}); regression line omitted.")

        corr, pval = stats.spearmanr(valid['OperatingMargins'], valid['ROA'])
        formula_text = (f"Spearman r = {corr:.4f}\n"
                        f"p-value = {pval:.4f}\n"
                        f"n = {len(valid)}")
        plt.text(0.05, 0.95, formula_text,
                 transform=plt.gca().transAxes, fontsize=11,
                 verticalalignment='top',
                 bbox=dict(boxstyle='round', facecolor='white', alpha=0.85))

    plt.title(f'Operating Margin vs Return on Assets (ROA) — {SECTOR_NAME} Sector',
              fontsize=14, fontweight='bold')
    plt.xlabel('Operating Margin', fontsize=12)
    plt.ylabel('Return on Assets (ROA)', fontsize=12)
    plt.legend(loc='lower right', fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'hc_chart3_om_vs_roa.png'),
                dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 3: Operating Margin vs ROA")

    # --- CHART 4: Positive vs Negative Operating Margin ---
    plt.figure(figsize=(10, 8))
    om_cat = df_plot['OM_Positive'].map({True: 'Positive (Profitable Operations)',
                                          False: 'Negative (Loss-making Operations)'})
    om_counts = om_cat.value_counts()

    colors = ['darkgreen', 'darkred']
    wedges, texts, autotexts = plt.pie(om_counts.values, labels=om_counts.index,
                                       colors=colors, autopct='%1.1f%%',
                                       startangle=90, textprops={'fontsize': 11})
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')

    plt.title(f'Profitable vs Loss-making Operations — {SECTOR_NAME} Sector\n'
              f'(Operating Margin > 0 vs <= 0)',
              fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'hc_chart4_positive_vs_negative.png'),
                dpi=150, bbox_inches='tight')
    plt.close()
    print("Created chart 4: Positive vs Negative Operating Margin")

    # --- CHART 5: Avg ROA by OM Quintile ---
    if results.get('roa_by_quintile') is not None and len(results['roa_by_quintile']) > 0:
        plt.figure(figsize=(12, 8))
        rq = results['roa_by_quintile']
        rq_ordered = rq.reindex([q for q in quintile_order if q in rq.index])

        colors = plt.cm.RdYlGn(np.linspace(0.2, 0.8, len(rq_ordered)))
        bars = plt.bar(rq_ordered.index.astype(str), rq_ordered['mean'].values,
                       color=colors, edgecolor='white', alpha=0.8)

        plt.title(f'Average ROA by Operating Margin Quintile — {SECTOR_NAME} Sector',
                  fontsize=14, fontweight='bold')
        plt.xlabel('Operating Margin Quintile', fontsize=12)
        plt.ylabel('Average Return on Assets (ROA)', fontsize=12)
        plt.xticks(rotation=0)
        plt.grid(True, alpha=0.3, axis='y')
        plt.axhline(0, color='black', linestyle='-', linewidth=0.8, alpha=0.5)

        for bar, val in zip(bars, rq_ordered['mean'].values):
            plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                     f'{val:.4f}', ha='center',
                     va='bottom' if val >= 0 else 'top', fontsize=10,
                     fontweight='bold')

        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'hc_chart5_roa_by_quintile.png'),
                    dpi=150, bbox_inches='tight')
        plt.close()
        print("Created chart 5: Avg ROA by OM quintile")

    print(f"Created charts in {output_dir}")


def save_results(df, om_summary, results, excluded_count, output_dir):
    """Save analysis results to CSV files."""
    os.makedirs(output_dir, exist_ok=True)

    # 1. Company-level results
    company_cols = ['Ticker', 'ShortName', 'Sector', 'OperatingMargins',
                    'ROA', 'ProfitMargins', 'OM_Quintile', 'OM_Positive']
    available_cols = [c for c in company_cols if c in df.columns]
    company_results = df[available_cols].copy()
    company_path = os.path.join(output_dir, 'question5_healthcare_results.csv')
    company_results.to_csv(company_path, index=False, encoding='utf-8-sig')
    print(f"Company-level results saved to: {company_path}")

    # 2. Summary statistics
    summary_rows = []
    summary_rows.append({'metric': 'total_healthcare_companies', 'value': om_summary['n_companies']})
    summary_rows.append({'metric': 'excluded_non_healthcare', 'value': excluded_count})
    summary_rows.append({'metric': 'om_mean', 'value': om_summary['om_mean']})
    summary_rows.append({'metric': 'om_median', 'value': om_summary['om_median']})
    summary_rows.append({'metric': 'om_std', 'value': om_summary['om_std']})
    summary_rows.append({'metric': 'om_min', 'value': om_summary['om_min']})
    summary_rows.append({'metric': 'om_max', 'value': om_summary['om_max']})
    summary_rows.append({'metric': 'positive_om_count', 'value': om_summary['positive_om_count']})
    summary_rows.append({'metric': 'negative_om_count', 'value': om_summary['negative_om_count']})
    summary_rows.append({'metric': 'positive_om_pct', 'value': om_summary['positive_om_pct']})
    summary_rows.append({'metric': 'n_valid_om_roa_pairs', 'value': results.get('n_valid_pairs', np.nan)})
    summary_rows.append({'metric': 'spearman_corr_om_roa', 'value': results.get('spearman_corr', np.nan)})
    summary_rows.append({'metric': 'spearman_pval_om_roa', 'value': results.get('spearman_pval', np.nan)})
    summary_rows.append({'metric': 'regression_slope', 'value': results.get('regression_slope', np.nan)})
    summary_rows.append({'metric': 'regression_intercept', 'value': results.get('regression_intercept', np.nan)})
    summary_rows.append({'metric': 'profitable_count', 'value': results.get('profitable_count', np.nan)})
    summary_rows.append({'metric': 'unprofitable_count', 'value': results.get('unprofitable_count', np.nan)})
    summary_rows.append({'metric': 'profitable_avg_roa', 'value': results.get('profitable_avg_roa', np.nan)})
    summary_rows.append({'metric': 'unprofitable_avg_roa', 'value': results.get('unprofitable_avg_roa', np.nan)})
    summary_rows.append({'metric': 'spearman_corr_om_profitmargin', 'value': results.get('spearman_corr_om_profitmargin', np.nan)})

    summary_df = pd.DataFrame(summary_rows)
    summary_path = os.path.join(output_dir, 'question5_healthcare_summary.csv')
    summary_df.to_csv(summary_path, index=False, encoding='utf-8-sig')
    print(f"Summary statistics saved to: {summary_path}")

    # 3. ROA by quintile (if available)
    if results.get('roa_by_quintile') is not None:
        quintile_path = os.path.join(output_dir, 'question5_healthcare_quintile_roa.csv')
        results['roa_by_quintile'].to_csv(quintile_path, encoding='utf-8-sig')
        print(f"Quintile ROA results saved to: {quintile_path}")


def print_summary(om_summary, results, excluded_count, n_healthcare):
    """Print a concise summary of key findings in English."""
    print("\n" + "=" * 70)
    print(f"QUESTION 5 HEALTHCARE ANALYSIS: Operating Margin vs Returns")
    print("=" * 70)
    print(f"Sector: {SECTOR_NAME}")
    print(f"Companies included (Healthcare): {n_healthcare}")
    print(f"Companies excluded (non-Healthcare): {excluded_count}")
    print("-" * 70)
    print(f"Operating Margin statistics:")
    print(f"  Mean:        {om_summary['om_mean']:.4f}")
    print(f"  Median:      {om_summary['om_median']:.4f}")
    print(f"  Std dev:     {om_summary['om_std']:.4f}")
    print(f"  Min:         {om_summary['om_min']:.4f}")
    print(f"  Max:         {om_summary['om_max']:.4f}")
    print(f"  Positive OM (>0): {om_summary['positive_om_count']} companies ({om_summary['positive_om_pct']:.1f}%)")
    print(f"  Negative OM (<=0): {om_summary['negative_om_count']} companies ({100 - om_summary['positive_om_pct']:.1f}%)")
    print("-" * 70)
    print(f"Operating Margin vs Returns (ROA):")
    print(f"  Valid OM-ROA pairs: {results.get('n_valid_pairs', 'N/A')}")
    corr = results.get('spearman_corr', np.nan)
    pval = results.get('spearman_pval', np.nan)
    if not np.isnan(corr):
        print(f"  Spearman correlation (OM vs ROA): {corr:.4f} (p = {pval:.4f})")
        direction = "positive" if corr > 0 else "negative"
        print(f"  Direction: {direction} relationship between operating margin and ROA")
    else:
        print("  Spearman correlation: N/A (insufficient data)")
    formula = results.get('regression_formula', 'N/A')
    print(f"  Regression (polyfit): {formula}")
    print("-" * 70)
    print(f"Profitable vs Unprofitable Operations:")
    print(f"  Profitable (OM > 0):    {results.get('profitable_count', 'N/A')} companies, "
          f"avg ROA = {results.get('profitable_avg_roa', np.nan):.4f}")
    print(f"  Unprofitable (OM <= 0): {results.get('unprofitable_count', 'N/A')} companies, "
          f"avg ROA = {results.get('unprofitable_avg_roa', np.nan):.4f}")
    print("-" * 70)
    print("KEY FINDINGS:")
    if not np.isnan(corr):
        if corr > 0.3:
            print("  1. Strong positive relationship: Higher operating margins associate with higher ROA.")
        elif corr > 0:
            print("  1. Moderate positive relationship: Operating margins generally align with ROA.")
        elif corr > -0.3:
            print("  1. Weak relationship: Operating margin and ROA are loosely coupled.")
        else:
            print("  1. Negative relationship: Higher operating margins associate with lower ROA (unusual).")
    else:
        print("  1. Correlation could not be computed (insufficient valid data).")
    print(f"  2. {om_summary['positive_om_count']} of {n_healthcare} Healthcare companies "
          f"({om_summary['positive_om_pct']:.1f}%) have positive operating margins.")
    prof_avg = results.get('profitable_avg_roa', np.nan)
    unprof_avg = results.get('unprofitable_avg_roa', np.nan)
    if not np.isnan(prof_avg) and not np.isnan(unprof_avg):
        if prof_avg > unprof_avg:
            print(f"  3. Profitable-operations companies have higher avg ROA ({prof_avg:.4f} vs {unprof_avg:.4f}).")
        else:
            print(f"  3. Unprofitable-operations companies show comparable/higher avg ROA ({unprof_avg:.4f} vs {prof_avg:.4f}).")
    print("=" * 70)


def main():
    print("=" * 70)
    print(f"QUESTION 5 HEALTHCARE ANALYSIS: Operating Margin vs Returns")
    print("=" * 70)
    print(f"Sector focus: {SECTOR_NAME}")
    print("Framework: Piotroski F-Score Criterion #5 (Operating efficiency)")
    print("Methodology: Operating Margin vs Returns analysis")
    print("=" * 70)

    # Step 1: Load data
    print("\n[1/6] Loading datasets...")
    df_info = load_nasdaq_info()
    if df_info is None:
        return

    df_financials = load_nasdaq_annual_financials()

    # Step 2: Filter for Healthcare sector
    print("\n[2/6] Filtering for Healthcare sector...")
    df_healthcare, excluded_count = filter_healthcare_sector(df_info)

    if len(df_healthcare) == 0:
        print("ERROR: No Healthcare companies found. Check sector name spelling.")
        return

    # Step 3: Missing value analysis
    print("\n[3/6] Checking missing values...")
    key_columns = ['Ticker', 'ShortName', 'Sector', 'OperatingMargins',
                   'ROA', 'ProfitMargins', 'Beta', 'MarketCap']
    missing_data = check_missing_values(df_healthcare, key_columns)

    # Step 4: Compute operating margin analysis
    print("\n[4/6] Computing operating margin analysis...")
    df_healthcare, om_summary = compute_operating_margin_analysis(df_healthcare)

    # Step 5: Analyze OM vs Returns
    print("\n[5/6] Analyzing Operating Margin vs Returns...")
    results, valid_pairs = analyze_om_vs_returns(df_healthcare)

    # Count included vs excluded due to missing data
    n_included = len(df_healthcare)
    n_excluded_missing_om = int(df_healthcare['OperatingMargins'].isna().sum())
    n_excluded_missing_roa = int(df_healthcare['ROA'].isna().sum())
    print(f"\n=== Data Inclusion Summary ===")
    print(f"Healthcare companies total:        {n_included}")
    print(f"Included in OM analysis:           {n_included - n_excluded_missing_om} "
          f"({n_excluded_missing_om} excluded due to missing OperatingMargin)")
    print(f"Included in OM-ROA correlation:    {results.get('n_valid_pairs', 'N/A')} "
          f"({n_included - results.get('n_valid_pairs', 0)} excluded due to missing OM or ROA)")

    # Step 6: Create visualizations
    print("\n[6/6] Creating visualizations...")
    create_visualizations(df_healthcare, results, OUTPUT_DIR)

    # Save results
    print("\n[7/7] Saving results to CSV...")
    save_results(df_healthcare, om_summary, results, excluded_count, OUTPUT_DIR)

    # Print summary
    print_summary(om_summary, results, excluded_count, n_included)


if __name__ == "__main__":
    main()