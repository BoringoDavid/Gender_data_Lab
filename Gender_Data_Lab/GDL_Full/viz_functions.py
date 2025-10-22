"""
Employment Analytics and Distribution Functions

Purpose:
- Provides reusable functions to analyze employment data, generate tables, 
  and prepare data for visualization.
- Functions focus on distributions by sex, economic activity, province, and formal/informal sectors.
- Input data is expected as a pandas DataFrame with specific column names from surveys (LFS, EICV, etc.).

Notes:
- All functions return cleaned, aggregated tables suitable for plotting or further analysis.
- Columns are renamed for clarity inside each function.
"""

import matplotlib.pyplot as plt
import pandas as pd


def plot_distribution_by_isic_high_level_top10(data):
    """
    Generate top-10 economic activities distribution by sex.

    Steps:
    1. Rename columns for clarity.
    2. Filter for employed individuals (status='Employed' and employed16=100).
    3. Group by Sex and Economic Activity, counting occurrences.
    4. Select top 10 activities by total employment.
    5. Compute percentage distribution by sex.
    6. Transpose table: Economic Activity as rows, Sex as columns.
    7. Round values to 2 decimal places for display.

    Parameters:
    - data (pd.DataFrame): Employment survey dataset.

    Returns:
    - pd.DataFrame: Percentage distribution table of top 10 economic activities by sex.
    """
    df = data.copy()
    df.rename(columns={'indd03': 'Economic Activity', 'A01': 'Sex'}, inplace=True)
    df['Economic Activity'] = df['Economic Activity'].astype('category')
    df['Sex'] = df['Sex'].astype('category')
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')
    df['status1'] = df['status1'].astype('category')

    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    table = df_employed.groupby(['Sex', 'Economic Activity'], observed=True).size().unstack(fill_value=0)
    total_counts = table.sum(axis=0).sort_values(ascending=False)
    top10_activities = total_counts.head(10).index
    table_top10 = table[top10_activities]
    table_percentage = table_top10.div(table_top10.sum(axis=1), axis=0) * 100
    table_pct_transposed = table_percentage.T
    table_pct_transposed = table_pct_transposed.loc[top10_activities]

    return table_pct_transposed.round(2)


def analyze_formal_employment(df):
    """
    Analyze formal sector employment by Province and Sex.

    Steps:
    1. Rename columns for clarity.
    2. Filter employed individuals in the formal sector.
    3. Aggregate counts by Province and Sex.
    4. Compute percentage of formal employment per sex.
    5. Pivot table for Province x Sex view.
    6. Fill missing values with 0 and round percentages.

    Parameters:
    - df (pd.DataFrame): Employment survey dataset.

    Returns:
    - pd.DataFrame: Pivot table of formal employment percentages by Province and Sex.
    """
    df = df.rename(columns={
        'A01': 'Sex',
        'employed16': 'Employment',
        'province': 'Province',
        'Prod_unit': 'Economic Sector',
    })
    df['Sex'] = df['Sex'].astype('category')
    df['Economic Sector'] = df['Economic Sector'].astype('category')
    df['Province'] = df['Province'].str.title().str.strip()
    df['Employment'] = pd.to_numeric(df['Employment'], errors='coerce')

    df_employed = df[df['Employment'] == 100]
    df_formal = df_employed[df_employed['Economic Sector'] == 'Formal sector']

    formal_counts = df_formal.groupby(['Province', 'Sex'], observed=False).size().reset_index(name='FormalCount')
    total_by_sex = formal_counts.groupby('Sex', observed=True)['FormalCount'].transform('sum')
    formal_counts['FormalPercent'] = (formal_counts['FormalCount'] / total_by_sex) * 100

    formal_pivot = formal_counts.pivot(index='Province', columns='Sex', values='FormalPercent').fillna(0).sort_index()
    return round(formal_pivot, 1)


def plot_epr_separately(lfs_df):
    """
    Prepare Employment-to-Population Ratio (EPR) by educational attainment and sex.

    Steps:
    1. Standardize Sex column to 'Male'/'Female'.
    2. Group by educational attainment and Sex; compute mean employment rate.
    3. Rename columns for clarity.
    4. Pivot data: educational attainment as rows, Sex as columns.
    5. Round values to 1 decimal place.

    Parameters:
    - lfs_df (pd.DataFrame): LFS dataset with columns 'A01', 'attained', and 'employed16'.

    Returns:
    - pd.DataFrame: Pivot table of EPR by educational attainment and Sex.
    """
    df = lfs_df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})

    grouped = (
        df.groupby(['attained', 'A01'], observed=True)['employed16']
        .mean()
        .reset_index()
        .rename(columns={'A01': 'Sex', 'employed16': 'EPR'})
    )
    grouped['EPR (%)'] = grouped['EPR']

    pivot_df = grouped.pivot(index='attained', columns='Sex', values='EPR (%)').reset_index()
    return pivot_df.round(1)
