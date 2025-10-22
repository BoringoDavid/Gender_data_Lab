"""
this is list of all fucntions used to computer all indicators in  different surveys as available 
for all accredited Analysts to use in their analysis and reports automation generations.
all indicators functions and returned to views.py to be used in dash apps and reports generation.
"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Must be set before importing pyplot
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
from tabulate import tabulate


#=================================Labour Force Survey Indicators Functions ===========================
#=========================================== Start =====================================================================================
# 1 Vulnerable employment as a percentage of total employment , by sex

# === Table Function for indicator 1  table===
def lfs_indicator_1_table(df):
    # Create a copy of the DataFrame to avoid mutating the original dataset
    df = df.copy()

    # Convert 'weight2' to numeric for weighted computations
    df["weight2"] = pd.to_numeric(df["weight2"], errors="coerce")

    # Standardize the sex variable to readable labels
    df["A01"] = df["A01"].replace({'M': 'Male', 'F': 'Female'})

    # Filter dataset to include only employed individuals
    employed = df[df["status1"] == "Employed"]

    # Define employment categories considered as vulnerable
    vulnerable_types = [
        "Own account worker( without regular employees)",
        "Contributing family worker"
    ]

    def vuln_and_other_pct(sub_df):
        """
        Helper function to calculate vulnerable and other employment percentages
        within a subset (e.g., for each sex group).
        """
        total_weight = sub_df["weight2"].sum()
        vuln_weight = sub_df[sub_df["D05"].isin(vulnerable_types)]["weight2"].sum()

        # Compute percentage safely (avoid division by zero)
        vuln_pct = (vuln_weight / total_weight * 100) if total_weight > 0 else np.nan
        other_pct = 100 - vuln_pct if not np.isnan(vuln_pct) else np.nan

        return pd.Series({
            "Vulnerable Employment (%)": float(vuln_pct),
            "Other Employment (%)": float(other_pct)
        })

    # Apply computation by sex (grouped)
    table = employed.groupby("A01").apply(vuln_and_other_pct)

    # Add total row (for all sexes combined)
    total_row = vuln_and_other_pct(employed)
    table.loc["Total"] = total_row

    # Reset index and rename for clean presentation
    table = table.reset_index().rename(columns={"A01": "Sex"})

    # Ensure numeric precision and consistent rounding
    for col in table.columns:
        if col != "Sex":
            table[col] = pd.to_numeric(table[col], errors='coerce').round(1)

    # Convert Sex column to string for rendering in templates
    table["Sex"] = table["Sex"].astype(str)

    # Return the final summary table
    return table


def lfs_indicator_1_figure(df):
    """
    Pie charts of vulnerable vs other employment by sex.
    """
    table = lfs_indicator_1_table(df)
    plot_table = table[table["Sex"] != "Total"]

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, len(plot_table), figsize=(6 * len(plot_table), 6))
    if len(plot_table) == 1:
        axes = [axes]

    colors = ["#33A7DF", "#2D51A1"]

    for i, row in plot_table.iterrows():
        data = [row["Vulnerable Employment (%)"], row["Other Employment (%)"]]
        labels = ["Vulnerable Employment", "Other Employment"]
        axes[i].pie(
            data, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors, wedgeprops={"edgecolor": "black"}
        )
        axes[i].set_title(f"{row['Sex']}", fontsize=12, fontweight="bold")

    plt.suptitle("Vulnerable Employment as % of Total Employment by Sex", fontsize=14, fontweight="bold")
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png", bbox_inches="tight")
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    plt.close()

    return fig, img_base64


 # 3. Distribution of the labour force participation rate by area of residence and       sex (in %)


#=========== Indicator 2 - Unemployment Rate by Sex and Age Group ===

"""
jumped indicator for to be refined later 
"""
# # 3. Distribution of the labour force participation rate by area of residence and sex
# The function to generate the table
def lfs_indicator_3_table(df):
    """
    Generates a table showing the Labour Force Participation Rate (LFPR)
    by area of residence and sex, including national-level summary.

    Parameters:
        df (pd.DataFrame): DataFrame containing 'Code_UR', 'A01', and 'LFPR' columns.

    Returns:
        pd.DataFrame: A pivoted table with 'Area of Residence' and LFPR values.
    """
    # Replace short codes
    df = df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})

    # Group by area and sex
    grouped_data = df.groupby(['Code_UR', 'A01'])['LFPR'].mean().reset_index()

    # National average
    national_data = df.groupby('A01')['LFPR'].mean().reset_index()
    national_data['Code_UR'] = 'National'

    # Combine
    final_data = pd.concat([grouped_data, national_data], ignore_index=True)

    # Pivot
    lfpr_table = final_data.pivot(index="Code_UR", columns="A01", values="LFPR")

    # Formatting
    lfpr_table.columns.name = None
    lfpr_table.index.name = "Area of Residence"
    lfpr_table.reset_index(inplace=True)

    return lfpr_table.round(1)

# the function for generating figure

def lfs_indicator_3_figure(df):
    """
    Plots the Labour Force Participation Rate (LFPR) by area of residence and sex, 
    including a national-level summary.

    Parameters:
        df (pd.DataFrame): DataFrame containing 'Code_UR', 'A01', and 'LFPR' columns.

    Returns:
        fig (matplotlib.figure.Figure): The static matplotlib figure.
        img_base64 (str): Base64-encoded PNG image of the plot.
    """
    # Replace sex codes
    df = df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})

    # Group by area of residence and sex
    grouped_data = df.groupby(['Code_UR', 'A01'])['LFPR'].mean().reset_index()

    # Compute national-level LFPR
    national_data = df.groupby('A01')['LFPR'].mean().reset_index()
    national_data['Code_UR'] = 'National'  # Label for national-level data

    # Combine all data
    final_data = pd.concat([grouped_data, national_data], ignore_index=True)

    # Set Seaborn style
    sns.set_theme(style="whitegrid")

    # Custom gender colors
    color_map = {'Male': '#2D51A1', 'Female': '#33A7DF'}
    palette = [color_map[sex] for sex in final_data['A01'].unique()]

    # Create the grouped bar plot
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        x="Code_UR", y="LFPR", hue="A01", data=final_data,
        palette=palette,
        edgecolor="black"
    )

    # Add values on bars
    for p in ax.patches:
        if p.get_height() > 0:  # Only annotate non-zero values
            ax.annotate(
                f"{p.get_height():.1f}%", 
                (p.get_x() + p.get_width() / 2., p.get_height()), 
                ha="center", va="bottom", 
                fontsize=12, fontweight="bold", color="black"
            )

    # Formatting
    plt.title("Labour Force Participation Rate by Area of Residence and Sex", fontsize=14, fontweight="bold")
    plt.xlabel("Area of Residence", fontsize=12)
    plt.ylabel("Labour Force Participation Rate (%)", fontsize=12)
    plt.xticks(fontsize=12)
    plt.yticks(fontsize=12)
    plt.legend(title="Sex", title_fontsize=12, fontsize=10)

    # Save plot to buffer and encode
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64

# 4. Distribution of the labour force participation rate by age groups and sex (in %)
# The function for generating table

def lfs_indicator_4_table(df):
    """
    Generates a table showing the Labour Force Participation Rate (LFPR) 
    by age groups and sex.

    Parameters:
        df (pd.DataFrame): DataFrame containing 'age10', 'A01' (Sex), and 'LFPR' columns.

    Returns:
        pd.DataFrame: Aggregated table showing LFPR by age groups and sex.
    """

    # Convert columns to appropriate types
    df['age10'] = df['age10'].astype('category')
    df['LFPR'] = df['LFPR'].astype(float)

    # Handle null values
    df = df.dropna(subset=['age10', 'LFPR'])

    # Compute the mean LFPR for each age group and sex
    table = df.groupby(['age10', 'A01'])['LFPR'].mean().unstack().round(1)

    # Rename columns for clarity
    table.columns.name = None
    table.reset_index(inplace=True)
    table.rename(columns={'age10': 'Age Group'}, inplace=True)

    return table.round(2)

# The function to generate figure
def lfs_indicator_4_figure(df):
    """
    Plots the Labour Force Participation Rate (LFPR) by age groups and sex,
    and returns a base64-encoded PNG image to be displayed in Dash.

    Parameters:
        df (pd.DataFrame): DataFrame containing 'age10', 'A01' (Sex), and 'LFPR' columns.

    Returns:
        str: Base64 encoded PNG image.
    """
    # Convert columns into their suitable data types
    df['age10'] = df['age10'].astype('category')
    df['LFPR'] = df['LFPR'].astype(float)

    # Handle null values
    df = df.dropna(subset=['age10', 'LFPR'])

    # Set Seaborn Style
    sns.set_theme(style="whitegrid")

    # Create the bar plot
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        x="age10", y="LFPR", hue="A01", data=df,
        palette=sns.color_palette("husl"),
        edgecolor="black"
    )

    # Add values on bars
    for p in ax.patches:
        if p.get_height() > 0:  # Only annotate non-zero values
            ax.annotate(
                f"{p.get_height():.1f}%", 
                (p.get_x() + p.get_width() / 2., p.get_height()), 
                ha="center", va="bottom", 
                fontsize=12, fontweight="bold", color="black"
            )

    # Formatting
    plt.title("Labour Force Participation Rate by Age Groups and Sex", fontsize=14, fontweight="bold")
    plt.xlabel("Age Groups", fontsize=12)
    plt.ylabel("Labour Force Participation Rate (%)", fontsize=12)
    plt.xticks(fontsize=12)
    plt.yticks(fontsize=12)
    plt.legend(title="Sex", title_fontsize="12", fontsize="10")

    # Save the plot as a PNG image in a buffer
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)

    # Convert the image to base64 encoding to be used in the Dash app
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')

    # Close the plot to avoid display issues
    plt.close()

    return fig, img_base64





        # 5. Distribution of the labour force participation rate by education attainment and sex (in %)

# The function for generating table
def lfs_indicator_5_table(df):
    """
    Generates a table showing LFPR by education attainment and sex.

    Parameters:
        df (pd.DataFrame): DataFrame with 'attained', 'A01', and 'LFPR' columns.

    Returns:
        pd.DataFrame: Pivoted and rounded LFPR table with 'Sex' as rows and education levels as columns.
    """
    df = df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})

    # Group and aggregate
    grouped = df.groupby(['attained', 'A01'])['LFPR'].mean().reset_index()

    # Rename for clarity
    grouped = grouped.rename(columns={'attained': 'Education', 'A01': 'Sex'})

    # Pivot to get table
    table = grouped.pivot(index='Sex', columns='Education', values='LFPR')
    table.columns.name = None
    table.index.name = 'Sex'
    table.reset_index(inplace=True)

    return table.round(2)


# Function for generating figure
def lfs_indicator_5_figure(df):
    """
    Plots static bar chart of LFPR by education level and sex.

    Parameters:
        df (pd.DataFrame): DataFrame with 'attained', 'A01', and 'LFPR' columns.

    Returns:
        tuple: (Matplotlib Figure object, Base64-encoded PNG image)
    """
    df = df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df = df.rename(columns={'attained': 'Education', 'A01': 'Sex'})

    grouped = df.groupby(['Education', 'Sex'])['LFPR'].mean().reset_index()

    sns.set_theme(style="whitegrid")
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        x='Education', y='LFPR', hue='Sex', data=grouped,
        palette={'Male': '#2D51A1', 'Female': '#33A7DF'},
        edgecolor='black'
    )

    for p in ax.patches:
        if p.get_height() > 0:
            ax.annotate(
                f"{p.get_height():.1f}%",
                (p.get_x() + p.get_width() / 2., p.get_height()),
                ha='center', va='bottom',
                fontsize=11, fontweight='bold'
            )

    plt.title("Labour Force Participation Rate by Education and Sex", fontsize=14, fontweight="bold")
    plt.xlabel("Education Level", fontsize=12)
    plt.ylabel("Labour Force Participation Rate (%)", fontsize=12)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=11)
    plt.legend(title="Sex", title_fontsize=12, fontsize=10)

    # Save and encode
    img = io.BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    img.seek(0)
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64


        # 6. Labour Force participation rate 16-24,by sex and by residence

# The function for generating table
def lfs_indicator_6_table(df):
    """
    Generates a table showing LFPR for age group 16–24 by sex and province.

    Parameters:
        df (pd.DataFrame): DataFrame with 'age10', 'A01', 'province', and 'LFPR' columns.

    Returns:
        pd.DataFrame: Pivoted and rounded LFPR table.
    """
    df = df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df = df[df['age10'] == '16-24 yrs']

    grouped = df.groupby(['A01', 'province'])['LFPR'].mean().reset_index()
    grouped.rename(columns={'A01': 'Sex', 'province': 'Province'}, inplace=True)

    table = grouped.pivot(index='Province', columns='Sex', values='LFPR')
    table.columns.name = None
    table.index.name = 'Province'
    table.reset_index(inplace=True)

    return table.round(2)


# The function for generating figure
def lfs_indicator_6_figure(df):
    """
    Plots LFPR for age group 16–24 by sex and province using static bar chart.

    Parameters:
        df (pd.DataFrame): DataFrame with 'age10', 'A01', 'province', and 'LFPR' columns.

    Returns:
        tuple: (Matplotlib Figure object, Base64-encoded PNG image)
    """
    df = df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df = df[df['age10'] == '16-24 yrs']
    df = df.rename(columns={'A01': 'Sex', 'province': 'Province'})

    grouped = df.groupby(['Province', 'Sex'])['LFPR'].mean().reset_index()

    sns.set_theme(style="whitegrid")
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        x='Province', y='LFPR', hue='Sex', data=grouped,
        palette={'Male': '#2D51A1', 'Female': '#33A7DF'},
        edgecolor='black'
    )

    for p in ax.patches:
        if p.get_height() > 0:
            ax.annotate(
                f"{p.get_height():.1f}%",
                (p.get_x() + p.get_width() / 2., p.get_height()),
                ha='center', va='bottom',
                fontsize=11, fontweight='bold'
            )

    plt.title("Labour Force Participation Rate (Age 16–24) by Sex and Province", fontsize=14, fontweight="bold")
    plt.xlabel("Province", fontsize=12)
    plt.ylabel("Labour Force Participation Rate (%)", fontsize=12)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=11)
    plt.legend(title="Sex", title_fontsize=12, fontsize=10)

    img = io.BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    img.seek(0)
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64


        # 7. Employment to population ratio by sex and areas of residence (in %)

# The function for generating table
def lfs_indicator_7_table(df):
    """
    Generates a pivot table of Employment-to-Population Ratio by Sex and Area of Residence.
    
    Parameters:
        df (pd.DataFrame): Must contain 'Code_UR', 'A01', 'employed16', and 'age10'.
        
    Returns:
        pd.DataFrame: Pivot table of EPR by Area of Residence and Sex
    """
    df = df[(df['age10'].notna()) & (df['age10'] != '65+ yrs')].copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})

    grouped = (
        df.groupby(['Code_UR', 'A01'], observed=True)['employed16']
        .mean()
        .reset_index()
        .rename(columns={'Code_UR': 'Area of Residence', 'A01': 'Sex', 'employed16': 'EPR'})
    )

    national = (
        df.groupby('A01', observed=True)['employed16']
        .mean()
        .reset_index()
        .rename(columns={'A01': 'Sex', 'employed16': 'EPR'})
    )
    national['Area of Residence'] = 'National'

    final_df = pd.concat([grouped, national], ignore_index=True)

    pivot = final_df.pivot(index="Area of Residence", columns="Sex", values="EPR")
    pivot.columns.name = None
    pivot.index.name = "Area of Residence"
    pivot.reset_index(inplace=True)

    return pivot.round(2)


# The function for generating figure
def lfs_indicator_7_figure(df):
    """
    Generates a static bar plot of Employment-to-Population Ratio (16–64 years) by Sex and Area of Residence.
    
    Parameters:
        df (pd.DataFrame): Must contain 'Code_UR', 'A01', 'employed16', and 'age10'.
        
    Returns:
        tuple: (Matplotlib figure object, base64 image string)
    """
    df = df[(df['age10'].notna()) & (df['age10'] != '65+ yrs')].copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df = df.rename(columns={'A01': 'Sex', 'Code_UR': 'Area of Residence'})

    grouped = df.groupby(['Area of Residence', 'Sex'], observed=True)['employed16'].mean().reset_index()
    national = df.groupby('Sex', observed=True)['employed16'].mean().reset_index()
    national['Area of Residence'] = 'National'
    
    final_df = pd.concat([grouped, national], ignore_index=True)
    final_df.rename(columns={'employed16': 'EPR (%)'}, inplace=True)

    # Set custom order: Urban, Rural, National
    ordered_areas = sorted(final_df['Area of Residence'].unique(), key=lambda x: (x == 'National', x))
    final_df['Area of Residence'] = pd.Categorical(final_df['Area of Residence'], ordered_areas, ordered=True)

    sns.set_theme(style="whitegrid")
    fig = plt.figure(figsize=(10, 6))
    ax = sns.barplot(
        data=final_df,
        x='Area of Residence',
        y='EPR (%)',
        hue='Sex',
        palette={'Male': '#2D51A1', 'Female': '#33A7DF'},
        edgecolor='black'
    )

    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f"{height:.1f}%", (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=11, fontweight='bold')

    plt.title('Employment-to-Population Ratio (16–64 years) by Sex and Area of Residence', fontsize=14)
    plt.xlabel('Area of Residence')
    plt.ylabel('Employment-to-Population Ratio (%)')
    plt.xticks(rotation=45)
    plt.legend(title='Sex', fontsize=11, title_fontsize=12)

    # Convert to base64 image
    img = io.BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    img.seek(0)
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64




        # 8. Employment to population ratio by attained level of education and sex (in %)

# The function for generating table
def lfs_indicator_8_table(df):
    """
    Creates a pivot table for EPR by Education Level and Sex.
    
    Parameters:
        df (pd.DataFrame): Labour force data containing 'attained', 'A01', and 'employed16'
        
    Returns:
        pd.DataFrame: Pivot table with EPR (%) by education level and sex
    """
    df = df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    
    grouped = (
        df.groupby(['attained', 'A01'], observed=True)['employed16']
        .mean()
        .reset_index()
        .rename(columns={'A01': 'Sex', 'employed16': 'EPR (%)'})
    )
    
    pivot_df = grouped.pivot(index='attained', columns='Sex', values='EPR (%)').reset_index()
    pivot_df.columns.name = None
    return pivot_df.round(1)

# The function for generating figure
def lfs_indicator_8_figure(df):
    """
    Generates a static bar chart of Employment-to-Population Ratio by Education Level and Sex.
    
    Parameters:
        df (pd.DataFrame): Labour force data with 'attained', 'A01', and 'employed16'
        
    Returns:
        tuple: (Matplotlib figure, base64 image string)
    """
    df = df.copy()
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df = df.rename(columns={'A01': 'Sex'})

    grouped = (
        df.groupby(['attained', 'Sex'], observed=True)['employed16']
        .mean()
        .reset_index()
        .rename(columns={'employed16': 'EPR (%)'})
    )

    sns.set_theme(style="whitegrid")
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        data=grouped,
        x='attained',
        y='EPR (%)',
        hue='Sex',
        palette={'Male': '#2D51A1', 'Female': '#33A7DF'},
        edgecolor='black'
    )

    # Add percentage labels on top
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f"{height:.1f}%", (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=10, fontweight='bold')

    plt.title('Employment-to-Population Ratio by Education Level and Sex', fontsize=14)
    plt.xlabel('Attained Education Level')
    plt.ylabel('Employment-to-Population Ratio (%)')
    plt.xticks(rotation=45)
    plt.legend(title='Sex', fontsize=11, title_fontsize=12)
    plt.tight_layout()

    # Convert to base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64



        # 9. Distribution of employed population by status in employment, according to sex (in %)

# The function for generating table
def lfs_indicator_9_table(df):
    """
    Generate a table with % distribution by employment status and sex, with totals.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'employed16', 'status1', 'D05', 'A01'

    Returns:
        pd.DataFrame: Table with columns ['Employment Status', 'Male (%)', 'Female (%)', 'Total (%)']
    """
    df = df.copy()

    # Harmonize employment status labels
    d05_map = {
        "Employee": "Employee/ Paid apprentice & Intern",
        "Paid apprentice/Intern": "Employee/ Paid apprentice & Intern",
        "Employer (with regular employees)": "Employer",
        "Own account worker( without regular employees)": "Own account worker",
        "Member of cooperative": "Member of cooperative",
        "Contributing family worker": "Contributing family worker"
    }

    df['D05'] = df['D05'].astype(str).replace(d05_map)
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Count and convert to percentages
    count_table = df.groupby(['D05', 'A01'], observed=True).size().unstack(fill_value=0)
    percentage_table = count_table.apply(lambda x: 100 * x / x.sum(), axis=0).round(1)

    # Add mean column as "Total (%)"
    percentage_table['Total (%)'] = percentage_table.mean(axis=1)

    # Rename columns
    percentage_table = percentage_table.rename(columns={
        'Male': 'Male (%)',
        'Female': 'Female (%)'
    })

    # Sort and reset index
    percentage_table = percentage_table.sort_values(by='Total (%)', ascending=False).reset_index()
    percentage_table = percentage_table.rename(columns={'D05': 'Employment Status'})

    # Add total row
    total_row = {
        'Employment Status': 'Total',
        'Male (%)': percentage_table['Male (%)'].sum(),
        'Female (%)': percentage_table['Female (%)'].sum(),
        'Total (%)': percentage_table['Total (%)'].sum()
    }
    final_table = pd.concat([percentage_table, pd.DataFrame([total_row])], ignore_index=True)

    return final_table.round(1)


# The function for generating figure
def lfs_indicator_9_figure(df):
    """
    Generate a static grouped bar chart of employment status distribution by sex,
    ordered by total percentage, with custom colors.

    Parameters:
        df (pd.DataFrame): Labour force data with 'employed16', 'status1', 'D05', 'A01'

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()

    # Mapping similar employment categories
    d05_map = {
        "Employee": "Employee/ Paid apprentice & Intern",
        "Paid apprentice/Intern": "Employee/ Paid apprentice & Intern",
        "Employer (with regular employees)": "Employer",
        "Own account worker( without regular employees)": "Own account worker",
        "Member of cooperative": "Member of cooperative",
        "Contributing family worker": "Contributing family worker"
    }

    df['D05'] = df['D05'].astype(str).replace(d05_map)
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})

    # Filter for employed individuals
    df = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Compute percentage table
    count_table = df.groupby(['D05', 'A01'], observed=True).size().unstack(fill_value=0)
    percentage_table = count_table.apply(lambda x: 100 * x / x.sum(), axis=0).round(1).reset_index()

    # Melt for plotting
    melted_df = percentage_table.melt(id_vars='D05', var_name='Sex', value_name='Percentage')
    melted_df = melted_df.rename(columns={'D05': 'Employment Status'})

    # Compute total percentage to order bars
    totals = melted_df.groupby('Employment Status')['Percentage'].sum().sort_values(ascending=False)
    ordered_statuses = totals.index.tolist()

    # Apply ordering
    melted_df['Employment Status'] = pd.Categorical(
        melted_df['Employment Status'],
        categories=ordered_statuses,
        ordered=True
    )

    # Set theme and plot
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        data=melted_df,
        x='Employment Status',
        y='Percentage',
        hue='Sex',
        palette={'Male': '#33A7DF', 'Female': '#2D51A1'},
        edgecolor='black'
    )

    # Add percentage labels
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{height:.1f}%', (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=9)

    plt.title('Distribution of Employed Population by Status and Sex (%)', fontsize=14)
    plt.ylabel('Percentage (%)')
    plt.xlabel('Employment Status')
    plt.xticks(rotation=45)
    plt.legend(title='Sex')
    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64

 # 21. Unemployment rate by attained level of education and sex among youth aged 16-30 years old (in %)   
 # table for indicator 21    

# The function for generating table
def lfs_indicator_10_table(df):
    """
    Analyze the distribution of employed population by institutional sector and sex,
    and return a percentage distribution table.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'D04' (institutional sector), 
                          'A01' (sex), 'employed16' (employment indicator), 
                          'status1' (employment status).

    Returns:
        pd.DataFrame: Percentage distribution table by institutional sector and sex,
                     including totals for national level.
    """
    df = df.copy()
    
    # Remapping institutional sectors
    d04_map = {
        'Public  institution/enterprise': 'Public Institutions',
        'Mixed public and private enterprise': 'Mixed (Private & Public)',
        'Private/VUP': 'Private',
        ' International NGO/International organisation': 'International Organisation',
        'Local NGO/Religious organisation': 'Local NGO',
        'Cooperative': 'Cooperative',
        'Household': 'Household'
    }

    # Preprocessing
    df['D04'] = df['D04'].astype(str).replace(d04_map)
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')

    # Filtering for employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Group and calculate percentages
    table = df_employed.groupby(['D04', 'A01'], observed=True).size().unstack(fill_value=0)
    table_percentage = table.apply(lambda x: 100 * x / x.sum(), axis=0)
    table_percentage['National level'] = table_percentage.mean(axis=1)
    table_percentage.loc['National level'] = table_percentage.sum(axis=0)
    table_percentage = table_percentage.round(1)
    
    # Reset index to make 'D04' a regular column with the name 'Institutional Sector'
    table_percentage = table_percentage.reset_index()
    table_percentage = table_percentage.rename(columns={'D04': 'Institutional Sector'})
    
    # Remove the columns name to avoid 'Sex' being displayed
    table_percentage.columns.name = None

    return table_percentage

def lfs_indicator_10_figure(df):
    """
    Generate a static grouped bar chart of employed population distribution 
    by institutional sector and sex.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'D04' (institutional sector), 
                          'A01' (sex), 'employed16' (employment indicator), 
                          'status1' (employment status).

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()
    
    # Remapping institutional sectors
    d04_map = {
        'Public  institution/enterprise': 'Public Institutions',
        'Mixed public and private enterprise': 'Mixed (Private & Public)',
        'Private/VUP': 'Private',
        ' International NGO/International organisation': 'International Organisation',
        'Local NGO/Religious organisation': 'Local NGO',
        'Cooperative': 'Cooperative',
        'Household': 'Household'
    }

    # Preprocessing
    df['D04'] = df['D04'].astype(str).replace(d04_map)
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')

    # Filtering for employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Group and calculate percentages
    table = df_employed.groupby(['D04', 'A01'], observed=True).size().unstack(fill_value=0)
    table_percentage = table.apply(lambda x: 100 * x / x.sum(), axis=0).round(1)
    
    # Prepare data for plotting (exclude national level totals)
    bar_data = table_percentage.reset_index()
    bar_data_melted = bar_data.melt(id_vars='D04', var_name='Sex', value_name='Percentage')
    bar_data_melted = bar_data_melted.rename(columns={'D04': 'Institutional Sector'})

    # Compute total percentage to order bars
    totals = bar_data_melted.groupby('Institutional Sector')['Percentage'].sum().sort_values(ascending=False)
    ordered_sectors = totals.index.tolist()

    # Apply ordering
    bar_data_melted['Institutional Sector'] = pd.Categorical(
        bar_data_melted['Institutional Sector'],
        categories=ordered_sectors,
        ordered=True
    )

    # Set theme and plot
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        data=bar_data_melted,
        x='Institutional Sector',
        y='Percentage',
        hue='Sex',
        palette={'Male': '#33A7DF', 'Female': '#2D51A1'},
        edgecolor='black'
    )

    # Add percentage labels
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{height:.1f}%', (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=9)

    plt.title('Distribution of Employed Population by Institutional Sector and Sex (%)', fontsize=14)
    plt.ylabel('Percentage (%)')
    plt.xlabel('Institutional Sector')
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='Sex')
    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64


        # 11. Share of females and males in employment according to institutional sector (in %)

# The function for generating table
def lfs_indicator_11_table(df):
    """
    Analyze the share of females and males in employment by institutional sector,
    and return a percentage distribution table.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'D04' (institutional sector), 
                          'A01' or 'Sex' (sex), 'employed16' (employment indicator), 
                          'status1' (employment status).

    Returns:
        pd.DataFrame: Percentage share table showing distribution of males and females
                     within each institutional sector.
    """
    df = df.copy()
    
    # Use 'A01' if present, else 'Sex'
    sex_col = 'A01' if 'A01' in df.columns else 'Sex'
    required_cols = ['D04', sex_col, 'employed16', 'status1']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

    # Format data
    df['D04'] = df['D04'].astype('category')
    df[sex_col] = df[sex_col].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')
    df['status1'] = df['status1'].astype('category')

    # Filter employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Compute percentage table
    table = df_employed.groupby(['D04', sex_col], observed=True).size().unstack(fill_value=0)
    table_percentage = (table.div(table.sum(axis=1), axis=0) * 100).round(1)
    table_percentage.reset_index(inplace=True)
    table_percentage = table_percentage.rename(columns={'D04': 'Institutional Sector'})
    
    # Remove the columns name to avoid extra label
    table_percentage.columns.name = None

    return table_percentage


def lfs_indicator_11_figure(df):
    """
    Generate a static grouped bar chart showing the share of females and males 
    in employment by institutional sector.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'D04' (institutional sector), 
                          'A01' or 'Sex' (sex), 'employed16' (employment indicator), 
                          'status1' (employment status).

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()
    
    # Use 'A01' if present, else 'Sex'
    sex_col = 'A01' if 'A01' in df.columns else 'Sex'
    required_cols = ['D04', sex_col, 'employed16', 'status1']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

    # Format data
    df['D04'] = df['D04'].astype('category')
    df[sex_col] = df[sex_col].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')
    df['status1'] = df['status1'].astype('category')

    # Filter employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Compute percentage table
    table = df_employed.groupby(['D04', sex_col], observed=True).size().unstack(fill_value=0)
    table_percentage = (table.div(table.sum(axis=1), axis=0) * 100).round(1)
    table_percentage.reset_index(inplace=True)
    
    # Prepare data for plotting
    df_plot = table_percentage.melt(id_vars='D04', var_name='Sex', value_name='Share (%)')
    df_plot = df_plot.rename(columns={'D04': 'Institutional Sector'})

    # Order sectors by total count for better visualization
    sector_order = df_employed.groupby('D04', observed=True).size().sort_values(ascending=False).index.tolist()
    df_plot['Institutional Sector'] = pd.Categorical(
        df_plot['Institutional Sector'],
        categories=sector_order,
        ordered=True
    )
    df_plot = df_plot.sort_values('Institutional Sector')

    # Set theme and plot
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        data=df_plot,
        x='Institutional Sector',
        y='Share (%)',
        hue='Sex',
        palette={'Male': '#33A7DF', 'Female': '#2D51A1'},
        edgecolor='black'
    )

    # Add percentage labels
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{height:.1f}%', (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=9)

    plt.title('Share of Females and Males in Employment by Institutional Sector (%)', fontsize=14)
    plt.ylabel('Percentage (%)')
    plt.xlabel('Institutional Sector')
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='Sex')
    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64



        # 12. Distribution of employed population by economic activity, according to sex (in %)

# The function for generating table
def lfs_indicator_12_table(df):
    """
    Analyze the distribution of employed population by top 10 ISIC high level 
    economic activities according to sex, and return a percentage distribution table.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'indd03' (economic activity), 
                          'A01' (sex), 'employed16' (employment indicator), 
                          'status1' (employment status).

    Returns:
        pd.DataFrame: Percentage distribution table showing top 10 economic activities
                     by sex, with economic activities as rows and sex as columns.
    """
    df = df.copy()
    
    # Rename columns for clarity
    df.rename(columns={'indd03': 'Economic Activity', 'A01': 'Sex'}, inplace=True)

    # Ensure correct data types
    df['Economic Activity'] = df['Economic Activity'].astype('category')
    df['Sex'] = df['Sex'].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')
    df['status1'] = df['status1'].astype('category')

    # Filter for employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Group by Sex and Economic Activity with observed=True
    table = df_employed.groupby(['Sex', 'Economic Activity'], observed=True).size().unstack(fill_value=0)

    # Sum total employment per Economic Activity and get top 10 sorted descending
    total_counts = table.sum(axis=0).sort_values(ascending=False)
    top10_activities = total_counts.head(10).index

    # Filter table to top 10 only
    table_top10 = table[top10_activities]

    # Calculate percentage distribution by Sex (row-wise)
    table_percentage = table_top10.div(table_top10.sum(axis=1), axis=0) * 100

    # Transpose so Economic Activities are rows, Sex are columns
    table_pct_transposed = table_percentage.T

    # Sort Economic Activities in descending order by total employment
    table_pct_transposed = table_pct_transposed.loc[top10_activities]
    
    # Round percentages
    table_pct_transposed = table_pct_transposed.round(1)
    
    # Reset index to make Economic Activity a regular column
    table_pct_transposed = table_pct_transposed.reset_index()
    
    # Remove the columns name to avoid extra label
    table_pct_transposed.columns.name = None

    return table_pct_transposed


def lfs_indicator_12_figure(df):
    """
    Generate a static grouped bar chart showing the distribution of employed population 
    by top 10 ISIC high level economic activities according to sex.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'indd03' (economic activity), 
                          'A01' (sex), 'employed16' (employment indicator), 
                          'status1' (employment status).

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()
    
    # Rename columns for clarity
    df.rename(columns={'indd03': 'Economic Activity', 'A01': 'Sex'}, inplace=True)

    # Ensure correct data types
    df['Economic Activity'] = df['Economic Activity'].astype('category')
    df['Sex'] = df['Sex'].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')
    df['status1'] = df['status1'].astype('category')

    # Filter for employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Group by Sex and Economic Activity with observed=True
    table = df_employed.groupby(['Sex', 'Economic Activity'], observed=True).size().unstack(fill_value=0)

    # Sum total employment per Economic Activity and get top 10 sorted descending
    total_counts = table.sum(axis=0).sort_values(ascending=False)
    top10_activities = total_counts.head(10).index

    # Filter table to top 10 only
    table_top10 = table[top10_activities]

    # Calculate percentage distribution by Sex (row-wise)
    table_percentage = table_top10.div(table_top10.sum(axis=1), axis=0) * 100

    # Transpose so Economic Activities are rows, Sex are columns
    table_pct_transposed = table_percentage.T

    # Sort Economic Activities in descending order by total employment
    table_pct_transposed = table_pct_transposed.loc[top10_activities]

    # Define color palette for the bars
    colors = {'Male': '#33A7DF', 'Female': '#2D51A1'}

    # Set theme and plot
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(14, 7))
    ax = table_pct_transposed.plot(
        kind='bar', 
        ax=plt.gca(),
        edgecolor='black', 
        color=[colors.get(col, '#999999') for col in table_pct_transposed.columns]
    )
    
    plt.title("Distribution of Employed Population by Top 10 ISIC High Level Economic Activities, According to Sex (%)", 
              fontsize=14, fontweight='bold')
    plt.xlabel("Economic Activity", fontsize=12)
    plt.ylabel("Distribution (%)", fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.legend(title="Sex")
    plt.grid(axis='y', linestyle='--', alpha=0.7)

    # Add percentage labels on each bar
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{height:.1f}%',
                        (p.get_x() + p.get_width() / 2, height),
                        ha='center', va='bottom', fontsize=9, color='black')

    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64



        # 13. Employment rate in formal by sex and by residence

# The function for generating table
def lfs_indicator_13_table(df):
    """
    Analyze formal employment percentage by province and sex,
    and return a percentage distribution table.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'A01' (sex), 
                          'employed16' (employment indicator), 'province' (province),
                          'Prod_unit' (economic sector).

    Returns:
        pd.DataFrame: Percentage distribution table showing formal employment
                     by province and sex.
    """
    df = df.copy()
    
    # Rename columns for clarity
    df = df.rename(columns={
        'A01': 'Sex',
        'employed16': 'Employment',
        'province': 'Province',
        'Prod_unit': 'Economic Sector',
    })

    # Clean data types and values
    df['Sex'] = df['Sex'].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['Economic Sector'] = df['Economic Sector'].astype('category')
    df['Province'] = df['Province'].str.title().str.strip()
    df['Employment'] = pd.to_numeric(df['Employment'], errors='coerce')

    # Filter: employed and in formal sector
    df_employed = df[df['Employment'] == 100]
    df_formal = df_employed[df_employed['Economic Sector'] == 'Formal sector']

    # Calculate formal employment percentage by Province and Sex
    formal_counts = df_formal.groupby(['Province', 'Sex'], observed=False).size().reset_index(name='FormalCount')
    total_by_sex = formal_counts.groupby('Sex', observed=True)['FormalCount'].transform('sum')
    formal_counts['FormalPercent'] = (formal_counts['FormalCount'] / total_by_sex) * 100
    
    # Pivot table
    formal_pivot = formal_counts.pivot(index='Province', columns='Sex', values='FormalPercent').fillna(0)
    formal_pivot = formal_pivot.round(2).sort_index()
    
    # Reset index to make Province a regular column
    formal_pivot = formal_pivot.reset_index()
    
    # Remove the columns name to avoid extra label
    formal_pivot.columns.name = None

    return formal_pivot


def lfs_indicator_13_figure(df):
    """
    Generate a static grouped bar chart showing formal employment percentage 
    by province and sex.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'A01' (sex), 
                          'employed16' (employment indicator), 'province' (province),
                          'Prod_unit' (economic sector).

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()
    
    # Rename columns for clarity
    df = df.rename(columns={
        'A01': 'Sex',
        'employed16': 'Employment',
        'province': 'Province',
        'Prod_unit': 'Economic Sector',
    })

    # Clean data types and values
    df['Sex'] = df['Sex'].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['Economic Sector'] = df['Economic Sector'].astype('category')
    df['Province'] = df['Province'].str.title().str.strip()
    df['Employment'] = pd.to_numeric(df['Employment'], errors='coerce')

    # Filter: employed and in formal sector
    df_employed = df[df['Employment'] == 100]
    df_formal = df_employed[df_employed['Economic Sector'] == 'Formal sector']

    # Calculate formal employment percentage by Province and Sex
    formal_counts = df_formal.groupby(['Province', 'Sex'], observed=False).size().reset_index(name='FormalCount')
    total_by_sex = formal_counts.groupby('Sex', observed=True)['FormalCount'].transform('sum')
    formal_counts['FormalPercent'] = (formal_counts['FormalCount'] / total_by_sex) * 100
    
    # Pivot and prepare data for plotting
    formal_pivot = formal_counts.pivot(index='Province', columns='Sex', values='FormalPercent').fillna(0).sort_index()
    plot_df = formal_pivot.reset_index().melt(id_vars='Province', var_name='Sex', value_name='FormalPercent')

    # Set theme and plot
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        data=plot_df,
        x='Province',
        y='FormalPercent',
        hue='Sex',
        palette={'Male': '#33A7DF', 'Female': '#2D51A1'},  # Green and Blue
        edgecolor='black'
    )

    # Add percentage labels
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{height:.1f}%', (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=9)

    plt.title('Formal Employment Percentage by Province and Sex', fontsize=14, fontweight='bold')
    plt.ylabel('Formal Employment (%)', fontsize=12)
    plt.xlabel('Province', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='Sex')
    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64


        # 14. Employment rate in informal by sex and by residence

# The function for generating table
def lfs_indicator_14_table(df):
    """
    Analyze informal employment percentage by province and sex,
    and return a percentage distribution table.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'A01' (sex), 
                          'employed16' (employment indicator), 'province' (province),
                          'Prod_unit' (economic sector).

    Returns:
        pd.DataFrame: Percentage distribution table showing informal employment
                     by province and sex.
    """
    df = df.copy()
    
    # Rename columns for clarity
    df = df.rename(columns={
        'A01': 'Sex',
        'employed16': 'Employment',
        'province': 'Province',
        'Prod_unit': 'Economic Sector',
    })

    # Clean data types and values
    df['Sex'] = df['Sex'].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['Economic Sector'] = df['Economic Sector'].astype('category')
    df['Province'] = df['Province'].str.title().str.strip()
    df['Employment'] = pd.to_numeric(df['Employment'], errors='coerce')

    # Filter: employed and in informal sector
    df_employed = df[df['Employment'] == 100]
    df_informal = df_employed[df_employed['Economic Sector'] == 'Informal Sector']

    # Calculate informal employment percentage by Province and Sex
    informal_counts = df_informal.groupby(['Province', 'Sex'], observed=True).size().reset_index(name='InformalCount')
    total_by_sex = informal_counts.groupby('Sex', observed=True)['InformalCount'].transform('sum')
    informal_counts['InformalPercent'] = (informal_counts['InformalCount'] / total_by_sex) * 100
    
    # Pivot table
    informal_pivot = informal_counts.pivot(index='Province', columns='Sex', values='InformalPercent').fillna(0)
    informal_pivot = informal_pivot.round(2).sort_index()
    
    # Reset index to make Province a regular column
    informal_pivot = informal_pivot.reset_index()
    
    # Remove the columns name to avoid extra label
    informal_pivot.columns.name = None

    return informal_pivot


def lfs_indicator_14_figure(df):
    """
    Generate a static grouped bar chart showing informal employment percentage 
    by province and sex.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'A01' (sex), 
                          'employed16' (employment indicator), 'province' (province),
                          'Prod_unit' (economic sector).

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()
    
    # Rename columns for clarity
    df = df.rename(columns={
        'A01': 'Sex',
        'employed16': 'Employment',
        'province': 'Province',
        'Prod_unit': 'Economic Sector',
    })

    # Clean data types and values
    df['Sex'] = df['Sex'].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['Economic Sector'] = df['Economic Sector'].astype('category')
    df['Province'] = df['Province'].str.title().str.strip()
    df['Employment'] = pd.to_numeric(df['Employment'], errors='coerce')

    # Filter: employed and in informal sector
    df_employed = df[df['Employment'] == 100]
    df_informal = df_employed[df_employed['Economic Sector'] == 'Informal Sector']

    # Calculate informal employment percentage by Province and Sex
    informal_counts = df_informal.groupby(['Province', 'Sex'], observed=True).size().reset_index(name='InformalCount')
    total_by_sex = informal_counts.groupby('Sex', observed=True)['InformalCount'].transform('sum')
    informal_counts['InformalPercent'] = (informal_counts['InformalCount'] / total_by_sex) * 100
    
    # Pivot and prepare data for plotting
    informal_pivot = informal_counts.pivot(index='Province', columns='Sex', values='InformalPercent').fillna(0).sort_index()
    plot_df = informal_pivot.reset_index().melt(id_vars='Province', var_name='Sex', value_name='InformalPercent')

    # Set theme and plot
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        data=plot_df,
        x='Province',
        y='InformalPercent',
        hue='Sex',
        palette={'Male': '#33A7DF', 'Female': '#2D51A1'},  # Orange and Green
        edgecolor='black'
    )

    # Add percentage labels
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{height:.1f}%', (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=9)

    plt.title('Informal Employment Percentage by Province and Sex', fontsize=14, fontweight='bold')
    plt.ylabel('Informal Employment (%)', fontsize=12)
    plt.xlabel('Province', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='Sex')
    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64


        # 15. Average monthly income (in Frws) from main employment by attained level of education and sex


# The function for generating table
def lfs_indicator_15_table(df):
    """
    Analyze average monthly income from main employment by education level and sex,
    and return a summary table.
    """

    df = df.copy()
    income_col = 'cash'
    edu_col = 'attained'
    sex_col = 'A01'
    emp_col = 'isco2digit'

    # Filter to employed people with income and education info
    df_filtered = df[
        (df[emp_col].notnull()) &
        (df[income_col].notnull()) &
        (df[edu_col].notnull())
    ]
    
    # Map sex codes to readable labels
    df_filtered[sex_col] = df_filtered[sex_col].replace({'M': 'Male', 'F': 'Female'})

    # Group by education and sex
    summary = df_filtered.groupby([edu_col, sex_col], observed=True)[income_col].mean().reset_index()

    # Pivot to wide format for tabular output
    summary_table = summary.pivot(index=edu_col, columns=sex_col, values=income_col).round(1).fillna(0)

    # ✅ Apply thousands separator with one decimal point
    summary_table = summary_table.applymap(lambda x: f"{x:,.1f}")

    # Reset index to make education level a regular column
    summary_table = summary_table.reset_index()
    summary_table = summary_table.rename(columns={edu_col: 'Education Level'})

    # Remove the columns name to avoid extra label
    summary_table.columns.name = None

    return summary_table



def lfs_indicator_15_figure(df):
    """
    Generate a static grouped bar chart showing average monthly income from main 
    employment by education level and sex.

    Parameters:
        df (pd.DataFrame): Labour force data
        income_col (str): Column name for income (default: 'cash')
        edu_col (str): Column name for education level (default: 'attained')
        sex_col (str): Column name for sex (default: 'A01')
        emp_col (str): Column name for employment indicator (default: 'isco2digit')

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()
    income_col='cash'
    edu_col='attained'
    sex_col='A01'
    emp_col='isco2digit'
    
    # Filter to employed people with income and education info
    df_filtered = df[(df[emp_col].notnull()) & (df[income_col].notnull()) & (df[edu_col].notnull())]
    
    # Map sex codes to labels
    df_filtered[sex_col] = df_filtered[sex_col].replace({'M': 'Male', 'F': 'Female'})

    # Group by education and sex
    summary = df_filtered.groupby([edu_col, sex_col], observed=True)[income_col].mean().reset_index()
    
    # Prepare data for plotting
    plot_df = summary.copy()
    plot_df.columns = ['Education Level', 'Sex', 'Avg Income']
    
    # Sort by average income for better visualization
    edu_order = plot_df.groupby('Education Level')['Avg Income'].mean().sort_values(ascending=False).index
    plot_df['Education Level'] = pd.Categorical(plot_df['Education Level'], categories=edu_order, ordered=True)
    plot_df = plot_df.sort_values('Education Level')

    # Set theme and plot
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(14, 7))
    ax = sns.barplot(
        data=plot_df,
        x='Education Level',
        y='Avg Income',
        hue='Sex',
        palette={'Male': '#33A7DF', 'Female': '#2D51A1'},
        edgecolor='black'
    )

    # Add income labels
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{int(height):,}', (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=9)

    plt.title('Average Monthly Income by Education Level and Sex (Main Employment)', 
              fontsize=14, fontweight='bold')
    plt.ylabel('Avg Monthly Income (Frws)', fontsize=12)
    plt.xlabel('Attained Level of Education', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='Sex')
    
    # Format y-axis to show thousands separator
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    
    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64


# 17. Average monthly income (in Frws) from main employment by age group and sex
def lfs_indicator_16_table(df):
    """
    Generate a table of weighted mean cash by Urban/Rural code (Code_UR) and sex,
    including row totals, column totals, and grand total.
    Returns formatted values with 1 decimal place and thousands separator.
    """
    df = df.copy()

    # Ensure numeric types
    df['cash'] = pd.to_numeric(df['cash'], errors='coerce')
    df['weight2'] = pd.to_numeric(df['weight2'], errors='coerce')

    # Drop missing values
    df_clean = df.dropna(subset=['Code_UR', 'A01', 'cash', 'weight2'])

    # Standardize sex labels
    df_clean['A01'] = df_clean['A01'].replace({'M': 'Male', 'F': 'Female'})

    # Function to compute weighted mean
    def weighted_mean(sub_df):
        return np.average(sub_df['cash'], weights=sub_df['weight2']) if len(sub_df) > 0 else np.nan

    # Pivot table: weighted mean cash by Code_UR and sex
    grouped = df_clean.groupby(['Code_UR', 'A01'], observed=True).apply(weighted_mean).reset_index(name='Weighted Mean')
    pivot_table = grouped.pivot(index='Code_UR', columns='A01', values='Weighted Mean')

    # Ensure both Male and Female columns exist
    for sex in ['Male', 'Female']:
        if sex not in pivot_table.columns:
            pivot_table[sex] = np.nan

    # Row totals
    pivot_table['Total'] = pivot_table.apply(lambda row: weighted_mean(df_clean[df_clean['Code_UR'] == row.name]), axis=1)

    # Reset index to make 'Code_UR' a column
    pivot_table = pivot_table.reset_index()

    # Ensure column order
    pivot_table = pivot_table[['Code_UR', 'Male', 'Female', 'Total']]

    # Column totals (overall row)
    col_totals = {
        'Code_UR': 'Overall',
        'Male': weighted_mean(df_clean[df_clean['A01'] == 'Male']),
        'Female': weighted_mean(df_clean[df_clean['A01'] == 'Female']),
        'Total': weighted_mean(df_clean)
    }

    final_table = pd.concat([pivot_table, pd.DataFrame([col_totals])], ignore_index=True)

    # ✅ Format numeric values with 1 decimal + thousand separator
    for col in ['Male', 'Female', 'Total']:
        final_table[col] = final_table[col].apply(
            lambda x: f"{x:,.1f}" if pd.notnull(x) else ""
        )

    # Rename columns for clarity
    final_table = final_table.rename(columns={'Code_UR': 'Urban&Rural'})

    return final_table

# # The function for generating table
# def lfs_indicator_17_table(df):
#     """
#     Analyze average monthly income from main employment by age group and sex,
#     and return a summary table.

#     Parameters:
#         df (pd.DataFrame): Labour force data
#         income_col (str): Column name for income (default: 'cash')

#     Returns:
#         pd.DataFrame: Average monthly income table by age group and sex.
#     """
#     df = df.copy()
#     income_col='cash'
    
#     # Filter employed people (i.e., those with valid isco2digit and income)
#     df_filtered = df[(df['isco2digit'].notnull()) & (df[income_col].notnull())]
    
#     # Map sex codes to labels
#     df_filtered['A01'] = df_filtered['A01'].replace({'M': 'Male', 'F': 'Female'})

#     # Group and calculate mean monthly income
#     summary = df_filtered.groupby(['age10', 'A01'], observed=False)[income_col].mean().reset_index()
#     summary_pivot = summary.pivot(index='age10', columns='A01', values=income_col).round(0).fillna(0)
    
#     # Reset index to make age group a regular column
#     summary_pivot = summary_pivot.reset_index()
#     summary_pivot = summary_pivot.rename(columns={'age10': 'Age Group'})
    
#     # Remove the columns name to avoid extra label
#     summary_pivot.columns.name = None

#     return summary_pivot

# The function for generating table
def lfs_indicator_17_table(df):
    """
    Analyze average monthly income from main employment by age group and sex,
    and return a summary table formatted with thousands separators and one decimal point.
    """

    df = df.copy()
    income_col = 'cash'
    
    # Filter employed people (i.e., those with valid isco2digit and income)
    df_filtered = df[(df['isco2digit'].notnull()) & (df[income_col].notnull())]
    
    # Map sex codes to readable labels
    df_filtered['A01'] = df_filtered['A01'].replace({'M': 'Male', 'F': 'Female'})

    # Group and calculate mean monthly income
    summary = df_filtered.groupby(['age10', 'A01'], observed=False)[income_col].mean().reset_index()

    # Pivot to wide format
    summary_pivot = summary.pivot(index='age10', columns='A01', values=income_col).round(1).fillna(0)

    # ✅ Apply thousands separator with one decimal point
    summary_pivot = summary_pivot.applymap(lambda x: f"{x:,.1f}")

    # Reset index to make age group a regular column
    summary_pivot = summary_pivot.reset_index()
    summary_pivot = summary_pivot.rename(columns={'age10': 'Age Group'})

    # Remove the columns name to avoid extra label
    summary_pivot.columns.name = None

    return summary_pivot


def lfs_indicator_17_figure(df):
    """
    Generate a static grouped bar chart showing average monthly income from main 
    employment by age group and sex.

    Parameters:
        df (pd.DataFrame): Labour force data
        income_col (str): Column name for income (default: 'cash')

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()
    income_col='cash'
    
    # Filter employed people (i.e., those with valid isco2digit and income)
    df_filtered = df[(df['isco2digit'].notnull()) & (df[income_col].notnull())]
    
    # Map sex codes to labels
    df_filtered['A01'] = df_filtered['A01'].replace({'M': 'Male', 'F': 'Female'})

    # Group and calculate mean monthly income
    summary = df_filtered.groupby(['age10', 'A01'], observed=False)[income_col].mean().reset_index()
    summary_pivot = summary.pivot(index='age10', columns='A01', values=income_col).round(0).fillna(0)

    # Prepare data for plotting (drop 'Total' row if exists)
    plot_df = summary_pivot.drop(index='Total', errors='ignore').reset_index().melt(
        id_vars='age10', var_name='Sex', value_name='Avg Income'
    )
    plot_df = plot_df.rename(columns={'age10': 'Age Group'})

    # Set theme and plot
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(14, 7))
    ax = sns.barplot(
        data=plot_df,
        x='Age Group',
        y='Avg Income',
        hue='Sex',
        palette={'Male': '#33A7DF', 'Female': '#2D51A1'},
        edgecolor='black'
    )

    # Add income labels
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{int(height):,}', (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=9)

    plt.title('Average Monthly Income by Age Group and Sex (Main Employment)', 
              fontsize=14, fontweight='bold')
    plt.ylabel('Avg Monthly Income (Frws)', fontsize=12)
    plt.xlabel('Age Group', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='Sex')
    
    # Format y-axis to show thousands separator
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    
    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64


        # 18. Labour force participation rate among person with disability and sex (in %)

# The function for generating table
def lfs_indicator_18_table(df):
    """
    Returns an interactive table of weighted mean LFPR by Disability status and A01 (sex),
    including correct weighted row and column totals using 'weight2' as weights.
    """
    # Drop missing data
    data = df[['disable', 'A01', 'LFPR', 'weight2']].dropna()

    # Replace 0/1 with 'No'/'Yes'
    data['Disability status'] = data['disable'].replace({0: 'No', 1: 'Yes'})

    # Define custom weighted mean function
    def wmean(x):
        return np.average(x['LFPR'], weights=x['weight2'])

    # Pivot by group
    grouped = (
        data
        .groupby(['Disability status', 'A01'], observed=True)
        .apply(wmean)
        .reset_index(name='Weighted_LFPR')
    )

    pivot_table = grouped.pivot(index='Disability status', columns='A01', values='Weighted_LFPR')

    # Compute column 'Total' for each disability status (row total)
    row_totals = (
        data
        .groupby('Disability status')
        .apply(wmean)
    )
    pivot_table['Total'] = row_totals

    # Compute row 'Total' for each A01 (column total)
    col_totals = (
        data
        .groupby('A01')
        .apply(wmean)
    )
    overall_total = wmean(data)  # Total of all
    col_totals['Total'] = overall_total

    # Add final total row
    pivot_table.loc['Total'] = col_totals

    # Round
    pivot_table = pivot_table.round(2)

    # Reset index for display
    display_table = pivot_table.reset_index()

    # Remove the columns name to avoid extra label
    display_table.columns.name = None

    return display_table


        # 19. Employment to population ratio among person with disability and sex (in %)

# The function for generating table
def lfs_indicator_19_table(df):
    """
    Computes weighted mean of 'employed16' by 'A01' where disable == 1,
    including a 'Total' row.
    
    Parameters:
        df (pd.DataFrame): Input dataset is lfs_df
    
    Returns:
        pd.DataFrame: Table with mean_employed16 by A01 and Total
    """
    # Step 1: Filter and drop missing values
    df_filtered = df[
        (df['disable'] == 1) &
        (df['employed16'].notna()) &
        (df['weight2'].notna())
    ]

    # Step 2: Grouped weighted mean
    def weighted_mean(x):
        w = x['weight2']
        v = x['employed16']
        return np.average(v, weights=w) if w.sum() > 0 else np.nan

    result = df_filtered.groupby('A01').apply(weighted_mean).reset_index(name='Mean')
# Step 3: Rename 'A01' to 'Sex'
    result = result.rename(columns={'A01': 'Sex'})
 # Step 4: Add 'Total' row (weighted mean over all filtered data)
    total_mean = np.average(df_filtered['employed16'], weights=df_filtered['weight2'])
    total_row = pd.DataFrame([{'Sex': 'Total', 'Mean': round(total_mean, 2)}])

 # Step 5: Round and combine
    result['Mean'] = result['Mean'].round(2)
    result = pd.concat([result, total_row], ignore_index=True)

    return result


        # 20. Unemployment rate among person with disabilities (in %)

# The function for generating table
def lfs_indicator_20_table(df):
    # Filter and clean data
    df_filtered = df[
        (df['disable'] == 1) & 
        df['UR1'].notna() & 
        df['weight2'].notna()
    ].copy()

    if df_filtered.empty:
        return None

    # Map sex labels
    label_map = {1: 'Male', 2: 'Female'}
    df_filtered['Sex'] = df_filtered['A01'].map(label_map).fillna(df_filtered['A01'])

    # Calculate weighted means
    group_means = (
        df_filtered.groupby('Sex', observed=True)
        .apply(lambda g: np.average(g['UR1'], weights=g['weight2']))
        .round(2)
        .reset_index(name='Mean')
    )

    # Total weighted mean
    total_mean = round(np.average(df_filtered['UR1'], weights=df_filtered['weight2']), 2)
    group_means.loc[len(group_means)] = ['Overall-Unemployment rate', total_mean]

    return group_means



# Unemployment rate by attained level of education and sex among youth aged 16-30 years old (in %)
# The function for generating table
def lfs_indicator_21_table(df):
    """
    Generate a table of weighted mean unemployment rate (UR1) by education level attained and sex,
    including totals recalculated over the full dataset.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'young', 'UR1', 'weight2', 'attained', 'A01'

    Returns:
        pd.DataFrame: Table with columns ['Level of education completed', 'Male (%)', 'Female (%)', 'Total (%)']
    """
    df = df.copy()

    # Standardize sex labels
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})

    # Filter young population with valid UR1, weight, and education data
    df = df[(df['young'] == 1) & df['UR1'].notna() & df['weight2'].notna() & df['attained'].notna()]

    # Function to compute weighted mean
    def weighted_mean(sub_df):
        return np.average(sub_df['UR1'], weights=sub_df['weight2']) if sub_df['weight2'].sum() > 0 else np.nan

    # Compute weighted mean UR1 by education level and sex
    grouped = df.groupby(['attained', 'A01'], observed=True).apply(weighted_mean).unstack()

    # Add a Total column as the weighted mean across sexes per education level
    grouped['Total (%)'] = grouped.mean(axis=1)

    # Rename columns for clarity
    grouped = grouped.rename(columns={
        'Male': 'Male (%)',
        'Female': 'Female (%)'
    })

    # Reset index and rename for the education column
    grouped = grouped.reset_index().rename(columns={'attained': 'Level of education completed'})

    # Sort rows by Total (%) descending
    grouped = grouped.sort_values(by='Total (%)', ascending=False)

    # Add a total row: weighted mean UR1 across all individuals per sex
    total_row = {
        'Level of education completed': 'Total',
        'Male (%)': weighted_mean(df[df['A01'] == 'Male']),
        'Female (%)': weighted_mean(df[df['A01'] == 'Female']),
        'Total (%)': weighted_mean(df)  # weighted mean across entire population
    }
    final_table = pd.concat([grouped, pd.DataFrame([total_row])], ignore_index=True)

    # Round all values to 1 decimal for presentation
    return final_table.round(1)

# Trend of labour force participation rate by area of residence and sex (in %)
# The function for generating figure

def lfs_indicator_23_table(df):
    """
    Generate a table of weighted mean Labour Force Participation Rate (LFPR)
    by area of residence ('Code_UR') and sex, including totals recalculated
    over the full dataset.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'Code_UR', 'A01', 'LFPR', 'weight2'

    Returns:
        pd.DataFrame: Table with columns ['Urban-Rural', 'Male (%)', 'Female (%)', 'Total (%)']
    """
    df = df.copy()

    # Standardize sex labels
    df['A01'] = df['A01'].replace({1: 'Male', 2: 'Female'})

    # Filter valid LFPR and weight data
    df = df[df['LFPR'].notna() & df['weight2'].notna() & df['Code_UR'].notna()]

    # Function to compute weighted mean
    def weighted_mean(sub_df):
        return np.average(sub_df['LFPR'], weights=sub_df['weight2']) if sub_df['weight2'].sum() > 0 else np.nan

    # Compute weighted mean LFPR by area and sex
    grouped = df.groupby(['Code_UR', 'A01'], observed=True).apply(weighted_mean).unstack()

    # Add Total column: weighted mean across sexes per area
    grouped['Total (%)'] = grouped.mean(axis=1)

    # Rename columns for clarity
    grouped = grouped.rename(columns={
        'Male': 'Male (%)',
        'Female': 'Female (%)'
    })

    # Reset index and rename Code_UR column
    grouped = grouped.reset_index().rename(columns={'Code_UR': 'Urban-Rural'})

    # Add a total row: weighted mean LFPR across all individuals per sex
    total_row = {
        'Urban-Rural': 'Total',
        'Male (%)': weighted_mean(df[df['A01'] == 'Male']),
        'Female (%)': weighted_mean(df[df['A01'] == 'Female']),
        'Total (%)': weighted_mean(df)
    }

    # Concatenate total row
    final_table = pd.concat([grouped, pd.DataFrame([total_row])], ignore_index=True)

    # Round all numeric values to 1 decimal
    return final_table.round(1)


# Trend of labour force participation rate by age groups and sex (in %)

def lfs_indicator_24_table(df):
    """
    Generate a table of weighted mean Labour Force Participation Rate (LFPR)
    by broader age group ('age10') and sex, including totals recalculated
    over the full dataset.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'age10', 'A01', 'LFPR', 'weight2'

    Returns:
        pd.DataFrame: Table with columns ['Broader age group', 'Male (%)', 'Female (%)', 'Total (%)']
    """
    df = df.copy()

    # Standardize sex labels
    df['A01'] = df['A01'].replace({1: 'Male', 2: 'Female'})

    # Filter valid LFPR and weight data
    df = df[df['LFPR'].notna() & df['weight2'].notna() & df['age10'].notna()]

    # Function to compute weighted mean
    def weighted_mean(sub_df):
        return np.average(sub_df['LFPR'], weights=sub_df['weight2']) if sub_df['weight2'].sum() > 0 else np.nan

    # Compute weighted mean LFPR by age group and sex
    grouped = df.groupby(['age10', 'A01'], observed=True).apply(weighted_mean).unstack()

    # Add Total column: weighted mean across sexes per age group
    grouped['Total (%)'] = grouped.mean(axis=1)

    # Rename columns for clarity
    grouped = grouped.rename(columns={
        'Male': 'Male (%)',
        'Female': 'Female (%)'
    })

    # Reset index and rename age10 column
    grouped = grouped.reset_index().rename(columns={'age10': 'Broader age group'})

    # Add a total row: weighted mean LFPR across all individuals per sex
    total_row = {
        'Broader age group': 'Total',
        'Male (%)': weighted_mean(df[df['A01'] == 'Male']),
        'Female (%)': weighted_mean(df[df['A01'] == 'Female']),
        'Total (%)': weighted_mean(df)  # weighted mean across entire population
    }

    # Concatenate total row
    final_table = pd.concat([grouped, pd.DataFrame([total_row])], ignore_index=True)

    # Round all numeric values to 1 decimal
    return final_table.round(1)

#   Share of females and males in employment according to institutional sector (in %)
# Indicator 25 - Table

def lfs_indicator_25_table(df):
    """
    Analyze the share of females and males in employment by institutional sector,
    and return a percentage distribution table.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'D04' (institutional sector), 
                          'A01' or 'Sex' (sex), 'employed16' (employment indicator), 
                          'status1' (employment status).

    Returns:
        pd.DataFrame: Percentage share table showing distribution of males and females
                     within each institutional sector.
    """
    df = df.copy()
    
    # Use 'A01' if present, else 'Sex'
    sex_col = 'A01' if 'A01' in df.columns else 'Sex'
    required_cols = ['D04', sex_col, 'employed16', 'status1']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

    # Format data
    df['D04'] = df['D04'].astype('category')
    df[sex_col] = df[sex_col].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')
    df['status1'] = df['status1'].astype('category')

    # Filter employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Compute percentage table
    table = df_employed.groupby(['D04', sex_col], observed=True).size().unstack(fill_value=0)
    table_percentage = (table.div(table.sum(axis=1), axis=0) * 100).round(1)
    table_percentage.reset_index(inplace=True)
    table_percentage = table_percentage.rename(columns={'D04': 'Institutional Sector'})
    
    # Remove column name for cleaner output
    table_percentage.columns.name = None

    return table_percentage

# Indicator 25 - Figure
def lfs_indicator_25_figure(df):
    """
    Generate a static grouped bar chart showing the share of females and males 
    in employment by institutional sector.

    Parameters:
        df (pd.DataFrame): Labour force data with columns 'D04' (institutional sector), 
                          'A01' or 'Sex' (sex), 'employed16' (employment indicator), 
                          'status1' (employment status).

    Returns:
        tuple: (Matplotlib figure, base64-encoded PNG image)
    """
    df = df.copy()
    
    # Use 'A01' if present, else 'Sex'
    sex_col = 'A01' if 'A01' in df.columns else 'Sex'
    required_cols = ['D04', sex_col, 'employed16', 'status1']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

    # Format data
    df['D04'] = df['D04'].astype('category')
    df[sex_col] = df[sex_col].replace({'M': 'Male', 'F': 'Female'}).astype('category')
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')
    df['status1'] = df['status1'].astype('category')

    # Filter employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Compute percentage table
    table = df_employed.groupby(['D04', sex_col], observed=True).size().unstack(fill_value=0)
    table_percentage = (table.div(table.sum(axis=1), axis=0) * 100).round(1)
    table_percentage.reset_index(inplace=True)

    # Prepare data for plotting
    df_plot = table_percentage.melt(id_vars='D04', var_name='Sex', value_name='Share (%)')
    df_plot = df_plot.rename(columns={'D04': 'Institutional Sector'})

    # Order sectors by total employment size
    sector_order = df_employed.groupby('D04', observed=True).size().sort_values(ascending=False).index.tolist()
    df_plot['Institutional Sector'] = pd.Categorical(
        df_plot['Institutional Sector'],
        categories=sector_order,
        ordered=True
    )
    df_plot = df_plot.sort_values('Institutional Sector')

    # Plot with seaborn
    sns.set_theme(style='whitegrid')
    fig = plt.figure(figsize=(12, 6))
    ax = sns.barplot(
        data=df_plot,
        x='Institutional Sector',
        y='Share (%)',
        hue='Sex',
        palette={'Male': '#33A7DF', 'Female': '#2D51A1'},
        edgecolor='black'
    )

    # Add percentage labels
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(f'{height:.1f}%', (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=9)

    plt.title('Share of Females and Males in Employment by Institutional Sector (%)', fontsize=14)
    plt.ylabel('Percentage (%)')
    plt.xlabel('Institutional Sector')
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='Sex')
    plt.tight_layout()

    # Export as base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()

    return fig, img_base64


#  the function for generating figure for 26

# the indicator 27, Average weekly actual hours spent in employment by sex (in number)

# ==============================
# Indicator 27 - Table Only
# ==============================
def lfs_indicator_27_table(df):
    import numpy as np
    import pandas as pd

    df = df.copy()

    # Replace sex codes if coded as 1/2 or M/F
    df['A01'] = df['A01'].replace({1: 'Male', 2: 'Female', 'M': 'Male', 'F': 'Female'})

    # Weighted mean helper
    def wmean(values, weights):
        valid = values.notna() & weights.notna() & (weights > 0)
        if valid.sum() == 0:
            return np.nan
        return np.average(values[valid], weights=weights[valid])

    # Compute weighted mean by sex
    results = (
        df.groupby('A01')
          .apply(lambda x: wmean(x['usual_h'], x['weight2']))
          .reset_index(name='Mean (hours)')
    )

    # Compute overall total
    total_mean = wmean(df['usual_h'], df['weight2'])
    total_row = pd.DataFrame({'A01': ['Total'], 'Mean (hours)': [total_mean]})

    # Combine
    final_table = pd.concat([results, total_row], ignore_index=True)

    # Rename columns
    final_table = final_table.rename(columns={'A01': 'Sex'})

    # ✅ Round to single decimal point
    final_table['Mean (hours)'] = final_table['Mean (hours)'].round(1)

    # ✅ Optional: Apply thousands separator (if values can be large)
    final_table['Mean (hours)'] = final_table['Mean (hours)'].apply(lambda x: f"{x:,.1f}")

    return final_table


# Indicator 30  - Average weekly actual hours spent in employment by institutional sector and sex (in number)
def lfs_indicator_30_table(df):
    """
    Compute weighted mean of actual hours worked ('act_hrs') by institutional sector
    and sex, including row totals, column totals, and overall total.
    """
    import numpy as np
    import pandas as pd

    df = df.copy()

    # Standardize sex labels
    df['A01'] = df['A01'].replace({1: 'Male', 2: 'Female', 'M': 'Male', 'F': 'Female'})

    # Weighted mean helper
    def wmean(values, weights):
        valid = values.notna() & weights.notna() & (weights > 0)
        if valid.sum() == 0:
            return np.nan
        return np.average(values[valid], weights=weights[valid])

    # Pivot table: weighted mean by sector and sex
    table = df.groupby(['main_sect', 'A01'], observed=True).apply(
        lambda x: wmean(x['act_hrs'], x['weight2'])
    ).unstack()

    # Ensure both Male and Female columns exist
    for col in ['Male', 'Female']:
        if col not in table.columns:
            table[col] = np.nan

    table = table[['Male', 'Female']]  # consistent column order

    # Row totals: weighted mean for all individuals in that sector
    table['Total'] = df.groupby('main_sect', observed=True).apply(
        lambda x: wmean(x['act_hrs'], x['weight2'])
    )

    # Column totals: weighted mean for all individuals of that sex
    col_totals = {}
    for col in ['Male', 'Female']:
        col_totals[col] = wmean(df.loc[df['A01'] == col, 'act_hrs'], df.loc[df['A01'] == col, 'weight2'])

    # Bottom-right overall total
    col_totals['Total'] = wmean(df['act_hrs'], df['weight2'])

    # Append total row
    total_row = pd.DataFrame(col_totals, index=['Total'])
    final_table = pd.concat([table, total_row])

    # Remove extra column names
    final_table.columns.name = None

    # Round and thousands separator
    numeric_cols = final_table.select_dtypes(include=np.number).columns
    final_table[numeric_cols] = final_table[numeric_cols].round(1)
    final_table[numeric_cols] = final_table[numeric_cols].applymap(lambda x: f"{x:,.1f}")

    # Reset index
    final_table = final_table.rename_axis('Sector').reset_index()

    return final_table

# indicator 31 - Unemployment rate by age group and sex (in %)
def lfs_indicator_31_table(df):
    df = df.copy()
    df['A01'] = df['A01'].replace({1: 'Male', 2: 'Female', 'M': 'Male', 'F': 'Female'})

    def wmean(values, weights):
        valid = values.notna() & weights.notna() & (weights > 0)
        if valid.sum() == 0:
            return np.nan
        return np.average(values[valid], weights=weights[valid])

    table = df.groupby(['age10', 'A01'], observed=True).apply(
        lambda x: wmean(x['UR1'], x['weight2'])
    ).unstack(fill_value=np.nan)

    table['Total'] = df.groupby('age10', observed=True).apply(lambda x: wmean(x['UR1'], x['weight2']))

    col_totals = {}
    for col in table.columns:
        col_totals[col] = wmean(df.loc[df['A01'] == col, 'UR1'], df.loc[df['A01'] == col, 'weight2'])
    col_totals['Total'] = wmean(df['UR1'], df['weight2'])
    total_row = pd.DataFrame(col_totals, index=['Total'])

    final_table = pd.concat([table, total_row])
    final_table = final_table.round(2)

    # Reset index and rename properly
    final_table = final_table.reset_index()
    final_table.rename(columns={final_table.columns[0]: 'Age Group'}, inplace=True)
    final_table.columns.name = None

    return final_table

# indicator 32 - Distribution of employed population by economic activity, area of residence, according to sex (in %)
def lfs_indicator_32_table(lfs_df, activity_col="indd03", area_col="Code_UR", 
                            sex_col="A01", status_col="status1", weight_col="weight2"):
    """
    Computes distribution (%) of employed population by economic activity,
    area of residence, and sex, adding simple average totals for Urban and Rural.

    Returns a table with 1 decimal point and formatted for Django HTML rendering.
    """
    import numpy as np
    import pandas as pd

    df = lfs_df.copy()
    df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce")

    # Filter employed population
    employed = df[df[status_col] == "Employed"]

    # Weighted counts by activity, area, and sex
    grouped = (
        employed.groupby([activity_col, area_col, sex_col])[weight_col]
        .sum()
        .reset_index()
    )

    # Total by area and sex
    total_by_area_sex = (
        employed.groupby([area_col, sex_col])[weight_col]
        .sum()
        .reset_index(name="total_weight")
    )

    # Merge totals to calculate %
    merged = grouped.merge(total_by_area_sex, on=[area_col, sex_col])
    merged["Distribution (%)"] = (merged[weight_col] / merged["total_weight"]) * 100

    # Pivot table
    pivot = merged.pivot_table(
        index=activity_col,
        columns=[area_col, sex_col],
        values="Distribution (%)",
        aggfunc="first"
    )

    # Add simple average columns safely
    if ("Urban", "Male") in pivot.columns and ("Urban", "Female") in pivot.columns:
        pivot["Total_Urban"] = (pivot[("Urban", "Male")] + pivot[("Urban", "Female")]) / 2
    else:
        pivot["Total_Urban"] = np.nan

    if ("Rural", "Male") in pivot.columns and ("Rural", "Female") in pivot.columns:
        pivot["Total_Rural"] = (pivot[("Rural", "Male")] + pivot[("Rural", "Female")]) / 2
    else:
        pivot["Total_Rural"] = np.nan

    # Flatten columns
    pivot.columns = [
        f"{col[0]}_{col[1]}" if isinstance(col, tuple) else col
        for col in pivot.columns
    ]

    # Rename index
    pivot = pivot.rename_axis("Economic Activity").reset_index()

    # Define column order safely
    order_cols = ["Economic Activity"]
    for col in ["Urban_Male", "Urban_Female", "Total_Urban", "Rural_Male", "Rural_Female", "Total_Rural"]:
        if col in pivot.columns:
            order_cols.append(col)
    pivot = pivot[order_cols]

    # ✅ Round all numeric columns to 1 decimal and apply formatting
    numeric_cols = pivot.select_dtypes(include=np.number).columns
    pivot[numeric_cols] = pivot[numeric_cols].round(1)
    pivot[numeric_cols] = pivot[numeric_cols].applymap(lambda x: f"{x:,.1f}")

    return pivot


# indicator 34 -Mean monthly cash income (in Frws) from employment of employees at main job by Quintiles and sex
def lfs_indicator_34_table(lfs_df, status_col="D05", income_col="cash",
                           weight_col="weight2", sex_col="A01", quintiles=5):
    """
    Mean monthly cash income (Frws) from employment of employees at main job
    by income quintiles and sex, with 1 decimal and thousands separator.
    """
    import numpy as np
    import pandas as pd

    df = lfs_df.copy()

    # Keep only employees (merge apprentice into employee)
    df[status_col] = df[status_col].replace({"Paid apprentice/Intern": "Employee"})
    df = df[df[status_col] == "Employee"]

    # Drop missing
    df = df.dropna(subset=[income_col, weight_col, sex_col])
    df[income_col] = pd.to_numeric(df[income_col], errors="coerce")
    df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce")

    # Create weighted quintiles
    df = df.sort_values(income_col)
    df["cum_weight"] = df[weight_col].cumsum()
    total_weight = df[weight_col].sum()
    cutoffs = [i / quintiles for i in range(1, quintiles)]
    quintile_edges = [df.loc[df["cum_weight"] >= total_weight * c, income_col].iloc[0] for c in cutoffs]

    df["quintile"] = pd.cut(
        df[income_col],
        bins=[-np.inf] + quintile_edges + [np.inf],
        labels=[f"Q{i}" for i in range(1, quintiles + 1)],
        include_lowest=True
    )

    # Weighted mean function
    def weighted_mean(x):
        return np.average(x[income_col], weights=x[weight_col])

    # Compute weighted mean by sex and quintile
    grouped = df.groupby([sex_col, "quintile"]).apply(weighted_mean).reset_index(name="Mean_Income")

    # Pivot table
    table = grouped.pivot(index="quintile", columns=sex_col, values="Mean_Income")

    # Standardize column names
    table = table.rename(columns={1: "Male", 2: "Female", "M": "Male", "F": "Female"})

    # Remove the pivot column name
    table.columns.name = None

    # Reset index and rename
    table = table.reset_index().rename(columns={"quintile": "Income Quintile"})

    # Round numeric columns to 1 decimal and apply thousands separator
    numeric_cols = table.select_dtypes(include=np.number).columns
    table[numeric_cols] = table[numeric_cols].round(1)
    table[numeric_cols] = table[numeric_cols].applymap(lambda x: f"{x:,.1f}")

    return table


# indicator 35 -Size distribution of income from employment by urban/rural area and sex (in %)

def lfs_indicator_35_table(df, income_col="intcash", area_col="Code_UR", sex_col="A01", weight_col="weight2"):
    """
    Calculates the weighted percentage distribution of income from employment
    by area and sex, with 1 decimal and formatted for Django HTML rendering.

    Parameters:
        df (pd.DataFrame): Labour force survey dataframe.
        income_col (str): Income column.
        area_col (str): Urban/rural column.
        sex_col (str): Sex column.
        weight_col (str): Survey weights column.

    Returns:
        pd.DataFrame: Pivot table of percentage distribution, rounded to 1 decimal.
    """
    import pandas as pd

    df = df.dropna(subset=[sex_col])

    # Weighted sum by area, sex, income
    grouped = df.groupby([area_col, sex_col, income_col])[weight_col].sum().reset_index()

    # Total weight by area and sex
    totals = grouped.groupby([area_col, sex_col])[weight_col].sum().reset_index()
    totals.rename(columns={weight_col: "total_weight"}, inplace=True)

    # Merge totals to calculate percentages
    merged = pd.merge(grouped, totals, on=[area_col, sex_col])
    merged["percent"] = (merged[weight_col] / merged["total_weight"]) * 100

    # Pivot table
    pivot = merged.pivot_table(
        index=income_col,
        columns=[area_col, sex_col],
        values="percent",
        fill_value=0
    )

    # Flatten multi-level columns
    pivot.columns = [f"{col[0]}_{col[1]}" for col in pivot.columns]

    # Round numeric columns to 1 decimal
    numeric_cols = pivot.select_dtypes(include="number").columns
    pivot[numeric_cols] = pivot[numeric_cols].round(1)

    # ✅ Apply thousands separator (optional for %)
    pivot[numeric_cols] = pivot[numeric_cols].applymap(lambda x: f"{x:,.1f}")

    # Reset index for Django/HTML rendering
    pivot = pivot.reset_index().rename(columns={income_col: "Income Category"})

    return pivot

# skipped from 36-38 indicators



# indicator 39 - Average weekly hours actually spent in employment by sex and area of residence (in number)
def lfs_indicator_39_table(df, value_col="usual_h", weight_col="weight2"):
    """
    Compute weighted mean of 'usual_h' by residence (Code_UR) and sex,
    rounded to 1 decimal with thousands separators.
    """
    import numpy as np
    import pandas as pd

    df = df.copy()
    df[value_col] = pd.to_numeric(df[value_col], errors="coerce")
    df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce")

    # Normalize sex column
    df["Sex"] = df["A01"].replace({1: "Male", 2: "Female", "M": "Male", "F": "Female"})

    # Weighted mean function
    def wmean(x):
        mask = (~x[value_col].isna()) & (~x[weight_col].isna()) & (x[weight_col] > 0)
        if mask.sum() == 0:
            return np.nan
        return np.average(x.loc[mask, value_col], weights=x.loc[mask, weight_col])

    # Compute weighted mean
    result = df.groupby(["Code_UR", "Sex"]).apply(wmean).reset_index(name="Mean_Hours")

    # Pivot table
    pivot = result.pivot(index="Code_UR", columns="Sex", values="Mean_Hours")

    # ✅ Remove extra column name created by pivot
    pivot.columns.name = None

    # Ensure both columns exist
    for col in ["Male", "Female"]:
        if col not in pivot.columns:
            pivot[col] = np.nan

    pivot = pivot[["Male", "Female"]]

    # Round and apply thousands separator
    numeric_cols = pivot.select_dtypes(include=np.number).columns
    pivot[numeric_cols] = pivot[numeric_cols].round(1)
    pivot[numeric_cols] = pivot[numeric_cols].applymap(lambda x: f"{x:,.1f}")

    # Reset index and rename
    pivot = pivot.rename_axis("Residence").reset_index()

    return pivot

def lfs_indicator_39_figure(df, value_col="usual_h", weight_col="weight2"):
    """
    Generate base64 PNG figure of mean usual hours by residence and sex,
    based on lfs_indicator_39_table.
    """
    import matplotlib.pyplot as plt
    import seaborn as sns
    import numpy as np
    import pandas as pd
    import io
    import base64

    # Get table
    table = lfs_indicator_39_table(df, value_col=value_col, weight_col=weight_col)

    # Convert formatted strings back to numeric for plotting
    df_plot = table.copy()
    for col in ["Male", "Female"]:
        df_plot[col] = df_plot[col].str.replace(",", "").astype(float)

    # Melt for seaborn plotting
    df_plot = df_plot.melt(id_vars="Residence", var_name="Sex", value_name="Mean Hours")

    # Plot
    sns.set_theme(style="whitegrid")
    fig = plt.figure(figsize=(10, 6))
    ax = sns.barplot(
        data=df_plot,
        x="Residence",
        y="Mean Hours",
        hue="Sex",
        palette={"Male": "#33A7DF", "Female": "#2D51A1"},
        edgecolor="black"
    )

    # Labels on bars
    for p in ax.patches:
        height = p.get_height()
        if not np.isnan(height) and height > 0:
            ax.annotate(f"{height:,.1f}",  # show same formatting as table
                        (p.get_x() + p.get_width() / 2., height), 
                        ha="center", va="bottom", fontsize=9)

    plt.title("Mean Usual Hours by Sex and Residence", fontsize=14)
    plt.ylabel("Mean Usual Hours")
    plt.xlabel("Residence (Code_UR)")
    plt.xticks(rotation=0)
    plt.legend(title="Sex")
    plt.tight_layout()

    # Save figure to base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format="png", bbox_inches="tight")
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    plt.close()

    return fig, img_base64


def lfs_indicator_40_table(df, edu_col="attained", sex_col="A01", hours_col="usual_h", weight_col="weight2"):
    """
    Average weekly hours by sex and education level.
    Includes row totals, column totals, and overall total.
    Rounded to 1 decimal with thousands separators.
    """
    import numpy as np
    import pandas as pd

    df = df.copy()

    # Standardize sex labels
    df[sex_col] = df[sex_col].replace({1: "Male", 2: "Female", "M": "Male", "F": "Female"})

    # Weighted mean helper
    def wmean(values, weights):
        valid = values.notna() & weights.notna() & (weights > 0)
        if valid.sum() == 0:
            return np.nan
        return np.average(values[valid], weights=weights[valid])

    # Weighted mean by education and sex
    table = df.groupby([edu_col, sex_col], observed=True).apply(
        lambda x: wmean(x[hours_col], x[weight_col])
    ).unstack()

    # Ensure both Male and Female columns exist
    for col in ['Male', 'Female']:
        if col not in table.columns:
            table[col] = np.nan

    table = table[['Male', 'Female']]  # consistent column order

    # Row totals: weighted mean across sexes for that education level
    table['Total'] = df.groupby(edu_col, observed=True).apply(
        lambda x: wmean(x[hours_col], x[weight_col])
    )

    # Column totals: weighted mean across all education levels for that sex
    col_totals = {}
    for col in ['Male', 'Female']:
        col_totals[col] = wmean(df.loc[df[sex_col] == col, hours_col],
                                 df.loc[df[sex_col] == col, weight_col])

    # Bottom-right overall total
    col_totals['Total'] = wmean(df[hours_col], df[weight_col])

    # Append total row
    total_row = pd.DataFrame(col_totals, index=['Total'])
    final_table = pd.concat([table, total_row])

    # Round and apply thousands separator
    numeric_cols = final_table.select_dtypes(include=np.number).columns
    final_table[numeric_cols] = final_table[numeric_cols].round(1)
    final_table[numeric_cols] = final_table[numeric_cols].applymap(lambda x: f"{x:,.1f}")

    # Reset index and rename
    final_table = final_table.reset_index()
    final_table.rename(columns={edu_col: "Education Level"}, inplace=True)
    # final_table = final_table.reset_index(drop=True)  # keep old index as column
    if edu_col in final_table.columns:
        final_table.rename(columns={edu_col: "Education Level"}, inplace=True)
    elif "index" in final_table.columns:
        final_table.rename(columns={"index": "Education Level"}, inplace=True)
    final_table.index.name = None
    final_table.columns.name = None

    return final_table


# ---------------- Indicator 42 Table ----------------
def lfs_indicator_42_table(df):
    """
    Indicator 42: Percentage distribution of employed population by status in employment, according to sex.
    Includes row totals and column totals.

    Parameters:
        df (pd.DataFrame): Input dataset with columns 'D05', 'A01', 'employed16', 'status1'.

    Returns:
        pd.DataFrame: Table with % distribution by employment status and sex, plus totals.
    """
    df = df.copy()

    # Harmonize D05 categories
    d05_map = {
        "Employee": "Employee/ Paid apprentice & Intern",
        "Paid apprentice/Intern": "Employee/ Paid apprentice & Intern",
        "Employer (with regular employees)": "Employer",
        "Own account worker( without regular employees)": "Own account worker",
        "Member of cooperative": "Member of cooperative",
        "Contributing family worker": "Contributing family worker"
    }
    df['D05'] = df['D05'].astype(str).replace(d05_map)
    df['A01'] = df['A01'].replace({'M': 'Male', 'F': 'Female'})
    df['employed16'] = pd.to_numeric(df['employed16'], errors='coerce')

    # Keep only employed individuals
    df_employed = df[(df['employed16'] == 100) & (df['status1'] == 'Employed')]

    # Count table (absolute numbers)
    count_table = df_employed.groupby(['D05', 'A01']).size().unstack(fill_value=0)

    # Convert to percentage table (column-wise percentages by sex)
    table_percentage = count_table.div(count_table.sum(axis=0), axis=1) * 100

    # Sort rows by mean share across sexes (for logical ordering)
    table_percentage["SortMean"] = table_percentage.mean(axis=1)
    table_percentage = table_percentage.sort_values(by="SortMean", ascending=False)

    # Add total row (100% per column)
    total_row = pd.DataFrame({col: [100] for col in table_percentage.columns if col != "SortMean"})
    total_row.index = ["Total"]

    # Concatenate
    final_table = pd.concat([table_percentage.drop(columns=["SortMean"]), total_row])

    # Reset index for clean output
    final_table = final_table.reset_index().rename(columns={"D05": "Employment Status"})

    return final_table.round(1)


# def lfs_indicator_43_table(df, weight_col="weight2", value_col="cash"):
#     """
#     Weighted average monthly income by area (Code_UR) and sex (A01).
#     Includes row totals and column totals.
#     """
#     df = df.copy()

#     # Ensure numeric
#     df[value_col] = pd.to_numeric(df[value_col], errors="coerce")
#     df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce")

#     # Standardize sex labels
#     df['A01'] = df['A01'].replace({1: 'Male', 2: 'Female', 'M': 'Male', 'F': 'Female'}).astype('category')

#     # Weighted mean function
#     def wmean(values, weights):
#         mask = values.notna() & weights.notna() & (weights > 0)
#         if mask.sum() == 0:
#             return np.nan
#         return np.average(values[mask], weights=weights[mask])

#     # Weighted mean by area and sex
#     table = df.groupby(['Code_UR', 'A01'], observed=True).apply(
#         lambda x: wmean(x[value_col], x[weight_col])
#     ).unstack(fill_value=np.nan)

#     # Row totals (mean across sexes)
#     table['Total'] = table.mean(axis=1)

#     # Column totals (mean across areas)
#     col_totals = {col: wmean(df.loc[df['A01'] == col, value_col],
#                              df.loc[df['A01'] == col, weight_col])
#                   for col in table.columns}
#     total_row = pd.DataFrame(col_totals, index=['Total'])

#     # Append total row
#     final_table = pd.concat([table, total_row])

#     # Perform rounding only
#     final_table = final_table.round(1)

#     # Reset index for proper top-left naming
#     final_table = final_table.reset_index().rename(columns={'Code_UR': 'Area'})

#     return final_table


def lfs_indicator_43_table(df, weight_col="weight2", value_col="cash"):
    """
    Weighted average monthly income by area (Code_UR) and sex (A01).
    Includes row totals, column totals, and overall total.
    Rounded to 1 decimal with thousands separators.
    """
    import numpy as np
    import pandas as pd

    df = df.copy()

    # Ensure numeric
    df[value_col] = pd.to_numeric(df[value_col], errors="coerce")
    df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce")

    # Standardize sex labels
    df['A01'] = df['A01'].replace({1: 'Male', 2: 'Female', 'M': 'Male', 'F': 'Female'}).astype('category')

    # Weighted mean function
    def wmean(values, weights):
        mask = values.notna() & weights.notna() & (weights > 0)
        if mask.sum() == 0:
            return np.nan
        return np.average(values[mask], weights=weights[mask])

    # Weighted mean by area and sex
    table = df.groupby(['Code_UR', 'A01'], observed=True).apply(
        lambda x: wmean(x[value_col], x[weight_col])
    ).unstack(fill_value=np.nan)

    # Ensure both Male and Female columns exist
    for col in ['Male', 'Female']:
        if col not in table.columns:
            table[col] = np.nan
    table = table[['Male', 'Female']]  # consistent column order

    # Row totals (mean across sexes for that area)
    table['Total'] = table.mean(axis=1)

    # Column totals (mean across all areas for each sex)
    col_totals = {col: wmean(df.loc[df['A01'] == col, value_col],
                             df.loc[df['A01'] == col, weight_col])
                  for col in ['Male', 'Female']}

    # Bottom-right overall total
    col_totals['Total'] = wmean(df[value_col], df[weight_col])

    # Append total row
    total_row = pd.DataFrame(col_totals, index=['Total'])
    final_table = pd.concat([table, total_row])

    # Round numeric values and apply thousands separator
    numeric_cols = final_table.select_dtypes(include=np.number).columns
    final_table[numeric_cols] = final_table[numeric_cols].round(1)
    final_table[numeric_cols] = final_table[numeric_cols].applymap(lambda x: f"{x:,.1f}")

    # Reset index and rename for proper top-left corner
    final_table = final_table.reset_index().rename(columns={'Code_UR': 'Area'})
    if 'index' in final_table.columns:
        final_table.rename(columns={'index': 'Area'}, inplace=True)

    final_table.index.name = None
    final_table.columns.name = None

    return final_table

#=========================================== End =======================================================================================
#============================================EICV INDICATORS============================================================================
#=========================================== Start =====================================================================================
# 1. Population structure (%), by sex and five-year age group.
# The function for generating table
def population_structure_by_sex_five_year_group(df):
    # Ensure adult male indicator exists for later use
    df['age'] = pd.to_numeric(df['s1q3y'], errors='coerce')
    df['sex'] = df['s1q1']
    df['is_adult_male'] = (df['sex'] == 'Male') & (df['age'] >= 18)

    # ================= Table 2.1 =================
    bins = list(range(0, 70, 5)) + [float('inf')]
    labels = ['0-4', '5-9', '10-14', '15-19', '20-24', '25-29',
            '30-34', '35-39', '40-44', '45-49', '50-54',
            '55-59', '60-64', '65+']
    df['age_group'] = pd.cut(df['age'], bins=bins, labels=labels, right=False)
    df_clean = df.dropna(subset=['sex', 'age_group', 'weight'])
    pop_dist = df_clean.groupby(['age_group', 'sex'], observed=True)['weight'].sum().unstack(fill_value=0)
    pop_dist['Total'] = pop_dist.sum(axis=1)
    total_population = pop_dist['Total'].sum()
    pop_pct = (pop_dist / total_population * 100).round(1)
    pop_pct['Estimated Total population (000s)'] = (pop_dist['Total'] / 1000).round()
    pop_pct = pop_pct.rename(columns={
        'Male': 'Male (%)', 'Female': 'Female (%)', 'Total': 'Total (%)'
    })
    pop_pct = pop_pct[['Male (%)', 'Female (%)', 'Total (%)', 'Estimated Total population (000s)']]
    all_rw_data = {
        'Male (%)': round((df_clean[df_clean['sex'] == 'Male']['weight'].sum() / total_population) * 100, 1),
        'Female (%)': round((df_clean[df_clean['sex'] == 'Female']['weight'].sum() / total_population) * 100, 1),
        'Total (%)': 100.0,
        'Estimated Total population (000s)': round(total_population / 1000)
    }
    table = pd.concat([pd.DataFrame(all_rw_data, index=['All Rwanda']), pop_pct])
    # pop_pct



    # table = pd.concat([counts_fmt, percents_fmt], axis=1, keys=["Count", "Percentage"])

    # 👇 FLATTEN THE MULTIINDEX
    table.columns = [''.join(col).strip() for col in table.columns.values]
    table.reset_index(inplace=True)

    return table.round(2)

# The function for generating figure
def df_col_rename(df):
    df.rename(columns={
        "ur": "ur",
        "s1q4": "maritalstatus",
        "s1q3y": "age",
        "s1q2": "relation",
        "weight": "weight",
        "province": "province",
        "s1q1": "sex",
        "s5aq1": "type_of_habitat",
        "s5aq11": "occupancy_status",
        "s5dq2": "main_roofing_material",
        "s5dq1": "main_construction_material",
        "s5dq3": "main_floor_material",
        "s5cq18": "main_cooking_fuel",
        "s5cq16": "main_source_of_lighting",
        "s5cq26": "households_with_internet_access",
        "s5cq1": "drinking_water_source",
        "s5cq20": "improved_sanitation",
        "poverty_x": "poverty_level"
    }, inplace=True)
    return df

# Main function
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64

def plot_population_structure_by_sex_five_year_group(df, plot=True):
    # df = df_col_rename(df)
    df['s1q3y'] = pd.to_numeric(df['s1q3y'], errors='coerce')

    # Define age bins and labels
    age_bins = list(range(0, 70, 5)) + [100]
    age_labels = [f'{i}-{i+4}' for i in range(0, 65, 5)] + ['65+']
    df['age_group'] = pd.cut(df['s1q3y'], bins=age_bins, labels=age_labels, right=False)

    # Aggregate by age group and sex
    if 'weight' in df.columns:
        counts = df.groupby(['age_group', 's1q1'])['weight'].sum().unstack(fill_value=0)
    else:
        counts = df.groupby(['age_group', 's1q1']).size().unstack(fill_value=0)

    # Ensure both 'Male' and 'Female' columns exist
    if 'Male' not in counts.columns:
        counts['Male'] = 0
    if 'Female' not in counts.columns:
        counts['Female'] = 0

    # Add totals
    counts['Total'] = counts[['Male', 'Female']].sum(axis=1)
    grand_total = counts['Total'].sum()

    # Percentages
    row_totals = counts[['Male', 'Female']].sum(axis=1)
    percents = counts[['Male', 'Female']].div(row_totals, axis=0) * 100

    # Append total row
    total_row_counts = counts[['Male', 'Female', 'Total']].sum().to_frame().T
    total_row_counts.index = ['Total']
    total_row_percents = total_row_counts[['Male', 'Female']].div(grand_total) * 100

    counts = pd.concat([counts, total_row_counts])
    percents = pd.concat([percents, total_row_percents])

    # Format for display
    counts_fmt = counts.applymap(lambda x: f"{x:,.0f}")
    percents_fmt = percents.applymap(lambda x: f"{x:.1f}%")

    counts_fmt.columns.name = percents_fmt.columns.name = 'sex'
    counts_fmt.index.name = percents_fmt.index.name = 'age_group'

    result = pd.concat([counts_fmt, percents_fmt], axis=1, keys=["Count", "Percentage"])

    # Plot pyramid
    img_base64 = None
    if plot:
        counts_df = counts.loc[age_labels]

        male = -counts_df['Male']
        female = counts_df['Female']
        total_population = female.sum() + (-male).sum()
        age_groups = counts_df.index.astype(str)

        male_percents = (-male / total_population * 100).round(1)
        female_percents = (female / total_population * 100).round(1)

        fig, ax = plt.subplots(figsize=(10, 7))

        bars_male = ax.barh(age_groups, male, color='steelblue', label='Male')
        bars_female = ax.barh(age_groups, female, color='lightcoral', label='Female')

        # Add % labels to male bars (left side)
        for bar, percent in zip(bars_male, male_percents):
            ax.text(bar.get_width() - 500,
                    bar.get_y() + bar.get_height() / 2,
                    f"{percent:.1f}%",
                    ha='right', va='center', color='black', fontsize=9)

        # Add % labels to female bars (right side)
        for bar, percent in zip(bars_female, female_percents):
            ax.text(bar.get_width() + 500,
                    bar.get_y() + bar.get_height() / 2,
                    f"{percent:.1f}%",
                    ha='left', va='center', color='black', fontsize=9)

        ax.set_xlabel("Population")
        ax.set_ylabel("Age Group")
        ax.set_title("Population Pyramid by Sex and Age Group")
        ax.legend()

        # Format x-axis to show absolute values
        xticks = ax.get_xticks()
        ax.set_xticklabels([f'{abs(int(x)):,}' for x in xticks])

        plt.tight_layout()

        # Save the figure into a BytesIO buffer
        img = io.BytesIO()
        plt.savefig(img, format='png')
        img.seek(0)

        # Encode the image to base64
        img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')

        # Close plot
        plt.close()

    return fig, img_base64


# 2. ===================================== Number of Females per 100 Males by Province and Age Group ===============================
import numpy as np
def females_per_100_males(df, survey=None):
    df['age'] = pd.to_numeric(df['s1q3y'], errors='coerce')
    df['sex'] = df['s1q1']
    df['is_adult_male'] = (df['sex'] == 'Male') & (df['age'] >= 18)
    bins = list(range(0, 70, 5)) + [float('inf')]
    labels = ['0-4', '5-9', '10-14', '15-19', '20-24', '25-29',
            '30-34', '35-39', '40-44', '45-49', '50-54',
            '55-59', '60-64', '65+']
    df['age_group'] = pd.cut(df['age'], bins=bins, labels=labels, right=False)

    df_clean = df.dropna(subset=['sex', 'age_group', 'weight','province'])
    prov_dist = df_clean.groupby(['province', 'age_group', 'sex'], observed=True)['weight'].sum().unstack(fill_value=0)
    prov_dist['Females per 100 males'] = (prov_dist['Female'] / prov_dist['Male'] * 100).round(0)
    table_2_2 = prov_dist['Females per 100 males'].unstack(level='province')
    total_sex_dist = df_clean.groupby(['age_group', 'sex'], observed=True)['weight'].sum().unstack(fill_value=0)
    total_sex_dist['Females per 100 males'] = (total_sex_dist['Female'] / total_sex_dist['Male'] * 100).round(0)
    table_2_2['TOTAL'] = total_sex_dist['Females per 100 males']
    total_age = df_clean.groupby('age_group', observed=True)['weight'].sum().round()
    table_2_2['Estimated Total population (000s)'] = (total_age / 1000).round()
    table_2_2

     # 👇 FLATTEN THE MULTIINDEX
    table = table_2_2
    table.columns = [''.join(col).strip() for col in table.columns.values]
    table.reset_index(inplace=True)
    return table.round(2)


# 2a. ============================ Function: Sex of Household Heads by Province =======================================================
def sex_of_household_heads_tbl(df, survey=None):
    member_ship = ''
    absanse = ''
    abs_conf = ''
    hh = ''
    province_order = ''
    if survey == 'eicv4':
        absanse = 's1q8'
        abs_conf= 's1q7'
        df[absanse] = df[absanse].cat.codes
        df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q15'
        province_order = [
        'Kigali City', 'Southern Province', 'Western Province',
        'Northern Province', 'Eastern Province'
         ]
        hh = 'Household head (HH)'
    elif survey == 'eicv5':
        absanse = 's1q8'
        abs_conf= 's1q7'
        df[absanse] = df[absanse].cat.codes
        df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q16'
        province_order = [
        'Kigali City', 'Southern Province', 'Western Province',
        'Northern Province', 'Eastern Province'
        ]
        hh = 'Household head _HH_'
        print(f"============================== {survey} from indicator function ===============================")
    elif survey == 'eicv7':
        absanse = 's1q7'
        abs_conf= 's1q7a'
        # df[absanse] = df[absanse].cat.codes
        df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q14'
        province_order = [
        'City of Kigali', 'Southern', 'Western',
        'Northern', 'Eastern'
        ]
        hh = 'Household head (HH)'
    df['de_facto_female_headed'] = (
            (df['s1q1'] == "Male") &
            (df['s1q2'] == hh) & # 
            ((df[member_ship] == "Yes")) &
            (df[abs_conf] == "Yes") &
            (df[absanse].isin ([4,5,6,7,8,9,10,11,12])) &
            (df['s1q4'].isin([0, 1, 2, 3]))
        )
    
    df['female_headed'] = (
            (df['s1q1'] == "Female") &
            (df['s1q2'] == hh) &
            ((df[member_ship] == "Yes")) 
        )

    df['male_headed'] = (
            (df['s1q1'] == "Male") &
            (df['s1q2'] == hh) &
            ((df[member_ship] == "Yes")) & 
            (~df['de_facto_female_headed'])
        )
  

    df['household_head_type'] = None
    df.loc[df['male_headed'], 'household_head_type'] = 'Male-headed'
    df.loc[df['female_headed'], 'household_head_type'] = 'Female-headed'
    df.loc[df['de_facto_female_headed'], 'household_head_type'] = 'De facto Female-headed'

    # Step 4: Prepare grouped dataset
    hh_df = df[df['household_head_type'].notnull()].copy()
    hh_df['ur_label'] =   ((df['ur'].astype(str)) if 'ur' in df.columns else (df['ur2_2012'].astype(str))) if 'ur' in df.columns else (df['ur2_2012'].astype(str)) #
    hh_df['province_label'] = df['province'].astype(str)
    

    # Step 5: Define weighting and summary functions
    def weighted_percentages(group):
        total_weight = group['weight'].sum()
        shares = (
            group.groupby('household_head_type')['weight']
            .sum()
            .div(total_weight)
            .mul(100)
            .round(1)
        )
        
        return shares

    def get_summary_table_fixed(df, group_col, group_labels):
        result_rows = []
        for label in group_labels:
            group = df[df[group_col] == label]
            if group.empty:
                result_rows.append({
                    'EICV5': label,
                    'Male-headed': 0,
                    'Female-headed': 0,
                    'De facto Female-headed': 0,
                    'Total': 100,
                    'Total number of HHs (000s)': '0'
                })
            else:
                dist = weighted_percentages(group)
                result_rows.append({
                    'EICV5': label,
                    'Male-headed': dist.get('Male-headed', 0),
                    'Female-headed': dist.get('Female-headed', 0),
                    'De facto Female-headed': dist.get('De facto Female-headed', 0),
                    'Total': 100,
                    'Total number of HHs (000s)': f"{int(group['weight'].sum() / 1000):,}"
                })
               
            tbl = pd.DataFrame(result_rows) 
            # print(f'====================================== summary table ===================================')
            # print(tbl)
        return tbl.round(2)

    # Step 6: Build each section of the table
    # National
    national = weighted_percentages(hh_df).to_frame().T
    national['Total'] = 100
    national['Total number of HHs (000s)'] = f"{int(hh_df['weight'].sum() / 1000):,}"
    national.insert(0, 'EICV5', 'Rwanda')

    # Urban/Rural
    urban_rural = get_summary_table_fixed(hh_df, 'ur_label', ['Urban', 'Rural'])

    # Provinces
    
    province = get_summary_table_fixed(hh_df, 'province_label', province_order)

    # Total row = Rwanda row
    total_row = national.copy()
    total_row.iloc[0, 0] = 'Total'

    # Step 7: Combine all sections
    table_2_3 = pd.concat([national, urban_rural, province, total_row], ignore_index=True)

    # Final formatting
    for col in ['Male-headed', 'Female-headed', 'De facto Female-headed']:
        table_2_3[col] = table_2_3[col].astype(float).round(1)

    table_2_3 = table_2_3[[
        'EICV5',
        'Male-headed',
        'Female-headed',
        'De facto Female-headed',
        'Total',
        'Total number of HHs (000s)'
    ]]

    # Display the final table
    table_2_3


    return table_2_3.round(2)

# 2a. Function: Sex of Household Heads by Province
def sex_of_household_heads_plot(df):
    hh = df[df['relation'] == 'Household head _HH_'].copy()

    result = hh.groupby(['province', 'sex']).size().unstack(fill_value=0)
    result['Total'] = result.sum(axis=1)
    result['% Headed by Male'] = (result.get('Male', 0) / result['Total']) * 100
    result['% Headed by Female'] = (result.get('Female', 0) / result['Total']) * 100
    result['% of Total'] = (result['Total'] / result['Total'].sum()) * 100

    for col in ['Male', 'Female', 'Total']:
        if col in result.columns:
            result[col] = result[col].apply(lambda x: f"{x:,}")

    for col in ['% Headed by Male', '% Headed by Female', '% of Total']:
        result[col] = result[col].apply(lambda x: f"{x:.1f}%")

    result.index.name = 'Province'
    result.columns.name = 'Sex of HH Head'

    # Pie chart of total female vs male headed households
    total_counts = hh['sex'].value_counts()
    if set(['Male', 'Female']).issubset(total_counts.index):
        total_counts = total_counts[['Male', 'Female']]

    fig = plt.figure(figsize=(6, 4))
    wedges, texts, autotexts = plt.pie(
        total_counts,
        labels=total_counts.index,
        autopct='%1.1f%%',
        colors=['#4C72B0', '#DD8452'],
        startangle=140,
        labeldistance=0.8
    )

    for text in texts:
        text.set_horizontalalignment('left')

    plt.title('Distribution of Household Heads by Sex (National)')
    plt.axis('equal')
    plt.tight_layout()
    # Save the figure into a BytesIO buffer
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)

    # Encode the image to base64
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')

    # Close plot
    plt.close()

    return fig, img_base64

# 5a. ==================================== Function: Poverty Levels by Sex with Chart ===================================================
def poverty_level_by_sex_plot(merged_df,survey=None):

    
    # Weighted or unweighted counts
    if 'weight' in merged_df.columns:
        grouped = merged_df.groupby(['province', 'ur', 'sex', 'poverty_level'])['weight'].sum()
    else:
        grouped = merged_df.groupby(['province', 'ur', 'sex', 'poverty_level']).size()

    poverty_counts = grouped.unstack(fill_value=0)
    row_totals = poverty_counts.sum(axis=1)
    poverty_percent = poverty_counts.divide(row_totals, axis=0) * 100

    # Combine counts and percentages into one cell
    pov_combined = poverty_counts.copy()
    for col in poverty_counts.columns:
        pov_combined[col] = poverty_counts[col].astype(int).map(lambda x: f"{x:,.0f}") + \
                        ' (' + poverty_percent[col].map(lambda x: f"{x:.1f}%") + ')'

    pov_combined['Total'] = row_totals.map(lambda x: f"{x:,.0f}")
    pov_combined['Total %'] = '100.0%'
    pov_combined.index.name = 'Province, UR, Sex'
    pov_combined.columns.name = 'Poverty Level'

    # Plotting setup
    plot_data = poverty_percent.reset_index().melt(
        id_vars=['province', 'ur', 'sex'],
        var_name='Poverty Level',
        value_name='Weighted Percentage'
    )

    fig = plt.figure(figsize=(14, 5))
    bar_plot = sns.barplot(
        data=plot_data,
        x='province',
        y='Weighted Percentage',
        hue='Poverty Level',
        ci=None
    )

    # Manually add percentage labels on each bar (since bar_label is unavailable)
    for bars in bar_plot.containers:
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                bar_plot.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_y() + height / 2,
                    f'{height:.1f}%',
                    ha='center',
                    va='center',
                    color='white',
                    fontsize=9,
                    weight='bold'
                )

    plt.title('Weighted Poverty Levels by Province')
    plt.ylabel('Weighted Percentage')
    plt.xlabel('Province')
    plt.xticks(rotation=45)
    plt.legend(title='Poverty Level', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    # Save the figure into a BytesIO buffer
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)

    # Encode the image to base64
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')

    # Close plot
    plt.close()

    return fig, img_base64

    # return pov_combined
def poverty_level_by_sex_tbl(df,survey=None):
    member_ship = ''
    absanse = ''
    abs_conf = ''
    province_order = ''
    poverty_remap = ''
    hh = ''
    if survey == 'eicv4':
        absanse = 's1q8'
        abs_conf= 's1q7'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q15'
        province_order = [
        'Kigali City', 'Southern Province', 'Western Province',
        'Northern Province', 'Eastern Province'
         ]
        poverty_remap = {
            1: 'Extremely poor',
            2: 'Moderately poor',
            3: 'Non-poor'
        }
        df['poverty_clean'] = df['poverty']
        hh = 'Household head (HH)'
    elif survey == 'eicv5':
        absanse = 's1q8'
        abs_conf= 's1q7'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q16'
        province_order = [
        'Kigali City', 'Southern Province', 'Western Province',
        'Northern Province', 'Eastern Province'
        ]
        poverty_remap = {
            'Severely poor': 'Extremely poor',
            'Moderately poor': 'Moderately poor',
            'Non Poor': 'Non-poor'
        }
        df['poverty_clean'] = df['poverty'].str.strip()
        hh = 'Household head _HH_'
    elif survey == 'eicv7':
        absanse = 's1q7'
        abs_conf= 's1q7a'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q14'
        province_order = [
        'City of Kigali', 'Southern', 'Western',
        'Northern', 'Eastern'
       ]
        poverty_remap = {
            'Severaly Poor': 'Extremely poor',
            'Moderately poor': 'Moderately poor',
            'Non Poor': 'Non-poor'
        }
        df['poverty_clean'] = df['poverty'].str.strip()
        hh = 'Household head (HH)'
        
    df['de_facto_female_headed'] = (
            (df['s1q1'] == "Male") &
            (df['s1q2'] == hh) & # 
            ((df[member_ship] == "Yes")) &
            (df[abs_conf] == "Yes") &
            (df[absanse].isin ([4,5,6,7,8,9,10,11,12])) &
            (df['s1q4'].isin([0, 1, 2, 3]))
        )
    
    df['female_headed'] = (
            (df['s1q1'] == "Female") &
            (df['s1q2'] == hh) &
            ((df[member_ship] == "Yes")) 
        )

    df['male_headed'] = (
            (df['s1q1'] == "Male") &
            (df['s1q2'] == hh) &
            ((df[member_ship] == "Yes")) & 
            (~df['de_facto_female_headed'])
        )
  
  
  
    # Weighted or unweighted counts
    df['household_head_type'] = None
    df.loc[df['male_headed'], 'household_head_type'] = 'Male headed'
    df.loc[df['female_headed'], 'household_head_type'] = 'Female headed'
    df.loc[df['de_facto_female_headed'], 'household_head_type'] = 'Defacto female headed'

    #merging the dataset
    hh_df = df[df['household_head_type'].notnull()].copy()

    # Step 1: Filter hh_df to only heads (pid == 1) and keep necessary columns
    head_info = hh_df[hh_df['pid'] == 1][['hhid', 'household_head_type']].copy()

    # # Step 2: Merge headship info back into df using hhid
    # df = pd.merge(df, head_info, on='hhid', how='left')



    # Step 3: Clean poverty labels
    # if df['poverty'].dtype == object or df['poverty'].dtype == 'category':
    #     print(f'============================ type in if is ================={df['poverty'].dtype == object}')
    #     df['poverty_clean'] = df['poverty'].str.strip()
    #     poverty_remap = {
    #         'severely poor': 'Extremely poor',
    #         'moderately poor': 'Moderately poor',
    #         'non Poor': 'Non-poor'
    #     }
    # else:
    #     print(f'============================ type in else is ================={df['poverty'].dtype}')
    #     df['poverty_clean'] = df['poverty']
    #     poverty_remap = {
    #         1: 'Extremely poor',
    #         2: 'Moderately poor',
    #         3: 'Non-poor'
    #     }
    # df['poverty_clean'] = df['poverty'].str.strip()
    df['poverty_label'] = df['poverty_clean'].map(poverty_remap)

    # Step 4: Ensure weight is numeric
    df['pop_wt'] = pd.to_numeric(df['pop_wt'], errors='coerce')

    # Step 5: Weighted poverty distribution function
    def weighted_poverty_by_headship_custom(df, weight_col):
        result = []
        headship_types = ['Male headed', 'Female headed', 'Defacto female headed']

        # All households
        total_weight = df[weight_col].sum()
        overall_dist = df.groupby('poverty_label')[weight_col].sum() / total_weight * 100
        row = {
            'Household head': 'All Household',
            'Extremely poor': round(overall_dist.get('Extremely poor', 0), 1),
            'Moderately poor': round(overall_dist.get('Moderately poor', 0), 1),
            'Non-poor': round(overall_dist.get('Non-poor', 0), 1),
            'Total': 100
        }
        result.append(row)

        # By headship type
        for head_type in headship_types:
            group = df[df['household_head_type'] == head_type]
            total_weight = group[weight_col].sum()
            dist = group.groupby('poverty_label')[weight_col].sum() / total_weight * 100
            row = {
                'Household head': head_type,
                'Extremely poor': round(dist.get('Extremely poor', 0), 1),
                'Moderately poor': round(dist.get('Moderately poor', 0), 1),
                'Non-poor': round(dist.get('Non-poor', 0), 1),
                'Total': 100
            }
            result.append(row)
    
        return pd.DataFrame(result)

    # Step 6: Generate table
    table_3_1 = weighted_poverty_by_headship_custom(df, weight_col='pop_wt')

    # Step 7: Smart rounding (1 decimal if needed, else integer)
    def smart_round(value):
        rounded = round(value, 1)
        return int(rounded) if rounded == int(rounded) else rounded

    for col in ['Extremely poor', 'Moderately poor', 'Non-poor']:
        table_3_1[col] = table_3_1[col].apply(smart_round)

    # Step 8:display
    
    return table_3_1.round(2)


""" =============================================== Marital status of household heads ============================="""

def marital_status_of_household_head(df, survey=None):
    member_ship = ''
    absanse = ''
    abs_conf = ''
    province_order = ''
    poverty_remap = ''
    hh = ''
    if survey == 'eicv4':
        absanse = 's1q8'
        abs_conf= 's1q7'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q15'
        province_order = [
        'Kigali City', 'Southern Province', 'Western Province',
        'Northern Province', 'Eastern Province'
         ]
        poverty_remap = {
            1: 'Extremely poor',
            2: 'Moderately poor',
            3: 'Non-poor'
        }
        df['poverty_clean'] = df['poverty']
        hh = 'Household head (HH)'
    elif survey == 'eicv5':
        absanse = 's1q8'
        abs_conf= 's1q7'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q16'
        province_order = [
        'Kigali City', 'Southern Province', 'Western Province',
        'Northern Province', 'Eastern Province'
        ]
        poverty_remap = {
            'Severely poor': 'Extremely poor',
            'Moderately poor': 'Moderately poor',
            'Non Poor': 'Non-poor'
        }
        df['poverty_clean'] = df['poverty'].str.strip()
        hh = 'Household head _HH_'
    elif survey == 'eicv7':
        absanse = 's1q7'
        abs_conf= 's1q7a'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q14'
        province_order = [
        'City of Kigali', 'Southern', 'Western',
        'Northern', 'Eastern'
       ]
        poverty_remap = {
            'Severaly Poor': 'Extremely poor',
            'Moderately poor': 'Moderately poor',
            'Non Poor': 'Non-poor'
        }
        df['poverty_clean'] = df['poverty'].str.strip()
        hh = 'Household head (HH)'
        
    df['de_facto_female_headed'] = (
            (df['s1q1'] == "Male") &
            (df['s1q2'] == hh) & # 
            ((df[member_ship] == "Yes")) &
            (df[abs_conf] == "Yes") &
            (df[absanse].isin ([4,5,6,7,8,9,10,11,12])) &
            (df['s1q4'].isin([0, 1, 2, 3]))
        )
    
    df['female_headed'] = (
            (df['s1q1'] == "Female") &
            (df['s1q2'] == hh) &
            ((df[member_ship] == "Yes")) 
        )

    df['male_headed'] = (
            (df['s1q1'] == "Male") &
            (df['s1q2'] == hh) &
            ((df[member_ship] == "Yes")) & 
            (~df['de_facto_female_headed'])
        )
  


    df['household_head_type'] = None
    df.loc[df['male_headed'], 'household_head_type'] = 'Male-headed'
    df.loc[df['female_headed'], 'household_head_type'] = 'Female-headed'
    df.loc[df['de_facto_female_headed'], 'household_head_type'] = 'De facto Female-headed'

    # Step 4: Prepare grouped dataset
    hh_df = df[df['household_head_type'].notnull()].copy()
    hh_df['ur_label'] = ((df['ur'].astype(str)) if 'ur' in df.columns else (df['ur2_2012'].astype(str))) if 'ur' in df.columns else (df['ur2_2012'].astype(str))
    hh_df['province_label'] = df['province'].astype(str)

    # Step 5: Define weighting and summary functions
    def weighted_percentages(group):
        total_weight = group['weight'].sum()
        shares = (
            group.groupby('household_head_type')['weight']
            .sum()
            .div(total_weight)
            .mul(100)
            .round(1)
        )
        return shares

    def get_summary_table_fixed(df, group_col, group_labels):
        result_rows = []
        for label in group_labels:
            group = df[df[group_col] == label]
            if group.empty:
                result_rows.append({
                    'EICV5': label,
                    'Male-headed': 0,
                    'Female-headed': 0,
                    'De facto Female-headed': 0,
                    'Total': 100,
                    'Total number of HHs (000s)': '0'
                })
            else:
                dist = weighted_percentages(group)
                result_rows.append({
                    'EICV5': label,
                    'Male-headed': dist.get('Male-headed', 0),
                    'Female-headed': dist.get('Female-headed', 0),
                    'De facto Female-headed': dist.get('De facto Female-headed', 0),
                    'Total': 100,
                    'Total number of HHs (000s)': f"{int(group['weight'].sum() / 1000):,}"
                })
                rs_tbl = pd.DataFrame(result_rows)
        return rs_tbl.round(2)

    # Step 6: Build each section of the table
    # National
    national = weighted_percentages(hh_df).to_frame().T
    national['Total'] = 100
    national['Total number of HHs (000s)'] = f"{int(hh_df['weight'].sum() / 1000):,}"
    national.insert(0, 'EICV5', 'Rwanda')

    # Urban/Rural
    urban_rural = get_summary_table_fixed(hh_df, 'ur_label', ['Urban', 'Rural'])

   
    province = get_summary_table_fixed(hh_df, 'province_label', province_order)

    # Total row = Rwanda row
    total_row = national.copy()
    total_row.iloc[0, 0] = 'Total'

    # Step 7: Combine all sections
    table_2_3 = pd.concat([national, urban_rural, province, total_row], ignore_index=True)

    # Final formatting
    for col in ['Male-headed', 'Female-headed', 'De facto Female-headed']:
        table_2_3[col] = table_2_3[col].astype(float).round(1)

    table_2_3 = table_2_3[[
        'EICV5',
        'Male-headed',
        'Female-headed',
        'De facto Female-headed',
        'Total',
        'Total number of HHs (000s)'
    ]]

    # =======================================
    # Assign headship type
    df['household_head_type'] = None
    df.loc[df['male_headed'], 'household_head_type'] = 'Male Headed'
    df.loc[df['female_headed'], 'household_head_type'] = 'Female Headed'
    df.loc[df['de_facto_female_headed'], 'household_head_type'] = 'De facto Female Headed'

    # Step 3: Filter to household heads only
    marital_df = df[df['household_head_type'].notnull()].copy()

    # Step 4: Define mapping for marital status codes to readable labels
    marital_map = {
        0: 'Married monogamously with legal certificate',
        1: 'Married monogamously without legal certificate',
        2: 'Married polygamously',
        3: 'Living together',
        4: 'Divorced',
        5: 'Separated',
        6: 'Single',
        7: 'Widow or widower'
    }

    # Step 5: Create a new column for readable marital status
    marital_df['marital_status'] = marital_df['s1q4'].map(marital_map)

    # Step 6: Calculate weighted totals by marital status and household head type
    # Step 6: Group and summarize
    if not marital_df.empty:
        marital_summary = (
            marital_df.groupby(['marital_status', 'household_head_type'])['weight']
            .sum()
            .unstack(fill_value=0)
        )

        # Remove unwanted column index name
        marital_summary.columns.name = None

        # Ensure all marital categories are represented
        for status in marital_map.values():
            if status not in marital_summary.index:
                marital_summary.loc[status] = [0] * marital_summary.shape[1]

        # Reindex to keep consistent order
        marital_summary = marital_summary.reindex(marital_map.values())

        # Normalize to percentages
        marital_percent = marital_summary.div(marital_summary.sum(axis=0), axis=1) * 100
        marital_percent = marital_percent.round(1).reset_index()

        # Final formatting
        marital_percent = marital_percent[['marital_status', 'Male Headed', 'Female Headed', 'De facto Female Headed']]
    else:
        marital_percent = pd.DataFrame(columns=['marital_status', 'Male Headed', 'Female Headed', 'De facto Female Headed'])
    

    

    return marital_percent.round(2)

""" =================================  Percentage of households in polygamous by urban rural and province ============================"""
# 4c. Function: Married Polygamously
def polygamously(df, survey=None):
    member_ship = ''
    absanse = ''
    abs_conf = ''
    hh = ''
    province_order = ''
    if survey == 'eicv4':
        absanse = 's1q8'
        abs_conf= 's1q7'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q15'
        province_order = [
        'Kigali City', 'Southern Province', 'Western Province',
        'Northern Province', 'Eastern Province'
         ]
        hh = 'Household head (HH)'
    elif survey == 'eicv5':
        absanse = 's1q8'
        abs_conf= 's1q7'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q16'
        province_order = [
        'Kigali City', 'Southern Province', 'Western Province',
        'Northern Province', 'Eastern Province'
        ]
        hh = 'Household head _HH_'
        print(f"============================== {survey} from indicator function ===============================")
    elif survey == 'eicv7':
        absanse = 's1q7'
        abs_conf= 's1q7a'
        # df[absanse] = df[absanse].cat.codes
        # df['s1q4'] = df['s1q4'].cat.codes
        member_ship = 's1q14'
        province_order = [
        'City of Kigali', 'Southern', 'Western',
        'Northern', 'Eastern'
        ]
        hh = 'Household head (HH)'
    df['de_facto_female_headed'] = (
            (df['s1q1'] == "Male") &
            (df['s1q2'] == hh) & # 
            ((df[member_ship] == "Yes")) &
            (df[abs_conf] == "Yes") &
            (df[absanse].isin ([4,5,6,7,8,9,10,11,12])) &
            (df['s1q4'].isin([0, 1, 2, 3]))
        )
    
    df['female_headed'] = (
            (df['s1q1'] == "Female") &
            (df['s1q2'] == hh) &
            ((df[member_ship] == "Yes")) 
        )

    df['male_headed'] = (
            (df['s1q1'] == "Male") &
            (df['s1q2'] == hh) &
            ((df[member_ship] == "Yes")) & 
            (~df['de_facto_female_headed'])
        )
  


    df['household_head_type'] = None
    df.loc[df['male_headed'], 'household_head_type'] = 'Male-headed'
    df.loc[df['female_headed'], 'household_head_type'] = 'Female-headed'
    df.loc[df['de_facto_female_headed'], 'household_head_type'] = 'De facto Female-headed'

    # Step 4: Prepare grouped dataset
    hh_df = df[df['household_head_type'].notnull()].copy()
    hh_df['ur_label'] = (df['ur'].astype(str)) if 'ur' in df.columns else (df['ur2_2012'].astype(str))
    hh_df['province_label'] = df['province'].astype(str)

    # Step 5: Define weighting and summary functions
    def weighted_percentages(group):
        total_weight = group['weight'].sum()
        shares = (
            group.groupby('household_head_type')['weight']
            .sum()
            .div(total_weight)
            .mul(100)
            .round(1)
        )
        return shares

    def get_summary_table_fixed(df, group_col, group_labels):
        result_rows = []
        for label in group_labels:
            group = df[df[group_col] == label]
            if group.empty:
                result_rows.append({
                    'EICV5': label,
                    'Male-headed': 0,
                    'Female-headed': 0,
                    'De facto Female-headed': 0,
                    'Total': 100,
                    'Total number of HHs (000s)': '0'
                })
            else:
                dist = weighted_percentages(group)
                result_rows.append({
                    'EICV5': label,
                    'Male-headed': dist.get('Male-headed', 0),
                    'Female-headed': dist.get('Female-headed', 0),
                    'De facto Female-headed': dist.get('De facto Female-headed', 0),
                    'Total': 100,
                    'Total number of HHs (000s)': f"{int(group['weight'].sum() / 1000):,}"
                })
        return pd.DataFrame(result_rows)

    # Step 6: Build each section of the table
    # National
    national = weighted_percentages(hh_df).to_frame().T
    national['Total'] = 100
    national['Total number of HHs (000s)'] = f"{int(hh_df['weight'].sum() / 1000):,}"
    national.insert(0, 'EICV5', 'Rwanda')

    # Urban/Rural
    urban_rural = get_summary_table_fixed(hh_df, 'ur_label', ['Urban', 'Rural'])

    # Provinces
    # province_order = [
    #     'Kigali City', 'Southern Province', 'Western Province',
    #     'Northern Province', 'Eastern Province'
    # ]
    province = get_summary_table_fixed(hh_df, 'province_label', province_order)

    # Total row = Rwanda row
    total_row = national.copy()
    total_row.iloc[0, 0] = 'Total'

    # Step 7: Combine all sections
    table_2_3 = pd.concat([national, urban_rural, province, total_row], ignore_index=True)

    # Final formatting
    for col in ['Male-headed', 'Female-headed', 'De facto Female-headed']:
        table_2_3[col] = table_2_3[col].astype(float).round(1)

    table_2_3 = table_2_3[[
        'EICV5',
        'Male-headed',
        'Female-headed',
        'De facto Female-headed',
        'Total',
        'Total number of HHs (000s)'
    ]]

    # tabel = tabel.
    # Table 2.6: Percentage of households in polygamous unions by urban/rural and province

    # Step 1: Filter to household heads in unions only
    poly_df = df[df['household_head_type'].notnull()].copy()

    # Keep only those in unions (codes 0, 1, 2, 3)
    poly_df = poly_df[poly_df['s1q4'].isin([0, 1, 2, 3])].copy()

    # Step 2: Identify polygamous unions (code 2)
    poly_df['polygamous_union'] = poly_df['s1q4'] == 2

    # Step 3: National total
    total_national = poly_df['weight'].sum()
    poly_national = poly_df[poly_df['polygamous_union']]['weight'].sum()
    national_pct = round((poly_national / total_national) * 100, 1)
    national_row = {
        'Area of residence': 'All Rwanda',
        'HH in polygamous union': national_pct,
        'Total Household (000s)': round(total_national / 1000, 0)
    }

    # Step 4: Urban/Rural breakdown
    urban_rural = []
    for area in ['Urban', 'Rural']:
        group =  (poly_df[poly_df['ur'] == area]) if 'ur' in df.columns else (poly_df[poly_df['ur2_2012'] == area])
        total = group['weight'].sum()
        poly = group[group['polygamous_union']]['weight'].sum()
        pct = round((poly / total) * 100, 1)
        urban_rural.append({
            'Area of residence': area,
            'HH in polygamous union': pct,
            'Total Household (000s)': round(total / 1000, 0)
        })

    # Step 5: Province-level breakdown
    province_rows = []
    # province_order = [
    #     'Kigali City', 'Southern Province', 'Western Province',
    #     'Northern Province', 'Eastern Province'
    # ]
    for province in province_order:
        group = poly_df[poly_df['province'] == province]
        total = group['weight'].sum()
        poly = group[group['polygamous_union']]['weight'].sum()
        pct = round((poly / total) * 100, 1)
        province_rows.append({
            'Area of residence': province,
            'HH in polygamous union': pct,
            'Total Household (000s)': round(total / 1000, 0)
        })

    # Step 6: Combine all sections
    table_2_6 = pd.DataFrame([national_row] + urban_rural + province_rows)

    # Final table
    # table_2_6

    return table_2_6.round(2)

"""============================================= Type of habitat by sex of the household head (EICV5, EICV4) ======================="""

#=========================================== End =====================================================================================

# EICV7 INDICATORS-------------------------------------------------------------------------------

#=========================================== Start =====================================================================================

    # 2. Sex of the household heads by province, (EICV7, EICV5)

def EICV7_indicator_2_table(df):
    # Map string categories to numeric codes
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Indicator variable
    df["ind_01_pp_05"] = np.nan

    # Male-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    df = df.dropna(subset=["ind_01_pp_05"])

    labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)

    # Weighted counts by province
    group = (
        df.groupby(["province", "ind_01_pp_05"], observed=False)
        .agg(total_weight=("weight", "sum"))
        .reset_index()
    )

    # Province totals
    totals = group.groupby("province", observed=False)["total_weight"].sum().reset_index(name="province_total_weight")
    group = group.merge(totals, on="province")

    # Percentages
    group["percent"] = 100 * group["total_weight"] / group["province_total_weight"]

    # Pivot table with province as index
    table = group.pivot(index="province", columns="ind_01_pp_05", values="percent").fillna(0)

    # Add total HHs (in thousands)
    total_weights = df.groupby("province", observed=False)["weight"].sum().div(1000).round(0)
    table["Total number of HHs (000s)"] = total_weights

    # Ensure all columns exist
    for col in ["Male-headed", "Female-headed", "De facto Female-headed"]:
        if col not in table.columns:
            table[col] = 0

    # Reorder
    table = table[["Male-headed", "Female-headed", "De facto Female-headed", "Total number of HHs (000s)"]]
    table = table.round(1)

    # ----- Weighted Total Row -----
    # Get total household weights per category
    total_category_weights = df.groupby("ind_01_pp_05")["weight"].sum()

    # Compute weighted percentages for the total row
    total_sum_weight = total_category_weights.sum()
    weighted_totals = {
        "Male-headed": 100 * total_category_weights.get("Male-headed", 0) / total_sum_weight,
        "Female-headed": 100 * total_category_weights.get("Female-headed", 0) / total_sum_weight,
        "De facto Female-headed": 100 * total_category_weights.get("De facto Female-headed", 0) / total_sum_weight,
        "Total number of HHs (000s)": round(total_sum_weight / 1000)  # in thousands
    }

    # Append to table
    total_row = pd.Series(weighted_totals, name="Total").round(1)
    table = pd.concat([table, total_row.to_frame().T])

    # Move index to a column named 'province'
    table = table.reset_index().rename(columns={"index": "province"})

    return table




    # Age profile of Household heads (%of each category), EICV7

def EICV7_indicator_3_table(df):
    df = df.copy()

    # Assign headship
    df["headship"] = np.nan
    df.loc[
        (df["s1q1"] == "Male") & (df["s1q2"] == "Household head (HH)") & (df["s1q14"] == "Yes"),
        "headship"
    ] = "Male Headed"
    df.loc[
        (df["s1q1"] == "Female") & (df["s1q2"] == "Household head (HH)") & (df["s1q14"] == "Yes"),
        "headship"
    ] = "Female Headed"
    df.loc[
        (df["s1q1"] == "Male") &
        (df["s1q2"] == "Household head (HH)") &
        (df["s1q7a"] == "Yes") &
        (df["s1q7"] >= 6) &
        (df["s1q4"].isin([
            "Married monogamously with legal certificate",
            "Married monogamously without legal certificate",
            "Married polygamously"
        ])) &
        (df["s1q14"] == "Yes"),
        "headship"
    ] = "De facto Female Headed"

    # Classify age group
    df["age_group"] = pd.cut(
        df["s1q3y"],
        bins=[14, 24, 44, 59, float("inf")],
        labels=["15-24", "25-44", "45-59", "60+"],
        right=True
    )

    df = df.dropna(subset=["headship", "age_group"])

    # Weighted percentages
    s = df.groupby(["headship", "age_group"])["weight"].sum()
    s = s.groupby(level=0).apply(lambda x: 100 * x / x.sum())
    table = s.unstack(fill_value=0)

    # Flatten any multi-level indexes/columns if exist
    if isinstance(table.index, pd.MultiIndex):
        table.index = table.index.get_level_values(0)
    if isinstance(table.columns, pd.MultiIndex):
        table.columns = table.columns.get_level_values(-1)

    # Ensure all age groups present and round
    age_order = ["15-24", "25-44", "45-59", "60+"]
    for age in age_order:
        if age not in table.columns:
            table[age] = 0
    table = table[age_order].round(1)

    # Transpose to have age groups as rows, headship as columns
    table = table.T
    table.index.name = "Age Group"
    table.columns.name = None

    return table.reset_index()


def EICV7_indicator_3_figure(df):
    df = df.copy()

    # --- Headship assignment (kept same logic, but robust) ---
    df["headship"] = np.nan
    df.loc[
        (df["s1q1"] == "Male") & (df["s1q2"] == "Household head (HH)") & (df["s1q14"] == "Yes"),
        "headship"
    ] = "Male Headed"

    df.loc[
        (df["s1q1"] == "Female") & (df["s1q2"] == "Household head (HH)") & (df["s1q14"] == "Yes"),
        "headship"
    ] = "Female Headed"

    df.loc[
        (df["s1q1"] == "Male") &
        (df["s1q2"] == "Household head (HH)") &
        (df["s1q7a"] == "Yes") &
        (df["s1q7"] >= 6) &
        (df["s1q4"].isin([
            "Married monogamously with legal certificate",
            "Married monogamously without legal certificate",
            "Married polygamously"
        ])) &
        (df["s1q14"] == "Yes"),
        "headship"
    ] = "De facto Female Headed"

    # --- Age groups ---
    df["age_group"] = pd.cut(
        df["s1q3y"],
        bins=[14, 24, 44, 59, float("inf")],
        labels=["15-24", "25-44", "45-59", "60+"],
        right=True
    )

    # Drop rows missing headship or age_group
    df = df.dropna(subset=["headship", "age_group"])

    # --- Weighted percentage by headship ---
    s = df.groupby(["headship", "age_group"])["weight"].sum()
    s = s.groupby(level=0).apply(lambda x: 100 * x / x.sum())  # percent within each headship
    table = s.unstack(fill_value=0)

    # --- Flatten index/columns if they are MultiIndex (this prevents tuple labels) ---
    if isinstance(table.index, pd.MultiIndex):
        # keep only the first level (should be 'headship')
        table.index = table.index.get_level_values(0)
    table.index = table.index.astype(str)  # ensure simple string labels
    table.index.name = None

    if isinstance(table.columns, pd.MultiIndex):
        # keep the last level (should be age_group labels)
        table.columns = table.columns.get_level_values(-1)
    table.columns = table.columns.astype(str)
    table.columns.name = None

    # --- Ensure consistent column order and presence ---
    age_order = ["15-24", "25-44", "45-59", "60+"]
    for col in age_order:
        if col not in table.columns:
            table[col] = 0.0
    table = table[age_order].round(1)

    # Plotting part (unchanged)
    colors = ["#4dc3ff", "#3399ff", "#bfbfbf", "#f4a582"]  
    age_order = ["15-24", "25-44", "45-59", "60+"]

    table = table.copy()
    table.index = table.index.map(lambda x: str(x))
    table = table.reindex(columns=age_order, fill_value=0)

    fig, ax = plt.subplots(figsize=(8, 4))
    table.plot(
        kind="bar",
        stacked=True,
        color=colors,
        ax=ax
    )

    for i, (idx, row) in enumerate(table.iterrows()):
        cumulative = 0
        for j, age_group in enumerate(age_order):
            value = row[age_group]
            if value > 0:
                ax.text(
                    i,
                    cumulative + value / 2,
                    f"{value:.1f}",
                    ha="center",
                    va="center",
                    fontsize=9
                )
                cumulative += value

    ax.set_ylabel("Percentage (%)")
    ax.set_xlabel("")
    ax.set_title("Age profile of Household heads by headship type")
    ax.legend(title="Age Group", bbox_to_anchor=(1.05, 1), loc="upper left")
    ax.set_xticklabels(list(table.index), rotation=0)

    plt.tight_layout()

    # Save figure to BytesIO buffer
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)

    # Encode to base64
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')

    # Close plot to free memory
    plt.close(fig)

    return fig, img_base64



    # 5. Percentage of household in informal unions by urban/rural and Province, (EICV7)

def EICV7_indicator_5_table(df, weight_col='weight'):
    df = df.copy()
    
    legal_union = "Married monogamously with legal certificate"
    informal_unions = [
        "Married monogamously without legal certificate",
        "Married polygamously"
    ]
    
    mask = df['s1q2'] == 'Household head (HH)'
    df['ind_01_pp_07'] = pd.NA
    df.loc[mask & (df['s1q4'] == legal_union), 'ind_01_pp_07'] = 0
    df.loc[mask & (df['s1q4'].isin(informal_unions)), 'ind_01_pp_07'] = 100
    df.loc[mask & (~df['s1q4'].isin([legal_union] + informal_unions)), 'ind_01_pp_07'] = pd.NA
    
    df_sub = df[mask & df[weight_col].notna() & (df[weight_col] > 0) & df['ind_01_pp_07'].notna()].copy()
    df_sub['informal_union_flag'] = (df_sub['ind_01_pp_07'] == 100).astype(int)
    
    def weighted_stats(x):
        total_weight = x[weight_col].sum()
        informal_weight = (x['informal_union_flag'] * x[weight_col]).sum()
        informal_percent = 100 * informal_weight / total_weight if total_weight > 0 else 0
        return pd.Series({
            'Households in informal unions': round(informal_percent, 1),
            'Households_in_informal_unions_000s': round(informal_weight / 1000, 0).astype(int),
            'Total Household in unions (000s)': round(total_weight / 1000, 0).astype(int)
        })
    
    # Compute summaries
    area_summary = df_sub.groupby('ur').apply(weighted_stats).reset_index()
    national_area = weighted_stats(df_sub)
    national_area['ur'] = 'All Rwanda'
    area_summary = pd.concat([pd.DataFrame([national_area]), area_summary], ignore_index=True)
    
    province_summary = df_sub.groupby('province').apply(weighted_stats).reset_index()
    # Remove 'All Rwanda' row from province summary
    province_summary = province_summary[province_summary['province'] != 'All Rwanda'].reset_index(drop=True)
    
    # Rename columns for clarity
    area_summary = area_summary.rename(columns={'ur': 'Area/Province'})
    province_summary = province_summary.rename(columns={'province': 'Area/Province'})
    
    # Drop the 'Households_in_informal_unions_000s' column
    area_summary = area_summary.drop(columns=['Households_in_informal_unions_000s'])
    province_summary = province_summary.drop(columns=['Households_in_informal_unions_000s'])
    
    # Create header rows with blank numeric columns to act as spanning headers
    header_area = pd.DataFrame({
        'Area/Province': ['Area of Residence'],
        'Households in informal unions': [''],
        'Total Household in unions (000s)': ['']
    })
    
    header_province = pd.DataFrame({
        'Area/Province': ['Province'],
        'Households in informal unions': [''],
        'Total Household in unions (000s)': ['']
    })
    
    # Concatenate with headers and summaries
    combined_table = pd.concat([
        header_area,
        area_summary,
        header_province,
        province_summary
    ], ignore_index=True)
    
    return combined_table


    # 6. Percentage of households in polygamous by area of residence and province, (EICV7)

def EICV7_indicator_6_table(df, weight_col='weight'):
    df = df.copy()

    # Filter household heads
    mask = df['s1q2'].str.lower() == 'household head (hh)'
    df_sub = df[mask].copy()

    # Map to polygamous indicator
    mapping = {
        'married monogamously with legal certificate': 0,
        'married monogamously without legal certificate': 0,
        'married polygamously': 100
    }
    df_sub['ind_01_pp_08'] = df_sub['s1q4'].str.lower().map(mapping)

    # Drop NaNs after mapping
    df_sub = df_sub.dropna(subset=['ind_01_pp_08'])

    # Flag polygamous households
    df_sub['polygamous_flag'] = (df_sub['ind_01_pp_08'] == 100).astype(int)

    def weighted_stats(group):
        total_weight = group[weight_col].sum()
        polygamous_weight = (group['polygamous_flag'] * group[weight_col]).sum()
        percent_polygamous = 100 * polygamous_weight / total_weight if total_weight > 0 else 0

        return pd.Series({
            'HH in polygamous union': round(percent_polygamous, 1),
            'Households_polygamous': round(polygamous_weight),
            'Total_households': round(total_weight)
        })

    # By Area of Residence
    area_summary = df_sub.groupby('ur', observed=True).apply(weighted_stats).reset_index()
    national_area = weighted_stats(df_sub)
    national_area['ur'] = 'All Rwanda'
    area_summary = pd.concat([pd.DataFrame([national_area]), area_summary], ignore_index=True)

    # By Province
    province_summary = df_sub.groupby('province', observed=True).apply(weighted_stats).reset_index()
    national_prov = weighted_stats(df_sub)
    national_prov['province'] = 'All Rwanda'
    province_summary = pd.concat([pd.DataFrame([national_prov]), province_summary], ignore_index=True)

    # Remove 'All Rwanda' row from province summary
    province_summary = province_summary[province_summary['province'] != 'All Rwanda'].reset_index(drop=True)

    # Format counts in thousands
    for df_summary in [area_summary, province_summary]:
        df_summary['Total Household in unions (000s)'] = (df_summary['Total_households'] / 1000).round(0).astype(int)

    # Rename columns for display
    area_summary = area_summary.rename(columns={'ur': 'Area/Province'})
    province_summary = province_summary.rename(columns={'province': 'Area/Province'})

    # Drop unwanted detailed columns (keep only percent and _k counts)
    area_summary = area_summary[['Area/Province', 'HH in polygamous union', 'Total Household in unions (000s)']]
    province_summary = province_summary[['Area/Province', 'HH in polygamous union', 'Total Household in unions (000s)']]

    # Create header rows with empty strings for numeric columns
    header_area = pd.DataFrame({
        'Area/Province': ['Area of Residence'],
        'HH in polygamous union': [''],
        'Total Household in unions (000s)': ['']
    })

    header_province = pd.DataFrame({
        'Area/Province': ['Province'],
        'HH in polygamous union': [''],
        'Total Household in unions (000s)': ['']
    })

    # Concatenate all parts
    combined_table = pd.concat([
        header_area,
        area_summary,
        header_province,
        province_summary
    ], ignore_index=True)


    return combined_table


    # 7. Poverty levels by sex of the household head (EICV7)

def EICV7_indicator_7_table(df):
    # Filter for household heads
    data = df[df['s1q2'] == 'Household head (HH)'].copy()

    # Group by sex and poverty category, sum weights
    grouped = (
        data.groupby(['s1q1', 'poverty'], observed=True)['pop_wt']
        .sum()
        .reset_index()
    )

    # Pivot so poverty categories become columns
    table = grouped.pivot(index='s1q1', columns='poverty', values='pop_wt').fillna(0)

    # Calculate percentages per sex (row-based)
    table_perc = table.div(table.sum(axis=1), axis=0) * 100

    # Create "All Households" row (sum across all sexes, then %)
    all_households_counts = table.sum(axis=0)
    all_households_perc = (all_households_counts / all_households_counts.sum()) * 100

    # Append to table
    table_perc.loc['All Households'] = all_households_perc

    # Add Total column (each row sums to 100)
    table_perc['Total'] = 100.0

    # Fix floating point precision issues right before rounding
    poverty_cols = [col for col in table_perc.columns if col != 'Total']
    for idx in table_perc.index:
        # Recalculate the sum of poverty columns only
        poverty_sum = table_perc.loc[idx, poverty_cols].sum()
        if abs(poverty_sum - 100.0) > 0.001:
            # Adjust the largest poverty column to make the sum exactly 100
            largest_poverty_col = table_perc.loc[idx, poverty_cols].idxmax()
            adjustment = 100.0 - poverty_sum
            table_perc.loc[idx, largest_poverty_col] += adjustment

    # Round to 1 decimal place (like your working example)
    table_perc = table_perc.round(1)

    # Clean up index and columns names
    table_perc.index.name = 'Sex'
    table_perc.columns.name = None

    # Reset index to show Sex as a column
    table_perc = table_perc.reset_index()

    return table_perc

def EICV7_indicator_7_figure(df):
    """
    Generates a static stacked bar chart showing distribution of household heads
    by poverty level and sex.

    Accepts the DataFrame and handles preprocessing internally.

    Returns:
        fig: matplotlib Figure
        img_base64: base64-encoded PNG image
    """
    import pandas as pd
    import matplotlib.pyplot as plt
    import io
    import base64
    
    # === STEP 1: Generate table (same logic from your table function) ===
    # Filter for household heads
    data = df[df['s1q2'] == 'Household head (HH)'].copy()

    # Group by sex and poverty category, sum weights
    grouped = (
        data.groupby(['s1q1', 'poverty'], observed=True)['pop_wt']
        .sum()
        .reset_index()
    )

    # Pivot so poverty categories become columns
    table = grouped.pivot(index='s1q1', columns='poverty', values='pop_wt').fillna(0)

    # Calculate percentages per sex (row-based)
    table_perc = table.div(table.sum(axis=1), axis=0) * 100

    # Round to 1 decimal
    table_perc = table_perc.round(1)

    # Rename index values
    table_perc = table_perc.rename(index={
        'Male': 'Male Headed',
        'Female': 'Female Headed'
    })

    # Clean up index and columns (following your example pattern)
    table_perc.index = table_perc.index.astype(str)
    table_perc.index.name = None
    table_perc.columns = table_perc.columns.astype(str) 
    table_perc.columns.name = None

    # === STEP 2: Plotting ===
    # Define colors for poverty levels (customize as needed)
    poverty_columns = list(table_perc.columns)
    colors = ["#d73027", "#fc8d59", "#91bfdb"]  # Red, Orange, Blue - adjust based on your poverty levels
    
    # Ensure we have enough colors
    if len(poverty_columns) > len(colors):
        colors = colors * ((len(poverty_columns) // len(colors)) + 1)
    colors = colors[:len(poverty_columns)]

    fig, ax = plt.subplots(figsize=(8, 4))
    table_perc.plot(
        kind="bar",
        stacked=True,
        color=colors,
        ax=ax
    )

    # Add percentage labels on bars (following your example)
    for i, (idx, row) in enumerate(table_perc.iterrows()):
        cumulative = 0
        for j, poverty_level in enumerate(poverty_columns):
            value = row[poverty_level]
            if value > 0:
                ax.text(
                    i,
                    cumulative + value / 2,
                    f"{value:.1f}",
                    ha="center",
                    va="center",
                    fontsize=9,
                    color='white',
                    fontweight='bold'
                )
                cumulative += value

    ax.set_ylabel("Percentage (%)")
    ax.set_xlabel("")
    ax.set_title("Distribution of Household Heads by Poverty Level and Sex")
    ax.legend(title="Poverty Level", bbox_to_anchor=(1.05, 1), loc="upper left")
    ax.set_xticklabels(list(table_perc.index), rotation=0)
    ax.set_ylim(0, 100)

    plt.tight_layout()

    # Save figure to BytesIO buffer (following your example exactly)
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)

    # Encode to base64
    img_base64 = base64.b64encode(img.getvalue()).decode('utf-8')

    # Close plot to free memory
    plt.close(fig)

    return fig, img_base64    

    # 8. Type of habitat by sex of the household head (EICV7)

def EICV7_indicator_8_table(df):
    # Work only on EICV7
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map s1q4 (marital status) to numeric like Stata's inrange(1,3)
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Create indicator
    df["ind_01_pp_05"] = np.nan

    # Male-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed (overwrite)
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop missing
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map to labels
    labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)
    
    # Variables
    hh_var = 's5aq1'  # Type of habitat
    weight_var = 'weight'

    # Group by habitat and sex, sum weight
    grouped = df.groupby([hh_var, "ind_01_pp_05"], observed=True)[weight_var].sum().reset_index()
    table_sumw = grouped.pivot(index=hh_var, columns="ind_01_pp_05", values=weight_var).fillna(0)     
    
    # Calculate percentages based on total number of each sex (column sums)
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(1)

    # Add Rwanda column = total households per habitat (sum across sexes)
    table_sumw['Rwanda'] = table_sumw.sum(axis=1)

    # For Rwanda column percentage, calculate based on total of all households
    total_all = table_sumw['Rwanda'].sum()
    table_percent['Rwanda'] = (table_sumw['Rwanda'] / total_all) * 100

    # Round Rwanda percentage as well
    table_percent['Rwanda'] = table_percent['Rwanda'].round(1)

    # Add total row
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)
    
    # Create total row dataframes
    total_sumw_df = pd.DataFrame([total_row_sumw], index=['Total'])
    total_percent_df = pd.DataFrame([total_row_percent], index=['Total'])
    
    # Append total rows
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # Create multi-level columns for Percent and Total HHs
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    # Rename index and columns axis names
    combined.index.name = 'Type of habitat'
    combined.columns = combined.columns.set_names(['Measure', 'Sex of HHs Head'])

    # Sort columns to put 'Rwanda' last within each Measure
    def sort_columns(cols):
        new_order = [col for col in cols if col != 'Rwanda'] + ['Rwanda']
        return new_order
    
    # Reindex columns accordingly
    percent_sorted = sort_columns(combined.columns.get_level_values(1).unique())
    total_sorted = sort_columns(combined.columns.get_level_values(1).unique())

    combined = combined.reindex(columns=pd.MultiIndex.from_product(
        [['Percent'], percent_sorted]
    ).append(pd.MultiIndex.from_product(
        [['Total HHs'], total_sorted]
    )))

    return combined.reset_index()


    # 9. Current occupancy status, by sex of the household head, (EICV7)

def EICV7_indicator_9_table(df):
    # Work only on EICV7
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map s1q4 (marital status) to numeric like Stata's inrange(1,3)
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Create indicator
    df["ind_01_pp_05"] = np.nan

    # Male-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed (overwrite)
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop missing
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map to labels
    labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)
    
    # Variables
    occupancy_var = 's5aq8'  # Current occupancy status
    weight_var = 'weight'

    # Group by sex, sum weight, Current Occupancy status
    grouped = df.groupby([occupancy_var, "ind_01_pp_05"], observed=True)[weight_var].sum().reset_index()
    table_sumw = grouped.pivot(index=occupancy_var, columns="ind_01_pp_05", values=weight_var).fillna(0)

    # Add Rwanda column (sum of all sexes)
    table_sumw["Rwanda"] = table_sumw.sum(axis=1)

    # Calculate percentages by column totals (sex totals, including Rwanda)
    table_percent = table_sumw.div(table_sumw.sum(axis=0), axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(1)

    # Add total row
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)
    
    # Create total row dataframes
    total_sumw_df = pd.DataFrame([total_row_sumw], index=['Total'])
    total_percent_df = pd.DataFrame([total_row_percent], index=['Total'])
    
    # Append total rows
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # Multi-level columns for Percent and Total HHs
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    # Combine percentage and totals side by side
    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index.name = 'Current occupancy status'
    combined.columns.names = [None, None]

    return combined.reset_index()


    # 10. Main roofing material, by sex of the household head, (EICV7)
def EICV7_indicator_10_table(df):

    # Work only on EICV7
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map s1q4 (marital status) to numeric like Stata's inrange(1,3)
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Create indicator
    df["ind_01_pp_05"] = np.nan

    # Male-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed (overwrite)
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop missing
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map to labels
    labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)
    
    # Variables
    roofing_var = 's5dq2'   # Main roofing material
    weight_var = 'weight'

    # Group by sex, sum weight, Current Occupancy status
    grouped = df.groupby([roofing_var, "ind_01_pp_05"], observed=True)[weight_var].sum().reset_index()
    table_sumw = grouped.pivot(index=roofing_var, columns="ind_01_pp_05", values=weight_var).fillna(0)
    
    # Add Rwanda column as last column
    table_sumw["Rwanda"] = table_sumw.sum(axis=1)
    table_sumw = table_sumw[[col for col in table_sumw.columns if col != "Rwanda"] + ["Rwanda"]]
    
    # Calculate percentages: each cell / total column (sex)
    table_percent = table_sumw.div(table_sumw.sum(axis=0), axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(1)

    # Add total row
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)
    
    # Create total row dataframes
    total_sumw_df = pd.DataFrame([total_row_sumw], index=['Total'])
    total_percent_df = pd.DataFrame([total_row_percent], index=['Total'])
    
    # Append total rows
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # Create multi-level columns
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index.name = 'Main roofing material'
    combined.columns.names = [None, None]

    return combined.reset_index()
  

    # 11. Main construction material of exterior wall by sex of the household head, (EICV7)
def EICV7_indicator_11_table(df):
    # Work only on EICV7
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map s1q4 (marital status) to numeric like Stata's inrange(1,3)
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Create indicator
    df["ind_01_pp_05"] = np.nan

    # Male-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed (overwrite)
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop missing
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map to labels
    labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)
    
    # Variables
    wall_var = 's5dq1'   # Main construction material of exterior wall
    weight_var = 'weight'

    # Group by sex, sum weight, Current Occupancy status
    grouped = df.groupby([wall_var, "ind_01_pp_05"], observed=True)[weight_var].sum().reset_index()
    table_sumw = grouped.pivot(index=wall_var, columns="ind_01_pp_05", values=weight_var).fillna(0)
    
    # Add Rwanda column as last column
    table_sumw["Rwanda"] = table_sumw.sum(axis=1)
    table_sumw = table_sumw[[col for col in table_sumw.columns if col != "Rwanda"] + ["Rwanda"]]
    
    # Calculate percentage per sex (column-wise percentage)
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(1)

    # Add total row
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)
    
    # Create total row dataframes
    total_sumw_df = pd.DataFrame([total_row_sumw], index=['Total'])
    total_percent_df = pd.DataFrame([total_row_percent], index=['Total'])
    
    # Append total rows
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # Prepare multi-level columns
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index.name = 'Main construction material of exterior wall'
    combined.columns.names = [None, None]

    # Sort columns (Percent first, then Total HHs)
    combined = combined.sort_index(axis=1, level=0)

    return combined.reset_index()


    # 12. Main floor material, by sex of household head, (EICV7)
def EICV7_indicator_12_table(df):
    # Work only on EICV7
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map s1q4 (marital status) to numeric like Stata's inrange(1,3)
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Create indicator
    df["ind_01_pp_05"] = np.nan

    # Male-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed (overwrite)
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop missing
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map to labels
    labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)
    
    # Variables
    floor_var = 's5dq3'   # Main floor material
    weight_var = 'weight'

    # Group by sex, sum weight, Current Occupancy status
    grouped = df.groupby([floor_var, "ind_01_pp_05"], observed=True)[weight_var].sum().reset_index()
    table_sumw = grouped.pivot(index=floor_var, columns="ind_01_pp_05", values=weight_var).fillna(0)
    
    # Add Rwanda column as last column
    table_sumw["Rwanda"] = table_sumw.sum(axis=1)
    table_sumw = table_sumw[[col for col in table_sumw.columns if col != "Rwanda"] + ["Rwanda"]]

    # Calculate percentages per sex (column-wise)
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(1)

    # Add total row
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)
    
    # Create total row dataframes
    total_sumw_df = pd.DataFrame([total_row_sumw], index=['Total'])
    total_percent_df = pd.DataFrame([total_row_percent], index=['Total'])
    
    # Append total rows
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # Create multi-level columns for Percent and Total HHs
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index.name = 'Main floor material'
    combined.columns.names = [None, None]

    # Sort columns: Percent first, then Total HHs
    combined = combined.sort_index(axis=1, level=0)

    return combined.reset_index()



    # 13. Main type of cooking fuel by sex of household head, (EICV7)
def EICV7_indicator_13_table(df):
    # Work only on EICV7 survey data if available
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes for sex and other variables
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map marital status similarly
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Initialize indicator column
    df["ind_01_pp_05"] = np.nan

    # Male-headed household indicator
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed household indicator
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed households overwrite
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop rows missing indicator
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map numeric indicator to descriptive labels
    labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)

    # Cooking fuel grouping mapping
    cooking_fuel_map = {
        'Biogas': 'Gas or biogas',
        'Gas': 'Gas or biogas',
        'Briquette': 'Gas or biogas',
        'Firewood': 'Firewood',
        'Straw/shrub/grass (udushari).':'Firewood',
        'Charcoal': 'Charcoal',
        'Crop waste': 'Crop waste',
        'Other (specify)': 'Other type of cooking fuel',
        'Oil/kerosene': 'Other type of cooking fuel',
        'Electricity': 'Other type of cooking fuel',
        'Saw Dust': 'Other type of cooking fuel',
        'Peat': 'Other type of cooking fuel',
        'nan': 'Other type of cooking fuel',
    }

    # Convert cooking fuel column to string
    df['s5cq22a'] = df['s5cq22a'].astype(str)

    # Map to grouped cooking fuel categories
    df['s5cq22a'] = df['s5cq22a'].map(cooking_fuel_map).fillna(df['s5cq22a'])

    # Define variables for grouping and weights
    fuel_var = 's5cq22a'
    weight_var = 'weight'

    # Group by cooking fuel and household head sex indicator, sum weights
    grouped = df.groupby([fuel_var, "ind_01_pp_05"], observed=True)[weight_var].sum().reset_index()

    # Pivot to wide format: cooking fuel rows, sex columns
    table_sumw = grouped.pivot(index=fuel_var, columns="ind_01_pp_05", values=weight_var).fillna(0)

    # Add Rwanda total column (sum across sex categories)
    table_sumw["Rwanda"] = table_sumw.sum(axis=1)

    # Reorder columns to have Rwanda last
    cols = [col for col in table_sumw.columns if col != "Rwanda"] + ["Rwanda"]
    table_sumw = table_sumw[cols]

    # Calculate percentage by sex (divide each cell by total of that sex column)
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(1)

    # Add total row
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)
    
    # Create total row dataframes
    total_sumw_df = pd.DataFrame([total_row_sumw], index=['Total'])
    total_percent_df = pd.DataFrame([total_row_percent], index=['Total'])
    
    # Append total rows
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # Create multi-index columns for Percent and Total HHs
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    # Combine percentages and counts side by side
    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index.name = 'Main type of cooking fuel'
    combined.columns.names = [None, None]

    # Sort rows by 'Percent' for 'Male-headed' descending (excluding total row)
    main_data = combined.loc[combined.index != 'Total']
    total_row = combined.loc[combined.index == 'Total']
    
    main_data_sorted = main_data.sort_values(by=('Percent', 'Male-headed'), ascending=False)
    combined = pd.concat([main_data_sorted, total_row])

    return combined.reset_index()


    # 14. Main source of lighting by sex of household head, (EICV7)
def EICV7_indicator_14_table(df):
    # Work only on EICV7 survey data if available
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes for sex and other variables
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map marital status similarly
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Initialize indicator column
    df["ind_01_pp_05"] = np.nan

    # Male-headed household indicator
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed household indicator
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed households overwrite
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop rows missing indicator
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map numeric indicator to descriptive labels
    labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)

    # Define the mapping dictionary for lighting source
    mapping = {
        "Electricity from National Grid (EUCL)": "Electricity from REG or other private distributor",
        "Electricity from Mini Grid (Other distributors) ":"Electricity from REG or other private distributor",
        "Electricity from REG or other private distributor": "Electricity from REG or other private distributor",
        "Private Solar Mini Grid": "Solar power",
        "Standalone solar system": "Solar power",
        "Solar lantern": "Solar power",
        "Solar lantern ":"Solar power",
        "Rechargeable lantern": "Rechargeable Lantern/Rechargeable Batteries",
        "Rechargeable Lantern/Rechargeable Batteries":"Rechargeable Lantern/Rechargeable Batteries",
        "Torch (rechargeable or not)/Phone flashligh": "Torch (rechargeable or not)/Phone",
        "Other (specify)": "Other sources of home lighting",
        "Generator (Own, Neighbor, Community)": "Other sources of home lighting",
        "Firewood": "Firewood",
        "Traditional Lantern": "Traditional Lantern",
        "Batteries+ bulb": "Batteries and Bulb",
        "Candle": "Candle",
        "Kerosene/paraffin Lamp": "Oil lamp",
        "Rechargeable battery":"Rechargeable Lantern/Rechargeable Batteries",
    }

    # Convert s5cq16 to string if not already
    df['s5cq16_str'] = df['s5cq16'].astype(str)

    # Map using dictionary; unmapped values remain as is
    df['ind_01_hh_07'] = df['s5cq16_str'].map(mapping).fillna(df['s5cq16_str'])

    lighting_var = 'ind_01_hh_07'  # Main source of lighting variable
    weight_var = 'weight'

    # Group by lighting source and sex of HH, sum weights
    grouped = df.groupby([lighting_var, "ind_01_pp_05"], observed=True)[weight_var].sum().reset_index()

    # Pivot to get lighting source rows and sex columns
    table_sumw = grouped.pivot(index=lighting_var, columns="ind_01_pp_05", values=weight_var).fillna(0)

    # Add 'Rwanda' column as sum of rows
    table_sumw['Rwanda'] = table_sumw.sum(axis=1)

    # Ensure Rwanda is last column
    cols = [col for col in table_sumw.columns if col != 'Rwanda'] + ['Rwanda']
    table_sumw = table_sumw[cols]

    # Calculate percentages based on column totals (sex totals)
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(1)

    # Add total row
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)
    
    # Create total row dataframes
    total_sumw_df = pd.DataFrame([total_row_sumw], index=['Total'])
    total_percent_df = pd.DataFrame([total_row_percent], index=['Total'])
    
    # Append total rows
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # Create MultiIndex for columns
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index.name = 'Main source of lighting'
    combined.columns.names = [None, None]

    # Sort columns so Percent columns come first
    combined = combined.sort_index(axis=1, level=0)

    # Sort rows by highest Percent in Male-headed column descending (excluding total row)
    main_data = combined.loc[combined.index != 'Total']
    total_row = combined.loc[combined.index == 'Total']
    
    main_data_sorted = main_data.sort_values(by=('Percent', 'Male-headed'), ascending=False)
    combined = pd.concat([main_data_sorted, total_row])

    return combined.reset_index()

    # 15. Households with internet access at home, (EICV7)
def EICV7_indicator_15_table(df):
    # Work only on EICV7 survey data if available
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes for sex and other variables
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map marital status similarly
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Initialize indicator column for sex of household head
    df["ind_01_pp_05"] = np.nan

    # Male-headed household indicator
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed household indicator
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed households overwrite
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop rows missing indicator
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map indicator to labels
    sex_labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(sex_labels)

    # Recode internet access variable
    df['ind_01_hh_08'] = np.nan
    df.loc[df['s5cq20a'] == "No", 'ind_01_hh_08'] = 0    # Without internet access
    df.loc[df['s5cq20a'] == "Yes", 'ind_01_hh_08'] = 100  # With internet access

    # Group by internet access and sex of household head, sum weights
    grouped = df.groupby(['ind_01_hh_08', 'ind_01_pp_05'], observed=True)['weight'].sum().reset_index()

    # Pivot table: rows=internet access status, columns=sex of household head
    table_sumw = grouped.pivot(index='ind_01_hh_08', columns='ind_01_pp_05', values='weight').fillna(0)

    # Add Rwanda column (sum across sexes)
    table_sumw['All HHs']= table_sumw.sum(axis=1)

    # Reorder columns to put All HHs last
    cols = [col for col in table_sumw.columns if col !='All HHs'] + ['All HHs']
    table_sumw = table_sumw[cols]

    # Calculate percent within each sex
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(1)

    # Add total row
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)
    
    # Create total row dataframes
    total_sumw_df = pd.DataFrame([total_row_sumw], index=['Total'])
    total_percent_df = pd.DataFrame([total_row_percent], index=['Total'])
    
    # Append total rows
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # Create MultiIndex for pretty output
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    # Map index values (excluding Total row)
    main_data = combined.loc[combined.index != 'Total']
    total_row = combined.loc[combined.index == 'Total']
    
    main_data.index = main_data.index.map({0: "Without Internet Access", 100: "With Internet Access"})
    combined = pd.concat([main_data, total_row])
    
    combined.index.name = 'Households Internet Access'
    combined.columns.names = [None, None]

    # Sort columns so Percent columns come first
    combined = combined.sort_index(axis=1, level=0)

    return combined.reset_index()
 
def EICV7_indicator_15_figure(df):
    """
    Generates a static grouped bar chart showing internet access 
    by sex of household head.

    Args:
        combined: DataFrame with MultiIndex columns from EICV7_indicator_15_table()

    Returns:
        fig: matplotlib Figure
        img_base64: base64-encoded PNG image
    """
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to numeric codes for sex and other variables
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    # Map marital status similarly
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    # Initialize indicator column for sex of household head
    df["ind_01_pp_05"] = np.nan

    # Male-headed household indicator
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed household indicator
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed households overwrite
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    # Drop rows missing indicator
    df = df.dropna(subset=["ind_01_pp_05"])

    # Map indicator to labels
    sex_labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(sex_labels)

    # Recode internet access variable
    df['ind_01_hh_08'] = np.nan
    df.loc[df['s5cq20a'] == "No", 'ind_01_hh_08'] = 0    # Without internet access
    df.loc[df['s5cq20a'] == "Yes", 'ind_01_hh_08'] = 100  # With internet access

    # Group by internet access and sex of household head, sum weights
    grouped = df.groupby(['ind_01_hh_08', 'ind_01_pp_05'], observed=True)['weight'].sum().reset_index()

    # Pivot table: rows=internet access status, columns=sex of household head
    table_sumw = grouped.pivot(index='ind_01_hh_08', columns='ind_01_pp_05', values='weight').fillna(0)

    # Add Rwanda column (sum across sexes)
    table_sumw['All HHs']= table_sumw.sum(axis=1)

    # Reorder columns to put Rwanda last
    cols = [col for col in table_sumw.columns if col !='All HHs'] + ['All HHs']
    table_sumw = table_sumw[cols]

    # Calculate percent within each sex
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round results
    table_percent = table_percent.round(1)
    table_sumw = table_sumw.round(0).astype(int)

    # Create MultiIndex for pretty output
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index = combined.index.map({0: "Without Internet Access", 100: "With Internet Access"})
    combined.index.name = 'Households Internet Access'

    # Sort columns so Percent columns come first
    combined = combined.sort_index(axis=1, level=0)
    
    # === STEP 1: Prepare data for plotting ===
    # Flatten MultiIndex columns to single strings for easy handling
    combined_flat = combined.copy()
    combined_flat.columns = ['_'.join(col) for col in combined.columns.to_flat_index()]

    # Select percent columns by flattened names (excluding Total row and All HHs column)
    percent_cols_flat = ['Percent_Female-headed', 'Percent_Male-headed']
    df_selected = combined_flat.loc[combined_flat.index != 'Total', percent_cols_flat].copy()

    # Reset index to have 'Households Internet Access' as a column
    df_selected = df_selected.reset_index()

    # Melt the dataframe from wide to long format
    df_plot = df_selected.melt(
        id_vars='Households Internet Access',
        value_vars=percent_cols_flat,
        var_name='Metric_Sex',
        value_name='Percent'
    )

    # Split 'Metric_Sex' back into 'Metric' and 'Sex'
    df_plot[['Metric', 'Sex']] = df_plot['Metric_Sex'].str.split('_', expand=True)

    # Clean up sex labels
    df_plot['Sex'] = df_plot['Sex'].replace({
        'Female-headed': 'Female-headed',
        'Male-headed': 'Male-headed'
    })

    # === STEP 2: Plotting ===
    sns.set_theme(style="whitegrid")
    palette = {'Male-headed': '#2D51A1', 'Female-headed': '#33A7DF'}

    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Create grouped bar chart
    sns.barplot(
        x='Households Internet Access', 
        y='Percent', 
        hue='Sex',
        data=df_plot, 
        palette=palette, 
        edgecolor="black", 
        ax=ax
    )

    # Add percentage labels on bars
    for p in ax.patches:
        if p.get_height() > 0:
            ax.annotate(f"{p.get_height():.1f}%", 
                        (p.get_x() + p.get_width() / 2., p.get_height()), 
                        ha='center', va='bottom',
                        fontsize=11, fontweight='bold', color='black')

    # Customize plot
    plt.title("Internet Access by Sex of Household Head", fontsize=14, fontweight='bold')
    plt.xlabel("Household Internet Access", fontsize=12)
    plt.ylabel("Percentage (%)", fontsize=12)
    plt.xticks(rotation=0)  # Keep horizontal since labels are short
    plt.tight_layout()
    plt.legend(title="Sex of Household Head")

    # Set y-axis to start from 0 and add some padding at top
    ax.set_ylim(0, max(df_plot['Percent']) * 1.1)

    # Encode to base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=300)
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close(fig)

    return fig, img_base64


    # 16. Improved drinking water source, Unimproved & other drinking water sources by sex of household head (EICV7)
def EICV7_indicator_16_table(df):
    # Work only on EICV7 if present
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # --- Household head classification ---
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    df["ind_01_pp_05"] = np.nan
    # Male-headed
    df.loc[(df["s1q1_code"] == 1) & (df["s1q2_code"] == 1) & (df["s1q14_code"] == 1), "ind_01_pp_05"] = 1
    # Female-headed
    df.loc[(df["s1q1_code"] == 2) & (df["s1q2_code"] == 1) & (df["s1q14_code"] == 1), "ind_01_pp_05"] = 2
    # De facto Female-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    sex_labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(sex_labels)

    # --- Water source mapping ---
    water_map = {
        "Piped into Dwelling": "Piped into dwelling/yard/compound",
        "Piped into compound, yard/pot": "Piped into dwelling/yard/compound",
        "Piped to neighbor HH": "Piped to neighbor HH",
        "Public tap/standpipe": "Public Standpipe",
        "Tube Well/Borehole": "Borehole",
        "Protected spring": "Protected Spring",
        "Unprotected spring": "Unprotected Spring",
        "Protected well": "Protected Well",
        "Unprotected well": "Unprotected Well",
        "Rain water": "Rain Water",
        "Tanker Truck": "Tanker Truck",
        "River/Stream/Irrigation Channel": "River/Stream/Lake/Pond/Surface water",
        "Lake/Pond/Surface water": "River/Stream/Lake/Pond/Surface water",
        "Bottled water": "Bottled water",
        "Other specify": "Other source of drinking water"
    }
    df["ind_01_hh_09a"] = df["s5cq3"].map(water_map)

    # Improved/unimproved classification
    improved_list = {
        "Piped into dwelling/yard/compound", "Piped to neighbor HH",
        "Public Standpipe", "Borehole", "Protected Spring",
        "Protected Well", "Rain Water", "Tanker Truck", "Bottled water"
    }
    df["Improved status"] = np.where(df["ind_01_hh_09a"].isin(improved_list),
                                     "Improved source", "Unimproved source")

    # --- Grouping ---
    grouped = df.groupby(['Improved status', 'ind_01_hh_09a', 'ind_01_pp_05'], observed=True)['weight'].sum().reset_index()

    # Pivot table
    table_sumw = grouped.pivot(index=['Improved status', 'ind_01_hh_09a'],
                               columns='ind_01_pp_05',
                               values='weight').fillna(0)

    # Add All HHs column
    table_sumw['All HHs'] = table_sumw.sum(axis=1)

    # Percentages (within each column)
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round values
    table_sumw = table_sumw.round(1)
    table_percent = table_percent.round(1)

    # --- Add Total row ---
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)

    total_sumw_df = pd.DataFrame([total_row_sumw], index=[('Total', '')])
    total_percent_df = pd.DataFrame([total_row_percent], index=[('Total', '')])

    # Append totals
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # --- Combine ---
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index.names = ['Improved status', 'Water source']
    combined.columns.names = [None, None]

    # Sort so Percent comes first
    combined = combined.sort_index(axis=1, level=0)

    return combined.reset_index()



    # 17. Households using improved sanitation, by type of sanitation used, by sex of household head, (EICV7)
def EICV7_indicator_17_table(df):
    # --- 1. Filter EICV7 ---
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # --- 2. Household head classification ---
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})
    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    df["ind_01_pp_05"] = np.nan
    # Male-headed
    df.loc[(df["s1q1_code"] == 1) & (df["s1q2_code"] == 1) & (df["s1q14_code"] == 1), "ind_01_pp_05"] = 1
    # Female-headed
    df.loc[(df["s1q1_code"] == 2) & (df["s1q2_code"] == 1) & (df["s1q14_code"] == 1), "ind_01_pp_05"] = 2
    # De facto Female-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    sex_labels = {1: "Male-headed", 2: "Female-headed", 3: "De facto Female-headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(sex_labels)
    df = df.dropna(subset=["ind_01_pp_05"])

    # --- 3. Map sanitation types ---
    sanitation_map = {
        "Flush to piped sewer system": "Flush toilet",
        "Flush to septic tank": "Flush toilet",
        "Flush to pit latrine": "Flush toilet",
        "Ventilated improved pit (VIP) latrine": "Ventilated improved pit latrine",
        "Pit Latrine with constructed floor slab": "Pit latrine with solid slab",
        "Composting toilet": "Composting toilet",
        "Pit latrine without constructed floor slab": "Pit latrine without slab",
        "Other (specify)": "Other type of toilet",
        "No toilet /Bush/Field": "No toilet facility"
    }
    df["ind_01_hh_10a"] = df["s5cq25"].map(sanitation_map)

    # Improved/unimproved classification
    improved_types = {
        "Flush toilet",
        "Ventilated improved pit latrine",
        "Pit latrine with solid slab",
        "Composting toilet"
    }
    df["Improved status"] = np.where(df["ind_01_hh_10a"].isin(improved_types),
                                     "Improved sanitation", "Unimproved sanitation")

    # --- 4. Grouping ---
    grouped = df.groupby(['Improved status', 'ind_01_hh_10a', 'ind_01_pp_05'],
                         observed=True)['weight'].sum().reset_index()

    # Pivot table
    table_sumw = grouped.pivot(index=['Improved status', 'ind_01_hh_10a'],
                               columns='ind_01_pp_05',
                               values='weight').fillna(0)

    # Add All HHs column
    table_sumw['All HHs'] = table_sumw.sum(axis=1)

    # Percentages (within each column)
    col_totals = table_sumw.sum(axis=0)
    table_percent = table_sumw.div(col_totals, axis=1) * 100

    # Round values
    table_sumw = table_sumw.round(1)
    table_percent = table_percent.round(1)

    # --- 5. Add Total row ---
    total_row_sumw = table_sumw.sum(axis=0)
    total_row_percent = pd.Series([100.0] * len(table_percent.columns), index=table_percent.columns)

    total_sumw_df = pd.DataFrame([total_row_sumw], index=[('Total', '')])
    total_percent_df = pd.DataFrame([total_row_percent], index=[('Total', '')])

    # Append totals
    table_sumw = pd.concat([table_sumw, total_sumw_df])
    table_percent = pd.concat([table_percent, total_percent_df])

    # --- 6. Combine ---
    percent_cols = pd.MultiIndex.from_product([['Percent'], table_percent.columns])
    sumw_cols = pd.MultiIndex.from_product([['Total HHs'], table_sumw.columns])

    combined = pd.concat([
        table_percent.set_axis(percent_cols, axis=1),
        table_sumw.set_axis(sumw_cols, axis=1)
    ], axis=1)

    combined.index.names = ['Improved status', 'Sanitation type']
    combined.columns.names = [None, None]

    # Sort so Percent comes first
    combined = combined.sort_index(axis=1, level=0)

    return combined.reset_index()


    # 18. Percentage distribution of household heads by employment status according to sex of household head (EICV7)
def EICV7_indicator_18_table(df):
    """
    Creates employment distribution table by household head sex for working-age population (16+).
    Returns percentages with totals row and household counts.
    """
    df = df.copy()

    # 1. Filter working-age population (16+)
    df = df[df['s1q3y'] >= 16]

    # 2. Restrict to EICV7 if survey column exists
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()

    # 3. Household head classification
    df["s1q1_code"] = df['s1q1'].map({"Male":1, "Female":2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)":1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes":1, "No":0})
    df["s1q14_code"] = df["s1q14"].map({"Yes":1})

    marital_map = {
        "Married monogamously with legal certificate":1,
        "Married monogamously without legal certificate":2,
        "Married polygamously":3,
        "Divorced":4, "Separated":5, "Single":6, "Widowed":7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    df["ind_01_pp_05"] = np.nan
    df.loc[(df["s1q1_code"]==1)&(df["s1q2_code"]==1)&(df["s1q14_code"]==1), "ind_01_pp_05"]="Male-headed"
    df.loc[(df["s1q1_code"]==2)&(df["s1q2_code"]==1)&(df["s1q14_code"]==1), "ind_01_pp_05"]="Female-headed"
    df.loc[(df["s1q1_code"]==1)&(df["s1q2_code"]==1)&(df["s1q7a_code"]==1)&(df["s1q7"]>=6)&(df["s1q4_code"].between(1,3))&(df["s1q14_code"]==1), "ind_01_pp_05"]="De facto Female-headed"

    # Keep only Male-headed and Female-headed
    df = df[df["ind_01_pp_05"].isin(["Male-headed","Female-headed"])]
    df["ind_01_pp_05"] = df["ind_01_pp_05"].astype(object)

    # 4. Employment categories mapping
    mapping = {
        'Employee':'Employee',
        'Paid apprentice/Internee':'Employee',
        'Employer (with regular employees)':'Employer (with regular employees)',
        'Own account worker (without regular employees)':'Own account worker (without regular employees)',
        'Member of cooperative':'Member of cooperative',
        'Contributing family worker':'Contributing family worker',
        'Non Paid Apprentice/Interne and volonteer':'Non Paid Apprentice/Interne and volonteer'
    }
    df['emp_mapped'] = df['s6bq7'].map(mapping)

    # 5. Weighted counts pivot table
    tab = df.pivot_table(
        index='emp_mapped',
        columns="ind_01_pp_05",
        values='weight',
        aggfunc='sum',
        fill_value=0
    )

    # 6. Convert to percentages
    tab_percent = (tab.div(tab.sum(axis=0), axis=1)*100).round(1)

    # 7. Total column (combined Male + Female)
    tab_percent["Total"] = ((tab["Male-headed"]+tab["Female-headed"]) /
                            (tab["Male-headed"].sum()+tab["Female-headed"].sum())*100).round(1)

    # 8. Totals row (percentages sum to 100)
    totals_row = pd.Series({
        "Male-headed":100.0,
        "Female-headed":100.0,
        "Total":100.0
    }, name="Total")
    tab_percent = pd.concat([tab_percent, totals_row.to_frame().T])

    # 9. Bottom row: Total number of Households (000s)
    total_male_hh = int(df[df["ind_01_pp_05"]=="Male-headed"]['weight'].sum()/1000)
    total_female_hh = int(df[df["ind_01_pp_05"]=="Female-headed"]['weight'].sum()/1000)
    total_hh = int(df['weight'].sum()/1000)

    hh_totals_row = pd.Series({
        "Male-headed": total_male_hh,
        "Female-headed": total_female_hh,
        "Total": total_hh
    }, name="Total number of Households (000s)")
    tab_percent = pd.concat([tab_percent, hh_totals_row.to_frame().T])

    # Reorder rows to match EICV7 style
    order = [
        'Employee',
        'Employer (with regular employees)',
        'Own account worker (without regular employees)',
        'Member of cooperative',
        'Contributing family worker',
        'Non Paid Apprentice/Interne and volonteer',
        'Total',
        'Total number of Households (000s)'
    ]
    tab_percent = tab_percent.reindex(order)
    
    # Set index name
    tab_percent.index.name = "Status employment"

    return tab_percent.reset_index()



    # 19. Workforce to population ratio by sex, age group and area of residence (EICV7)
def EICV7_indicator_19_table(df):
    """
    Creates workforce participation table by demographics for population aged 16+.
    Returns weighted means with totals and population counts, including section titles.
    """
    df = df.copy()
    
    # 1. Age 16+ indicator
    df['wap16'] = (df['s1q3y'] >= 16).astype(int)
    
    # 2. Age groups
    def age_group(age):
        if pd.isna(age):
            return np.nan
        elif 16 <= age <= 24:
            return "16-24"
        elif 25 <= age <= 34:
            return "25-34"
        elif 35 <= age <= 44:
            return "35-44"
        elif 45 <= age <= 54:
            return "45-54"
        elif 55 <= age <= 64:
            return "55-64"
        elif age >= 65:
            return "65+"
        else:
            return np.nan

    df['age4'] = df['s1q3y'].apply(age_group)
    
    # Filter population 16+
    df16 = df[df['wap16']==1].copy()
    
    # Weighted mean function
    def weighted_mean(subdf):
        return np.average(subdf['workforce_pop'], weights=subdf['weight'])
    
    # --- Rwanda total ---
    rwanda_total = pd.Series({
        'Male': weighted_mean(df16[df16['s1q1']=='Male']),
        'Female': weighted_mean(df16[df16['s1q1']=='Female'])
    }, name='Rwanda')
    rwanda_total['Total'] = (rwanda_total['Male'] + rwanda_total['Female']) / 2
    
    # --- Area of residence ---
    tab_ur = df16.groupby('ur', observed=False).apply(lambda g: pd.Series({
        'Male': weighted_mean(g[g['s1q1']=='Male']),
        'Female': weighted_mean(g[g['s1q1']=='Female'])
    }))
    tab_ur['Total'] = (tab_ur['Male'] + tab_ur['Female']) / 2
    
    # --- Province ---
    tab_province = df16.groupby('province', observed=False).apply(lambda g: pd.Series({
        'Male': weighted_mean(g[g['s1q1']=='Male']),
        'Female': weighted_mean(g[g['s1q1']=='Female'])
    }))
    tab_province['Total'] = (tab_province['Male'] + tab_province['Female']) / 2
    
    # Add "Province" row (average of all provinces)
    province_avg = pd.Series({
        'Male': tab_province['Male'].mean(),
        'Female': tab_province['Female'].mean(),
        'Total': tab_province['Total'].mean()
    }, name='Province')
    
    # --- Age group ---
    tab_age = df16.groupby('age4', observed=False).apply(lambda g: pd.Series({
        'Male': weighted_mean(g[g['s1q1']=='Male']),
        'Female': weighted_mean(g[g['s1q1']=='Female'])
    }))
    tab_age['Total'] = (tab_age['Male'] + tab_age['Female']) / 2
    
    # Add Total row for Age group only
    age_total = pd.Series({
        'Male': tab_age['Male'].mean(),
        'Female': tab_age['Female'].mean(),
        'Total': tab_age['Total'].mean()
    }, name='Total')
    
    # --- Population aged 16+ in 000s ---
    pop16_row = pd.Series({
        'Male': int(df16[df16['s1q1']=='Male']['weight'].sum()/1000),
        'Female': int(df16[df16['s1q1']=='Female']['weight'].sum()/1000),
        'Total': int(df16['weight'].sum()/1000)
    }, name='Population aged 16+ years (000s)')
    
    # --- Combine all sections with title rows ---
    final_table = pd.concat([
        pd.DataFrame([rwanda_total]),

        pd.DataFrame(index=["Area of residence"]),  # title row
        tab_ur,

        pd.DataFrame(index=["Province"]),  # title row
        tab_province,
        pd.DataFrame([province_avg]),

        pd.DataFrame(index=["Age group"]),  # title row
        tab_age,
        pd.DataFrame([age_total]),

        pd.DataFrame([pop16_row])
    ])
    
    # Round percentages (except population row)
    mask = final_table.index != "Population aged 16+ years (000s)"
    final_table.loc[mask] = final_table.loc[mask].round(1)
    
    # Replace NaNs in title rows with blanks
    final_table = final_table.fillna("")
    
    # Set index name
    final_table.index.name = "Demographic characteristics"
    
    return final_table.reset_index()



    # 20. Number of females per 100 males, by district, (EICV7)
def EICV7_indicator_20_table(df):
    """
    Create table of females per 100 males by district plus 'All Rwanda' total row.
    Expects df to have columns:
      - 'district': district name or code
      - 's1q1': sex (Male/Female)
      - 'weight': survey weights
    """
    # Ensure sex column is standardized
    df = df.copy()
    df['s1q1'] = df['s1q1'].astype(str).str.strip().str.lower()

    # Map to numeric codes (1=Male, 2=Female)
    df['s1q1'] = df['s1q1'].map({'male': 1, 'female': 2})
    if df['s1q1'].isna().any():
        raise ValueError("Unexpected values in 's1q1' column. Expected 'Male' or 'Female'.")

    # Weighted sums by district and sex
    pivot = (df.groupby(['district', 's1q1'], observed=True)['weight']
               .sum()
               .unstack(fill_value=0)
               .reset_index())
    pivot = pivot.rename(columns={1: 'Males', 2: 'Females'})

    # Compute ratio females per 100 males
    pivot['Females_per_100_males'] = (pivot['Females'] / pivot['Males'] * 100).round(0).astype(int)

    # Total for all Rwanda
    total_males = pivot['Males'].sum()
    total_females = pivot['Females'].sum()
    total_ratio = round(total_females / total_males * 100)

    all_rwanda_row = pd.DataFrame({
        'district': ['All Rwanda'],
        'Females_per_100_males': [total_ratio]
    })

    # Keep only district + ratio column
    pivot = pivot[['district', 'Females_per_100_males']]

    # Add All Rwanda row on top
    result = pd.concat([all_rwanda_row, pivot], ignore_index=True)

    return result


    # 21. Sex of the Household-heads by district, (EICV7)
def EICV7_indicator_21_table(df):
    # Filter EICV7 if 'survey' column exists
    if "survey" in df.columns:
        df = df[df["survey"] == "EICV7"].copy()
    else:
        df = df.copy()

    # Map string categories to codes
    df["s1q1_code"] = df["s1q1"].map({"Male": 1, "Female": 2})
    df["s1q2_code"] = df["s1q2"].map({"Household head (HH)": 1})
    df["s1q7a_code"] = df["s1q7a"].map({"Yes": 1, "No": 0})
    df["s1q14_code"] = df["s1q14"].map({"Yes": 1})

    marital_map = {
        "Married monogamously with legal certificate": 1,
        "Married monogamously without legal certificate": 2,
        "Married polygamously": 3,
        "Divorced": 4,
        "Separated": 5,
        "Single": 6,
        "Widowed": 7
    }
    df["s1q4_code"] = df["s1q4"].map(marital_map)

    df["ind_01_pp_05"] = np.nan

    # Male-headed
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 1

    # Female-headed
    df.loc[
        (df["s1q1_code"] == 2) &
        (df["s1q2_code"] == 1) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 2

    # De facto Female-headed (overwrite)
    df.loc[
        (df["s1q1_code"] == 1) &
        (df["s1q2_code"] == 1) &
        (df["s1q7a_code"] == 1) &
        (df["s1q7"] >= 6) &
        (df["s1q4_code"].between(1, 3)) &
        (df["s1q14_code"] == 1),
        "ind_01_pp_05"
    ] = 3

    df = df.dropna(subset=["ind_01_pp_05"])

    labels = {1: "Male Headed", 2: "Female Headed", 3: "De facto Female Headed"}
    df["ind_01_pp_05"] = df["ind_01_pp_05"].map(labels)

    group = (
        df.groupby(["district", "ind_01_pp_05"], observed=False)
        .agg(total_weight=("weight", "sum"))
        .reset_index()
    )

    totals = group.groupby("district", observed=False)["total_weight"].sum().reset_index(name="district_total_weight")
    group = group.merge(totals, on="district")

    group["percent"] = 100 * group["total_weight"] / group["district_total_weight"]

    table = group.pivot(index="district", columns="ind_01_pp_05", values="percent").fillna(0)

    total_weights = df.groupby("district", observed=False)["weight"].sum().div(1000).round(0)
    table["Total number of households (000s)"] = total_weights

    for col in ["Male Headed", "Female Headed", "De facto Female Headed"]:
        if col not in table.columns:
            table[col] = 0

    table = table[["Male Headed", "Female Headed", "De facto Female Headed", "Total number of households (000s)"]]
    table = table.round(1)

    # Add the constant total percent column
    table["Total (%)"] = 100

    # Reorder columns so Total (%) comes before Total number of households
    table = table[["Male Headed", "Female Headed", "De facto Female Headed", "Total (%)", "Total number of households (000s)"]]

    # Add national (All Rwanda) row
    national_weights = df.groupby("ind_01_pp_05", observed=False)["weight"].sum()
    national_total = national_weights.sum()
    national_percent = (national_weights / national_total) * 100

    national_row = pd.DataFrame({
        "Male Headed": [national_percent.get("Male Headed", 0)],
        "Female Headed": [national_percent.get("Female Headed", 0)],
        "De facto Female Headed": [national_percent.get("De facto Female Headed", 0)],
        "Total (%)": [100],
        "Total number of households (000s)": [national_total / 1000]
    }, index=["All Rwanda"]).round(1)

    final_table = pd.concat([national_row, table])

    # ✅ Keep district as index but rename it
    final_table.index.name = "District"

    return final_table.reset_index()


    # 22. Percentage of Households in informal Unions, by district (EICV7)
def EICV7_indicator_22_table(df):
    """
    Calculate weighted mean percentage of households in informal unions by district,
    including 'All Rwanda' total row.

    The function automatically constructs 'ind_01_pp_07' based on:
      - s1q2 = Household head (HH)
      - s1q4 = marital status of HH

    Expects df to have:
      - 'district': district name (string)
      - 's1q2': relationship to HH
      - 's1q4': marital status
      - 'weight': survey weights
    """

    df = df.copy()

    # Define marriage categories
    legal_union = "Married monogamously with legal certificate"
    informal_unions = [
        "Married monogamously without legal certificate",
        "Married polygamously"
    ]

    # Create the indicator column
    mask = df['s1q2'] == 'Household head (HH)'
    df['ind_01_pp_07'] = pd.NA
    df.loc[mask & (df['s1q4'] == legal_union), 'ind_01_pp_07'] = 0
    df.loc[mask & (df['s1q4'].isin(informal_unions)), 'ind_01_pp_07'] = 100

    # Convert to numeric (0/100 or 0/1)
    df['ind_01_pp_07'] = pd.to_numeric(df['ind_01_pp_07'], errors='coerce')
    if df['ind_01_pp_07'].max(skipna=True) and df['ind_01_pp_07'].max() > 1:
        df['ind_01_pp_07'] = df['ind_01_pp_07'] / 100.0

    # Keep only rows with needed info
    df_clean = df.dropna(subset=['district', 'ind_01_pp_07', 'weight']).copy()

    # Weighted sum & total weight per district
    grouped = df_clean.groupby('district').apply(
        lambda x: pd.Series({
            'weighted_sum': np.sum(x['ind_01_pp_07'] * x['weight']),
            'total_weight': np.sum(x['weight'])
        })
    ).reset_index()

    # Weighted mean %
    grouped['Percentage of households in informal unions'] = (
        grouped['weighted_sum'] / grouped['total_weight'] * 100
    ).round(1)

    # Final table
    result = grouped[['district', 'Percentage of households in informal unions']]

    # National (All Rwanda) row
    national_weighted_sum = np.sum(df_clean['ind_01_pp_07'] * df_clean['weight'])
    national_total_weight = np.sum(df_clean['weight'])
    national_percentage = round(100 * national_weighted_sum / national_total_weight, 1)

    national_row = pd.DataFrame({
        'district': ['All Rwanda'],
        'Percentage of households in informal unions': [national_percentage]
    })

    # Add All Rwanda row on top
    result = pd.concat([national_row, result], ignore_index=True)

    return result

#     # 23. Net and gross attendance rates in primary school by District, (EICV7)
# def EICV7_indicator_23_table(df):

#     # 24. Percentage of population with health insurance, by district, (EICV7)
# def EICV7_indicator_24_table(df):

#     # 25. % of male-headed households, (EICV7)
# def EICV7_indicator_25_table(df):

#     # 26. % of Female-headed households, (EICV7)
# def EICV7_indicator_26_table(df):

#     # 27. % of De facto female-headed households, (EICV7)
# def EICV7_indicator_27_table(df):

# 28. Distribution of workers by main occupation according to sex (EICV7)
def EICV7_indicator_28_table(df):
    """
    Creates occupation distribution table by sex for population aged 16+.
    Returns percentages with totals and population counts.
    """
    df = df.copy()
    
    # 1. Filter population aged 16+
    df16 = df[df['s1q3y'] >= 16].copy()
    
    # 2. Pivot table: sum weights by occupation and sex
    tab = df16.pivot_table(
        index='s6bq3',
        columns='s1q1',
        values='weight',
        aggfunc='sum',
        fill_value=0
    )
    
    # 3. Convert to percentages by sex
    tab_percent = tab.div(tab.sum(axis=0), axis=1) * 100
    tab_percent = tab_percent.round(1)
    
    # 4. Total column: average of Male and Female percentages
    tab_percent['Total'] = ((tab_percent['Male'] + tab_percent['Female']) / 2).round(1)
    
    # 5. Add Total row for percentages
    total_percent_row = pd.Series({
        'Male': 100.0,
        'Female': 100.0,
        'Total': 100.0
    }, name='Total')
    
    tab_percent = pd.concat([tab_percent, total_percent_row.to_frame().T])
    
    # 6. Population counts row (000s)
    total_male_pop = int(df16[df16['s1q1']=='Male']['weight'].sum()/1000)
    total_female_pop = int(df16[df16['s1q1']=='Female']['weight'].sum()/1000)
    total_pop = total_male_pop + total_female_pop
    
    pop_row = pd.Series({
        'Male': total_male_pop,
        'Female': total_female_pop,
        'Total': total_pop
    }, name='Count(000s)')
    
    # 7. Combine percentages and population counts
    final_table = pd.concat([tab_percent, pop_row.to_frame().T])
    
    # 8. Keep only the three columns
    final_table = final_table[['Male','Female','Total']]
    
    # Set index name
    final_table.index.name = "Occupation"
    
    return final_table.reset_index()



    # 29. Percentage distribution of working population by status in employment according to area of residence and sex (EICV7)
def EICV7_indicator_29_table(df):
    """
    Creates workforce status distribution table by area (Rwanda, Urban, Rural) 
    for working population aged 16+. Returns single combined table with section titles.
    """
    df = df.copy()
    
    # Filter working population aged 16+
    df16_working = df[(df['s1q3y'] >= 16) & (df['working_status']=='Working')]
    
    # Employment status order
    status_order = [
        'Employee',
        'Employer (with regular employees)',
        'Own account workers (without regular employees)',
        'Member of cooperatives',
        'Contributing family worker',
        'Non-paid apprentice/interne and volunteer/other'
    ]
    
    # Function to compute weighted percentages with Total column
    def weighted_percent(area_df):
        res = []
        total_male = area_df[area_df['s1q1']=='Male']['weight'].sum()
        total_female = area_df[area_df['s1q1']=='Female']['weight'].sum()
        for status in status_order:
            male_val = area_df[(area_df['s1q1']=='Male') & (area_df['s6bq7']==status)]['weight'].sum()
            female_val = area_df[(area_df['s1q1']=='Female') & (area_df['s6bq7']==status)]['weight'].sum()
            total_val = round((male_val / total_male * 100 + female_val / total_female * 100) / 2, 1) if total_male>0 and total_female>0 else 0
            res.append({
                'Male': round(male_val / total_male * 100,1) if total_male>0 else 0,
                'Female': round(female_val / total_female * 100,1) if total_female>0 else 0,
                'Total': total_val
            })
        res.append({'Male':100.0, 'Female':100.0, 'Total':100.0})
        return pd.DataFrame(res, index=status_order + ['Total'])
    
    # Rwanda total
    tab_rwanda = weighted_percent(df16_working)
    
    # Urban
    df_urban = df16_working[df16_working['ur']=='Urban']
    tab_urban = weighted_percent(df_urban)
    
    # Rural
    df_rural = df16_working[df16_working['ur']=='Rural']
    tab_rural = weighted_percent(df_rural)
    
    # --- Combine all sections with individual title rows ---
    final_table = pd.concat([
        pd.DataFrame(index=["Rwanda"]),  # title row
        tab_rwanda,
        
        pd.DataFrame(index=["Urban"]),  # title row
        tab_urban,
        
        pd.DataFrame(index=["Rural"]),  # title row
        tab_rural
    ])
    
    # Replace NaNs in title rows with blanks
    final_table = final_table.fillna("")
    
    # Set index name
    final_table.index.name = "Employment status"
    
    return final_table.reset_index()



    # 30. Percentage distribution of working population by institutional sector according to sex and type of residence (EICV7)
def EICV7_indicator_30_table(df):
    """
    Creates institutional sector distribution table by area (Rwanda, Urban, Rural) 
    for working population aged 16+. Returns single combined table with section titles.
    """
    df = df.copy()
    
    # Filter working population aged 16+
    df16_working = df[(df['s1q3y'] >= 16) & (df['working_status']=='Working')]
    
    # Function to compute weighted percentages with Total
    def weighted_percent(area_df):
        sectors = area_df['inst_sector'].unique()  # Take unique sectors dynamically
        res = []
        total_male = area_df[area_df['s1q1']=='Male']['weight'].sum()
        total_female = area_df[area_df['s1q1']=='Female']['weight'].sum()
        for sector in sectors:
            male_val = area_df[(area_df['s1q1']=='Male') & (area_df['inst_sector']==sector)]['weight'].sum()
            female_val = area_df[(area_df['s1q1']=='Female') & (area_df['inst_sector']==sector)]['weight'].sum()
            total_val = round((male_val / total_male * 100 + female_val / total_female * 100) / 2,1) \
                        if total_male>0 and total_female>0 else 0
            res.append({
                'Male': round(male_val / total_male * 100,1) if total_male>0 else 0,
                'Female': round(female_val / total_female * 100,1) if total_female>0 else 0,
                'Total': total_val
            })
        res.append({'Male':100.0, 'Female':100.0, 'Total':100.0})
        return pd.DataFrame(res, index=list(sectors) + ['Total'])
    
    # Rwanda total
    tab_rwanda = weighted_percent(df16_working)
    
    # Urban
    df_urban = df16_working[df16_working['ur']=='Urban']
    tab_urban = weighted_percent(df_urban)
    
    # Rural
    df_rural = df16_working[df16_working['ur']=='Rural']
    tab_rural = weighted_percent(df_rural)
    
    # --- Combine all sections with individual title rows ---
    final_table = pd.concat([
        pd.DataFrame(index=["Rwanda"]),  # title row
        tab_rwanda,
        
        pd.DataFrame(index=["Urban"]),  # title row
        tab_urban,
        
        pd.DataFrame(index=["Rural"]),  # title row
        tab_rural
    ])
    
    # Replace NaNs in title rows with blanks
    final_table = final_table.fillna("")
    
    # Set index name
    final_table.index.name = "Institutional sector"
    
    return final_table.reset_index()



    # 31. Distribution of workers by broad economic activity, according to level of education attained and sex (EICV7)
def EICV7_indicator_31_table(df):
    """
    Creates broad economic activity distribution table by sex (Both Sexes, Male, Female) 
    and education level for population aged 16+. Returns single combined table with section titles.
    """
    df = df.copy()
    
    # 1. Filter population 16+ and non-missing main_secto
    df16 = df[(df['s1q3y'] >= 16) & df['main_secto'].notna()]
    
    # 2. Define order of education levels (cleaned)
    edu_order = ['None','  Primary not completed ','Completed primary',' Lower Secondary','Upper secondary ','University']
    
    # 3. Function to create economic activity table for a given subset
    def create_activity_table(subset_df):
        res = []
        for edu in edu_order:
            subdf_edu = subset_df[subset_df['educationlevel']==edu]
            total = subdf_edu['weight'].sum()
            
            for activity in ['Agriculture','Industry','Services']:
                val = subdf_edu[subdf_edu['main_secto']==activity]['weight'].sum()
                res.append({'Education': edu, 'Economic activity': activity, 'Percentage': val})
        
        # Convert to DataFrame and pivot
        df_res = pd.DataFrame(res)
        pivot_table = df_res.pivot(index='Education', columns='Economic activity', values='Percentage')
        
        # Convert to percentages and add Total = 100
        pivot_table = pivot_table.div(pivot_table.sum(axis=1), axis=0)*100
        pivot_table['Total'] = 100
        pivot_table = pivot_table.round(1)
        
        # Reindex rows according to edu_order
        pivot_table = pivot_table.reindex(edu_order)
        
        return pivot_table
    
    # 4. Create tables for each sex category
    # Both sexes (all data)
    both_sexes = create_activity_table(df16)
    
    # Male only
    male_df = df16[df16['s1q1']=='Male']
    male_table = create_activity_table(male_df)
    
    # Female only
    female_df = df16[df16['s1q1']=='Female']
    female_table = create_activity_table(female_df)
    
    # 5. Combine all sections with individual title rows
    final_table = pd.concat([
        pd.DataFrame(index=["Both Sexes"]),  # title row
        both_sexes,
        
        pd.DataFrame(index=["Male"]),  # title row
        male_table,
        
        pd.DataFrame(index=["Female"]),  # title row
        female_table
    ])
    
    # Replace NaNs in title rows with blanks
    final_table = final_table.fillna("")
    
    # Set index name
    final_table.index.name = "Education level"
    
    return final_table.reset_index()



    # 32. Mean working hours per week by consumption quintiles and broad sector of economic activity and sex (EICV7)
def EICV7_indicator_32_table(df):
    """
    Returns a table with sectors as section titles (All, Agriculture, Industry, Services),
    quarters as rows under each sector, columns = Both, Male, Female,
    and a 'Total' row for each sector.
    """

    import pandas as pd

    # Column names (fixed as in your dataset)
    sector_col = 'main_secto'
    quintile_col = 'quintile'
    sex_col = 's1q1'
    hours_col = 'usual_hrs'
    weight_col = 'weight'
    age_col = 's1q3y'
    wap_col = 'wap16'

    df = df.copy()

    # 1. Filter working-age population
    df = df[(df[age_col] >= 16) & (df[wap_col] == 1)]

    # 2. Drop missing values
    df = df[df[sector_col].notna() & df[sex_col].notna() & df[quintile_col].notna()]

    # 3. Define order
    sectors = ['All'] + sorted(df[sector_col].unique())
    sexes = ['Both', 'Male', 'Female']
    quarters = sorted(df[quintile_col].unique())

    # 4. Helper to compute table for one sector
    def create_sector_table(subset_df):
        records = []
        for q in quarters:
            sub_q = subset_df[subset_df[quintile_col] == q]

            for sex in sexes:
                if sex == 'Both':
                    sub_sex = sub_q
                else:
                    sub_sex = sub_q[sub_q[sex_col] == sex]

                if sub_sex[weight_col].sum() > 0:
                    mean_val = (sub_sex[hours_col] * sub_sex[weight_col]).sum() / sub_sex[weight_col].sum()
                else:
                    mean_val = 0

                records.append({'Quarter': q, 'Sex': sex, 'MeanHours': mean_val})

        df_rec = pd.DataFrame(records)
        pivot = df_rec.pivot(index='Quarter', columns='Sex', values='MeanHours')
        pivot = pivot.reindex(columns=sexes)  # ensure order Both, Male, Female
        pivot = pivot.round(1)

        # Add total row (average across quarters)
        total = pivot.mean().to_frame().T
        total.index = ['Total']
        pivot = pd.concat([pivot, total])

        return pivot

    # 5. Build final combined table
    final_parts = []
    for sector in sectors:
        subset = df if sector == 'All' else df[df[sector_col] == sector]

        # title row
        final_parts.append(pd.DataFrame(index=[sector]))

        # sector table
        sector_table = create_sector_table(subset)
        final_parts.append(sector_table)

    # 6. Concatenate
    final_table = pd.concat(final_parts)

    # 7. Replace NaNs in title rows with blanks
    final_table = final_table.fillna("")

    # 8. Set index name
    final_table.index.name = "Quarter"

    return final_table.reset_index()



    # 33. Percentage of population with health insurance by sex, (EICV7)
def EICV7_indicator_33_table(df):
    """
    Returns a DataFrame: Percentage of population with health insurance by sex,
    plus a Total row. Uses survey weights.
    """

    df = df.copy()

    # Fixed dataset column names
    sex_col = 's1q1'
    insurance_col = 'ind_01_pp_10a'
    weight_col = 'weight'

    # Ensure weight is numeric
    df[weight_col] = pd.to_numeric(df[weight_col], errors='coerce')

    # Recode insurance Yes/No → 1/0
    df['has_insurance'] = np.where(df[insurance_col] == 'Yes', 1, 0)

    results = []
    for sex in df[sex_col].dropna().unique():
        subdf = df[df[sex_col] == sex]
        total_w = subdf[weight_col].sum()
        mean_val = (subdf['has_insurance'] * subdf[weight_col]).sum() / total_w if total_w > 0 else 0
        results.append({'Sex': sex, '% with health insurance': round(mean_val * 100, 1)})

    # Total row
    total_w = df[weight_col].sum()
    mean_total = (df['has_insurance'] * df[weight_col]).sum() / total_w if total_w > 0 else 0
    results.append({'Sex': 'Total', '% with health insurance': round(mean_total * 100, 1)})

    # Explicitly return as DataFrame
    results_df = pd.DataFrame(results)

    return results_df
def EICV7_indicator_33_figure(df):
    """
    Returns a bar chart (matplotlib Figure + base64) for % with health insurance by sex.
    Excludes the 'Total' row.
    """
    df = df.copy()

    # Fixed dataset column names
    sex_col = 's1q1'
    insurance_col = 'ind_01_pp_10a'
    weight_col = 'weight'

    # Ensure weight is numeric
    df[weight_col] = pd.to_numeric(df[weight_col], errors='coerce')

    # Recode insurance Yes/No → 1/0
    df['has_insurance'] = np.where(df[insurance_col] == 'Yes', 1, 0)

    results = []
    for sex in df[sex_col].dropna().unique():
        subdf = df[df[sex_col] == sex]
        total_w = subdf[weight_col].sum()
        mean_val = (subdf['has_insurance'] * subdf[weight_col]).sum() / total_w if total_w > 0 else 0
        results.append({'Sex': sex, '% with health insurance': round(mean_val * 100, 1)})

    # Total row
    total_w = df[weight_col].sum()
    mean_total = (df['has_insurance'] * df[weight_col]).sum() / total_w if total_w > 0 else 0
    results.append({'Sex': 'Total', '% with health insurance': round(mean_total * 100, 1)})

    # Explicitly return as DataFrame
    results_df = pd.DataFrame(results)

    table = results_df

    # Filter out total for plotting
    plot_data = table[table['Sex'] != 'Total']

    sns.set_theme(style="whitegrid")
    palette = {'Male': '#2D51A1', 'Female': '#33A7DF'}

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.barplot(
        x='Sex', 
        y='% with health insurance', 
        data=plot_data,
        palette=palette, 
        edgecolor="black",
        ax=ax
    )

    # Add labels on top of bars
    for p in ax.patches:
        if p.get_height() > 0:
            ax.annotate(f"{p.get_height():.1f}%",
                        (p.get_x() + p.get_width() / 2., p.get_height()),
                        ha='center', va='bottom',
                        fontsize=10, fontweight='bold')

    # Formatting
    ax.set_title('Percentage of Population with Health Insurance by Sex', fontsize=13, fontweight='bold')
    ax.set_ylabel('Percentage (%)')
    ax.set_xlabel('')
    ax.set_ylim(0, max(plot_data['% with health insurance']) * 1.15)

    # Encode to base64 for embedding in reports
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=300)
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close(fig)

    return fig, img_base64

# 34. Net and gross attendance rates in secondary school by urban/rural, province, and consumption quintile (EICV7)
# def EICV7_indicator_34_table(df):
# 35. Gender Parity Index (GPI) for primary and secondary school attendance for girls compared to boys by urban/rural, province, age groups and consumption quintile, (EICV7)
def EICV7_indicator_35_table(df):
    """
    Returns a formatted GPI table with spanning headers for:
    - Net Attendance Rate (NAR)
    - Gross Attendance Ratio (GAR)
    Breakdowns: All Rwanda, Area of residence, Province, Quintile.
    Section titles appear as blank rows.
    """

    # --- Step 1: Define age groups and attendance ---
    primary_classes = ["P1","P2","P3","P4","P5","P6"]
    secondary_classes = ["S1","S2","S3","S4","S5","S6"]

    df = df.copy()
    df['primary_age'] = df['s1q3y'].between(7, 12)
    df['secondary_age'] = df['s1q3y'].between(13, 18)

    df['attended_primary'] = df['s4aq6b'].astype(str).str.upper().isin(primary_classes)
    df['attended_secondary'] = df['s4aq6b'].astype(str).str.upper().isin(secondary_classes)

    # Numerator & Denominator
    df['num_NAR_primary'] = df['primary_age'] & df['attended_primary']
    df['deno_NAR_primary'] = df['primary_age']

    df['num_GAR_primary'] = df['attended_primary'].astype(int)
    df['deno_GAR_primary'] = df['primary_age']

    df['num_NAR_secondary'] = df['secondary_age'] & df['attended_secondary']
    df['deno_NAR_secondary'] = df['secondary_age']

    df['num_GAR_secondary'] = df['attended_secondary'].astype(int)
    df['deno_GAR_secondary'] = df['secondary_age']

    # --- Step 2: Weighted ratio function ---
    def weighted_ratio(num, denom, weight):
        num_w = (num * weight).sum()
        den_w = (denom * weight).sum()
        return np.nan if den_w == 0 else 100 * num_w / den_w

    # --- Step 3: Compute all GPI indicators ---
    def compute_all_gpi(df, group_col=None, group_labels=None):
        results = []

        groups = {None: df}  # default all data
        if group_col:
            for label in group_labels:
                groups[label] = df[df[group_col] == label]

        for label, df_sub in groups.items():
            gpi_dict = {'Category': 'Total' if label is None else label}
            for ind_name, num_col, den_col in [
                ('Primary NAR', 'num_NAR_primary','deno_NAR_primary'),
                ('Secondary NAR', 'num_NAR_secondary','deno_NAR_secondary'),
                ('Primary GAR', 'num_GAR_primary','deno_GAR_primary'),
                ('Secondary GAR', 'num_GAR_secondary','deno_GAR_secondary')
            ]:
                girls = weighted_ratio(df_sub[df_sub['s1q1'] == 'Female'][num_col],
                                       df_sub[df_sub['s1q1'] == 'Female'][den_col],
                                       df_sub[df_sub['s1q1'] == 'Female']['weight'])
                boys = weighted_ratio(df_sub[df_sub['s1q1'] == 'Male'][num_col],
                                      df_sub[df_sub['s1q1'] == 'Male'][den_col],
                                      df_sub[df_sub['s1q1'] == 'Male']['weight'])
                gpi_dict[ind_name] = round(girls / boys, 2) if boys > 0 else np.nan

            results.append(gpi_dict)

        return pd.DataFrame(results)

    # --- Step 4: Collect sections ---
    final_parts = []

    def section_title_row(title):
        """Return a one-row DataFrame for section titles with blanks in other columns"""
        return pd.DataFrame([[title] + [""]*4],
                            columns=["Category","Primary NAR","Secondary NAR","Primary GAR","Secondary GAR"])

    # All Rwanda
    final_parts.append(section_title_row("All Rwanda"))
    final_parts.append(compute_all_gpi(df))

    # Area of residence
    final_parts.append(section_title_row("Area of residence"))
    final_parts.append(compute_all_gpi(df, 'ur', ['Urban','Rural']))

    # Province
    final_parts.append(section_title_row("Province"))
    final_parts.append(compute_all_gpi(df, 'province',
                                       ['City of Kigali','Southern','Western','Northern','Eastern']))

    # Quintile
    final_parts.append(section_title_row("Quintile"))
    final_parts.append(compute_all_gpi(df, 'quintile',['Q1','Q2','Q3','Q4','Q5']))

    # Combine
    final_gpi = pd.concat(final_parts, ignore_index=True)

    # --- Step 5: Set spanning headers with correct order ---
    col_map = {
        'Category': ("Category", ""),
        'Primary NAR': ("Net Attendance Rate (NAR)", "Primary GPI"),
        'Secondary NAR': ("Net Attendance Rate (NAR)", "Secondary GPI"),
        'Primary GAR': ("Gross Attendance Ratio (GAR)", "Primary GPI"),
        'Secondary GAR': ("Gross Attendance Ratio (GAR)", "Secondary GPI")
    }

    new_cols = [col_map.get(c, (c, "")) for c in final_gpi.columns]
    final_gpi.columns = pd.MultiIndex.from_tuples(new_cols)

    # Ensure subcolumn order: Primary then Secondary
    final_gpi = final_gpi.reindex(columns=[
        ("Category",""),
        ("Net Attendance Rate (NAR)", "Primary GPI"),
        ("Net Attendance Rate (NAR)", "Secondary GPI"),
        ("Gross Attendance Ratio (GAR)", "Primary GPI"),
        ("Gross Attendance Ratio (GAR)", "Secondary GPI"),
    ])

    return final_gpi





    # 36. Percentage of population aged 18 to 30 years who have ever attended tertiary education by sex, (EICV7)
def EICV7_indicator_36_table(df):
    """
    Creates tertiary education attendance table for population aged 18-30 by sex.
    Returns DataFrame with percentages.
    """
    df = df.copy()

    # Keep ages 18–30
    df = df[df['s1q3y'].between(18, 30)]

    # Convert to string and strip to avoid encoding/whitespace issues
    df['s4aq2'] = df['s4aq2'].astype(str).str.strip()

    # Indicator: currently attending tertiary
    df['attended_tertiary'] = (df['s4aq2'] == 'Tertiary').astype(int)

    results = []
    for sex, sub in df.groupby('s1q1', observed=True):
        # Weighted mean using the original survey weights
        pct = np.sum(sub['attended_tertiary'] * sub['weight']) / np.sum(sub['weight']) * 100
        results.append({'Sex': sex, 'Percent': round(pct, 1)})

    # Total
    total_pct = np.sum(df['attended_tertiary'] * df['weight']) / np.sum(df['weight']) * 100
    results.append({'Sex': 'Total', 'Percent': round(total_pct, 1)})

    table = pd.DataFrame(results).set_index('Sex')
    
    return table.reset_index()
def EICV7_indicator_36_figure(df):
    """
    Returns a bar chart (matplotlib Figure + base64) for % attending tertiary education by sex.
    Excludes the 'Total' row.
    """
    import seaborn as sns
    import matplotlib.pyplot as plt
    import io
    import base64
    
    df = df.copy()

    # Keep ages 18–30
    df = df[df['s1q3y'].between(18, 30)]

    # Convert to string and strip to avoid encoding/whitespace issues
    df['s4aq2'] = df['s4aq2'].astype(str).str.strip()

    # Indicator: currently attending tertiary
    df['attended_tertiary'] = (df['s4aq2'] == 'Tertiary').astype(int)

    results = []
    for sex, sub in df.groupby('s1q1', observed=True):
        # Weighted mean using the original survey weights
        pct = np.sum(sub['attended_tertiary'] * sub['weight']) / np.sum(sub['weight']) * 100
        results.append({'Sex': sex, '% attending tertiary': round(pct, 1)})

    # Create DataFrame for plotting
    plot_data = pd.DataFrame(results)

    # Set up plotting
    sns.set_theme(style="whitegrid")
    palette = {'Male': '#2D51A1', 'Female': '#33A7DF'}

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.barplot(
        x='Sex', 
        y='% attending tertiary', 
        data=plot_data,
        palette=palette, 
        edgecolor="black",
        ax=ax
    )

    # Add labels on top of bars
    for p in ax.patches:
        if p.get_height() > 0:
            ax.annotate(f"{p.get_height():.1f}%",
                        (p.get_x() + p.get_width() / 2., p.get_height()),
                        ha='center', va='bottom',
                        fontsize=10, fontweight='bold')

    # Formatting
    ax.set_title('Percentage of Population Aged 18–30 Attending Tertiary Education by Sex', 
                 fontsize=13, fontweight='bold')
    ax.set_ylabel('Percentage (%)')
    ax.set_xlabel('')
    ax.set_ylim(0, max(plot_data['% attending tertiary']) * 1.15)

    # Encode to base64 for embedding in reports
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=300)
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close(fig)

    return fig, img_base64



    # 37. Percentage of individuals (6+) that have ever attended school by sex and District, (EICV7)
def EICV7_indicator_37_table(df):
    """
    Creates table showing percentage of population (age 6+) who have ever attended school,
    by district and sex. Returns DataFrame with district-level and national statistics.
    """
    
    def safe_weighted_mean(values, weights):
        """Compute weighted mean safely, handling empty inputs or zero weights."""
        if len(values) == 0 or weights.sum() == 0:
            return np.nan
        return np.average(values, weights=weights)
    
    df = df.copy()

    # Fill missing districts
    if isinstance(df['district'].dtype, pd.CategoricalDtype):
        df['district'] = df['district'].cat.add_categories('Unknown')
    df['district'] = df['district'].fillna('Unknown').astype(str)

    # Normalize attended_col
    if pd.api.types.is_numeric_dtype(df['s4aq1']):
        df['s4aq1'] = df['s4aq1'].map({1: 'yes', 2: 'no'}).fillna('unknown')
    else:
        df['s4aq1'] = df['s4aq1'].astype(str).str.lower()

    # Indicator: 100 if attended, 0 if not, only age >= 6
    df['ind_04_pp_30'] = np.nan
    df.loc[df['s1q3y'] >= 6, 'ind_04_pp_30'] = 0
    df.loc[(df['s1q3y'] >= 6) & (df['s4aq1'] == 'yes'), 'ind_04_pp_30'] = 100

    df_filtered = df[df['s1q3y'] >= 6].copy()

    # Group by district and sex
    grouped_means = (
        df_filtered.groupby(['district', 's1q1'], observed=True)
        .apply(lambda g: safe_weighted_mean(g['ind_04_pp_30'], g['weight']))
        .unstack('s1q1')
        .reset_index()
    )

    # Rename columns based on actual sex column values
    col_map = {col: f"{col} Mean (%)" for col in grouped_means.columns if col in ['Male', 'Female']}
    grouped_means = grouped_means.rename(columns=col_map)

    # Total population by district
    total_pop = (
        df_filtered.groupby('district', observed=True)['weight']
        .sum()
        .div(1000)
        .reset_index()
        .rename(columns={'weight': 'Population aged 6+ years (000s)'}))
    
    # Merge means and population
    table = pd.merge(grouped_means, total_pop, on='district', how='left')

    # National totals
    def national_stats(sex=None):
        subset = df_filtered if sex is None else df_filtered[df_filtered['s1q1'] == sex]
        mean_val = safe_weighted_mean(subset['ind_04_pp_30'], subset['weight'])
        pop_val = subset['weight'].sum() / 1000 if sex is None else np.nan
        return mean_val, pop_val

    nat = {
        'district': 'All Rwanda',
        'Male Mean (%)': national_stats('Male')[0],
        'Female Mean (%)': national_stats('Female')[0],
        'Population aged 6+ years (000s)': national_stats(None)[1]
    }

    nat_df = pd.DataFrame([nat])
    table = pd.concat([nat_df, table], ignore_index=True)

    # Map numeric district codes to names
    district_labels = {
        '11': "Nyarugenge", '12': "Gasabo", '13': "Kicukiro", '21': "Nyanza", '22': "Gisagara",
        '23': "Nyaruguru", '24': "Ruhango", '25': "Muhanga", '26': "Kamonyi", '27': "Karongi",
        '28': "Rutsiro", '31': "Huye", '32': "Nyamagabe", '33': "Rwamagana", '34': "Rulindo",
        '35': "Nyamasheke", '36': "Rubavu", '37': "Rusizi", '41': "Musanze", '42': "Burera",
        '43': "Gakenke", '44': "Gicumbi", '45': "Nyabihu", '51': "Ngororero", '52': "Kirehe",
        '53': "Ngoma", '54': "Gatsibo", '55': "Kayonza", '56': "Bugesera"
    }
    
    table['district'] = table['district'].replace(district_labels)

    # Round numeric columns
    for col in ['Male Mean (%)', 'Female Mean (%)']:
        table[col] = table[col].round(1)
    table['Population aged 6+ years (000s)'] = table['Population aged 6+ years (000s)'].round(0).astype(int)

    # Set index name
    table.index.name = "Geographic area"

    return table.reset_index(drop=True)



    # 38. Population aged 5 years and above with disability, by sex, (EICV7)
def EICV7_indicator_38_table(df):
    """
    Table 6.1: Population aged 5 and above with disability, by sex (EICV7)
    Wide format: Indicator as rows, Male/Female/Total as separate columns.
    """

    df = df.copy()
    # Create weight2 in thousands
    df['weight2'] = df['weight'] / 1000

    # 1. Filter population aged 5+
    df5 = df[df['s1q3y'] >= 5]

    # 2. Disability indicators (excluding national-level)
    difficulty_indicators = {
        'ind_01_pp_09a': "Difficulty in seeing",
        'ind_01_pp_09b': "Difficulty in hearing",
        'ind_01_pp_09c': "Difficulty in moving",
        'ind_01_pp_09d': "Difficulty in remembering or concentrating",
        'ind_01_pp_09e': "Difficulty in communicating",
        'ind_01_pp_09f': "Difficulty in self-care (such as: washing all over or dressing)",
    }

    results = []

    # 3a. Compute each difficulty separately
    for ind, label in difficulty_indicators.items():
        df5[ind] = pd.to_numeric(df5[ind], errors='coerce')
        row = {'Indicator': label}

        for sex in df5['s1q1'].unique().tolist() + ['Total']:
            subdf = df5 if sex == 'Total' else df5[df5['s1q1'] == sex]
            w_sum = subdf['weight2'].sum()

            mean_val = (subdf[ind] * subdf['weight2']).sum() / w_sum if w_sum > 0 else 0
            sub_sum = subdf.loc[subdf[ind] == 100, 'weight2'].sum()

            if sex != 'Total':
                row[f'{sex} (%)'] = round(mean_val, 1)
            else:
                row['Total (%)'] = round(mean_val, 1)
                row['Total population aged 5+ (000s)'] = round(sub_sum, 0)

        results.append(row)

    # 3b. Compute "% with disability at National level" (any difficulty)
    df5["any_disability"] = (
        (df5[list(difficulty_indicators.keys())] == 100)
        .any(axis=1)
        .astype(int) * 100
    )

    row = {'Indicator': "% with disability at National level"}
    for sex in df5['s1q1'].unique().tolist() + ['Total']:
        subdf = df5 if sex == 'Total' else df5[df5['s1q1'] == sex]
        w_sum = subdf['weight2'].sum()

        mean_val = (subdf["any_disability"] * subdf['weight2']).sum() / w_sum if w_sum > 0 else 0

        if sex != 'Total':
            row[f'{sex} (%)'] = round(mean_val, 1)
        else:
            row['Total (%)'] = round(mean_val, 1)
            # FIX: total population aged 5+ for national level is sum of all weights
            row['Total population aged 5+ (000s)'] = round(df5['weight2'].sum(), 0)

    # Insert national-level row at the top
    results.insert(0, row)

    # 4. Build table
    result_table = pd.DataFrame(results)

    # 5. Ensure consistent column order
    col_order = ['Indicator', 'Male (%)', 'Female (%)', 'Total (%)', 'Total population aged 5+ (000s)']
    result_table = result_table[[c for c in col_order if c in result_table.columns]]

    return result_table




    # 39. Percentage of population with health insurance by sex, (EICV7)
def EICV7_indicator_39_table(df):
    """
    Table: Percentage of population with health insurance by sex
    Returns a DataFrame with Male, Female, and Total rows.
    """

    df = df.copy()
    sex_col = 's1q1'
    insurance_col = 'ind_01_pp_10a'
    weight_col = 'weight'

    # Convert weight to numeric
    df[weight_col] = pd.to_numeric(df[weight_col], errors='coerce')

    # Recode Yes/No → 1/0
    df['has_insurance'] = np.where(df[insurance_col] == 'Yes', 1, 0)

    results = []

    # By sex
    for sex in df[sex_col].dropna().unique():
        subdf = df[df[sex_col] == sex]
        total_w = subdf[weight_col].sum()
        mean_val = (subdf['has_insurance'] * subdf[weight_col]).sum() / total_w if total_w > 0 else 0
        results.append({'Sex': sex, '% with health insurance': round(mean_val * 100, 1)})

    # Total row
    total_w = df[weight_col].sum()
    mean_total = (df['has_insurance'] * df[weight_col]).sum() / total_w if total_w > 0 else 0
    results.append({'Sex': 'Total', '% with health insurance': round(mean_total * 100, 1)})

    table = pd.DataFrame(results)

    return table


def EICV7_indicator_39_figure(df):
    """
    Figure: Bar chart of % with health insurance by sex
    Returns (matplotlib Figure, base64 string).
    """

    df = df.copy()
    sex_col = 's1q1'
    insurance_col = 'ind_01_pp_10a'
    weight_col = 'weight'

    # Convert weight to numeric
    df[weight_col] = pd.to_numeric(df[weight_col], errors='coerce')

    # Recode Yes/No → 1/0
    df['has_insurance'] = np.where(df[insurance_col] == 'Yes', 1, 0)

    results = []

    # By sex
    for sex in df[sex_col].dropna().unique():
        subdf = df[df[sex_col] == sex]
        total_w = subdf[weight_col].sum()
        mean_val = (subdf['has_insurance'] * subdf[weight_col]).sum() / total_w if total_w > 0 else 0
        results.append({'Sex': sex, '% with health insurance': round(mean_val * 100, 1)})

    # Total row
    total_w = df[weight_col].sum()
    mean_total = (df['has_insurance'] * df[weight_col]).sum() / total_w if total_w > 0 else 0
    results.append({'Sex': 'Total', '% with health insurance': round(mean_total * 100, 1)})

    table = pd.DataFrame(results)

    # Exclude total for plotting
    plot_data = table[table['Sex'] != 'Total']

    # Colors
    palette = {
        'Male': '#2D51A1',
        'Female': '#33A7DF'
    }

    # Plot
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(7, 5))

    sns.barplot(
        x='Sex',
        y='% with health insurance',
        data=plot_data,
        palette=palette,
        edgecolor="black",
        ax=ax
    )

    # Add labels
    for p in ax.patches:
        if p.get_height() > 0:
            ax.annotate(f"{p.get_height():.1f}%",
                        (p.get_x() + p.get_width() / 2., p.get_height()),
                        ha='center', va='bottom',
                        fontsize=10, fontweight='bold')

    # Formatting
    ax.set_title('Percentage of Population with Health Insurance by Sex',
                 fontsize=13, fontweight='bold')
    ax.set_ylabel('Percentage (%)')
    ax.set_xlabel('')
    ax.set_ylim(0, max(plot_data['% with health insurance']) * 1.15)

    # Encode to base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=300)
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close(fig)

    return fig, img_base64



    # 40. Percentage of population with health insurance, by type of insurance and by sex, (EICV7)
def EICV7_indicator_40_table(df):
    """
    Returns a combined table of health insurance coverage by sex with a section header:
    - First row: '% with health insurance' by sex and total
    - Second row: Section header 'Type of health insurance'
    - Following rows: insurance categories distribution (%)
    - Last row: Total (100%)
    """

    df = df.copy()
    sex_col = 's1q1'
    insurance_col = 'ind_01_pp_10a'
    insurance_cat_col = 'ind_01_pp_10'
    weight_col = 'weight'

    # Ensure weight is numeric
    df[weight_col] = pd.to_numeric(df[weight_col], errors='coerce')

    # Recode insurance Yes/No → 1/0
    df['has_insurance'] = np.where(df[insurance_col] == 'Yes', 1, 0)

    # -----------------------------
    # 1. Compute overall % with insurance by sex
    # -----------------------------
    male_pct = round(
        (df[df[sex_col] == 'Male']['has_insurance'] * df[df[sex_col] == 'Male'][weight_col]).sum()
        / df[df[sex_col] == 'Male'][weight_col].sum() * 100, 1
    )
    female_pct = round(
        (df[df[sex_col] == 'Female']['has_insurance'] * df[df[sex_col] == 'Female'][weight_col]).sum()
        / df[df[sex_col] == 'Female'][weight_col].sum() * 100, 1
    )
    total_pct = round(
        (df['has_insurance'] * df[weight_col]).sum() / df[weight_col].sum() * 100, 1
    )

    first_row = {
        insurance_cat_col: '% with health insurance',
        'Male': male_pct,
        'Female': female_pct,
        'Total (%)': total_pct
    }

    # -----------------------------
    # 2. Percent distribution by insurance category across sex
    # -----------------------------
    percent_table = pd.crosstab(
        df[insurance_cat_col],
        df[sex_col],
        values=df[weight_col],
        aggfunc='sum',
        normalize='columns'
    ) * 100
    percent_table = percent_table.reset_index().round(1)

    # Add Total (%) column (weighted by population)
    male_pop = df[df[sex_col] == 'Male'][weight_col].sum()
    female_pop = df[df[sex_col] == 'Female'][weight_col].sum()
    percent_table['Total (%)'] = 0
    for i, row in percent_table.iterrows():
        male_val = row.get('Male', 0)
        female_val = row.get('Female', 0)
        total_val = (male_val * male_pop + female_val * female_pop) / (male_pop + female_pop) if (male_pop + female_pop) > 0 else 0
        percent_table.at[i, 'Total (%)'] = round(total_val, 1)

    # -----------------------------
    # 3. Section header
    # -----------------------------
    section_header = pd.DataFrame({
        insurance_cat_col: ['Type of health insurance'],
        'Male': [''], 'Female': [''], 'Total (%)': ['']
    })

    # -----------------------------
    # 4. Total row at bottom
    # -----------------------------
    total_row = pd.DataFrame([{
        insurance_cat_col: 'Total',
        'Male': 100,
        'Female': 100,
        'Total (%)': 100
    }])

    # -----------------------------
    # 5. Combine all parts
    # -----------------------------
    combined_table = pd.concat([
        pd.DataFrame([first_row]),
        section_header,
        percent_table,
        total_row
    ], ignore_index=True)

    return combined_table




    # 41. Net and gross attendance rates in primary school by urban/rural, province, and consumption quintile, (EICV7)
def EICV7_indicator_41_table(df):
    """
    Computes Net Attendance Rate (NAR) and Gross Attendance Ratio (GAR) for primary school-aged children
    by district, with section headers and spanning headers.

    Returns a formatted DataFrame suitable for reporting.
    """
    df = df.copy()
    weight_col = 'weight'
    age_col = 's1q3y'
    attend_col = 's4aq6b'
    grade_col = 's4aq8a'
    sex_col = 's1q1'
    district_col = 'district'

    # --- Step 1: Define primary age and attendance ---
    df['primary_age'] = df[age_col].between(7, 12)

    primary_classes = ["P1","P2","P3","P4","P5","P6"]
    df['attended_primary'] = df[grade_col].astype(str).str.upper().isin(primary_classes)

    # Numerators & denominators
    df['num_NAR'] = df['primary_age'] & df['attended_primary']
    df['deno_NAR'] = df['primary_age']

    df['num_GAR'] = df['attended_primary'].astype(int)
    df['deno_GAR'] = df['primary_age']

    # --- Step 2: Weighted ratio ---
    def weighted_ratio(num, denom, weight):
        num_w = (num * weight).sum()
        den_w = (denom * weight).sum()
        return np.nan if den_w == 0 else 100 * num_w / den_w

    # --- Step 3: Compute NAR & GAR for any group ---
    def compute_group(df_sub, group_name, group_label):
        row = {'Category': group_label, 'Dimension': group_name}
        for sex in ['Male', 'Female']:
            row[f'NAR {sex}'] = weighted_ratio(
                df_sub[df_sub[sex_col] == sex]['num_NAR'],
                df_sub[df_sub[sex_col] == sex]['deno_NAR'],
                df_sub[df_sub[sex_col] == sex][weight_col]
            )
            row[f'GAR {sex}'] = weighted_ratio(
                df_sub[df_sub[sex_col] == sex]['num_GAR'],
                df_sub[df_sub[sex_col] == sex]['deno_GAR'],
                df_sub[df_sub[sex_col] == sex][weight_col]
            )
        row['NAR Total'] = weighted_ratio(df_sub['num_NAR'], df_sub['deno_NAR'], df_sub[weight_col])
        row['GAR Total'] = weighted_ratio(df_sub['num_GAR'], df_sub['deno_GAR'], df_sub[weight_col])
        return row

    results = []

    # --- Section 1: All Rwanda ---
    results.append(compute_group(df, 'All Rwanda', 'Total'))

    # --- Section 2: By District ---
    for district, sub in df.groupby(district_col, observed=True):
        results.append(compute_group(sub, 'District', district))

    # --- Step 4: Build DataFrame ---
    final_table = pd.DataFrame(results)

    # --- Step 5: Insert blank rows for section headers ---
    sections = ['All Rwanda', 'District']
    table_parts = []
    for section in sections:
        sub = final_table[final_table['Dimension'] == section].copy()
        # Insert blank row for section title
        title_row = pd.DataFrame([{c: '' for c in final_table.columns}])
        title_row['Category'] = section
        table_parts.append(title_row)
        table_parts.append(sub)

    final_table = pd.concat(table_parts, ignore_index=True)

    # --- Step 6: Reorder columns with spanning headers ---
    sex_order = ['Male', 'Female']
    cols = ['Dimension', 'Category'] + [f'NAR {s}' for s in sex_order] + ['NAR Total'] + \
           [f'GAR {s}' for s in sex_order] + ['GAR Total']
    final_table = final_table[cols]

    return final_table




    # 42. Distribution of population aged 3 and above by level of education attended by area of residence and sex (EICV7)
def EICV7_indicator_42_table(df):
        """
        Generate a weighted education distribution table by sex and area
        using default settings: age_min=3, weight_col='weight'.
        
        Parameters:
        - df : pandas DataFrame
            The EICV dataset with columns: s1q3y (age), s1q1 (sex), s4aq1, s4aq2, ur, weight.
            
        Returns:
        - table : pandas DataFrame
            Weighted percentage table of education by sex and area (Rwanda, Urban, Rural).
        """
        
        # Filter by age >= 3
        df = df[df["s1q3y"] >= 3].copy()

        # Construct education_attended
        df["education_attended"] = None
        df.loc[df["s4aq1"] == "No", "education_attended"] = "No Education"
        df.loc[df["s4aq1"] == "Yes", "education_attended"] = df["s4aq2"]
        df = df[~df["education_attended"].isin(["INGOBOKA /Vocational training"])]
        
        # Standardize categories
        edu_order = [
            "No Education", "ECD", "Nursery", "Primary",
            "Lower secondary", "Upper secondary", "University"
        ]
        df["education_attended"] = df["education_attended"].replace({"Tertiary": "University"})
        df["education_attended"] = pd.Categorical(df["education_attended"], categories=edu_order, ordered=True)
        
        # Sex and area
        df["sex"] = df["s1q1"]
        df["area"] = df["ur"]  # Urban/Rural
        
        # Apply default weights
        df["weight"] = df["weight"]

        # Weighted percent function
        def weighted_percent(subdf):
            w = subdf["weight"].sum()
            if w == 0:
                return pd.Series([0]*len(edu_order), index=edu_order)
            return (
                subdf.groupby("education_attended")["weight"].sum()
                .reindex(edu_order, fill_value=0) / w * 100
            )

        # Build table
        table = pd.DataFrame(index=edu_order)
        for area in ["Rwanda", "Urban", "Rural"]:
            subset = df if area == "Rwanda" else df[df["area"] == area]

            male = weighted_percent(subset[subset["sex"] == "Male"])
            female = weighted_percent(subset[subset["sex"] == "Female"])
            total = weighted_percent(subset)

            table[(area, "Male")] = male
            table[(area, "Female")] = female
            table[(area, "Total")] = total

        # Round, format, and add total row
        table = table.round(1).fillna(0).astype(str).replace(r'\.0$', '', regex=True)
        table.loc["Total"] = '100'
        table.columns = pd.MultiIndex.from_tuples(table.columns)
        table.columns.names = [None, None]
        table.index.name = "Level of Education"
        
        return table.reset_index()

    # 43. Net and Gross Attendance Rate in secondary school, by District, (EICV7)
def EICV7_indicator_43_table(df):
    age_col='s1q3y'
    attend_col='s4aq6b'
    grade_col='s4aq8a'
    sex_col='s1q1'
    district_col='district'
    weight_col='weight'

    # Primary age group 7–12
    df['primary_age'] = df[age_col].between(7, 12)

    # Attended school
    df['attended'] = df[attend_col].eq(1)

    # Attended primary (P1–P6)
    primary_classes = {'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 1, 2, 3, 4, 5, 6}
    df['attended_primary'] = df[grade_col].isin(primary_classes)

    # NAR
    df['nar_num'] = df['primary_age'] & df['attended_primary']
    df['nar_denom'] = df['primary_age']

    # GAR
    df['gar_num'] = df['attended_primary']
    df['gar_denom'] = df['primary_age']

    def weighted_ratio(num, denom, weights):
        if denom.sum() == 0:
            return np.nan
        return 100 * np.sum(num * weights) / np.sum(denom * weights)

    results = []

    # 1. All Rwanda
    row_total = {}
    for sex, sub in df.groupby(sex_col, observed=True):
        row_total[f'NAR {sex}'] = weighted_ratio(sub['nar_num'], sub['nar_denom'], sub[weight_col])
        row_total[f'GAR {sex}'] = weighted_ratio(sub['gar_num'], sub['gar_denom'], sub[weight_col])
    row_total['NAR Total'] = weighted_ratio(df['nar_num'], df['nar_denom'], df[weight_col])
    row_total['GAR Total'] = weighted_ratio(df['gar_num'], df['gar_denom'], df[weight_col])
    row_total['EICV7'] = 'All Rwanda'
    results.append(row_total)

    # 2. District header (empty row)
    district_header = {'EICV7': 'District'}
    results.append(district_header)

    # 3. By district
    for district, sub in df.groupby(district_col, observed=True):
        row = {'EICV7': district}
        for sex, sub2 in sub.groupby(sex_col, observed=True):
            row[f'NAR {sex}'] = weighted_ratio(sub2['nar_num'], sub2['nar_denom'], sub2[weight_col])
            row[f'GAR {sex}'] = weighted_ratio(sub2['gar_num'], sub2['gar_denom'], sub2[weight_col])
        row['NAR Total'] = weighted_ratio(sub['nar_num'], sub['nar_denom'], sub[weight_col])
        row['GAR Total'] = weighted_ratio(sub['gar_num'], sub['gar_denom'], sub[weight_col])
        results.append(row)

    final_table = pd.DataFrame(results)

    # Round all numeric columns to 2 decimal places
    numeric_cols = [c for c in final_table.columns if c != 'EICV7']
    final_table[numeric_cols] = final_table[numeric_cols].round(2)

    # Replace NaN with empty string
    final_table = final_table.fillna('')

    # Reorder columns
    sex_order = sorted([c.split(' ')[1] for c in final_table.columns if 'NAR' in c and 'Total' not in c])
    cols = ['EICV7'] + [f'NAR {s}' for s in sex_order] + ['NAR Total'] + \
           [f'GAR {s}' for s in sex_order] + ['GAR Total']
    final_table = final_table[cols]

    return final_table



    # 44. Ownership of household ICT tools by sex of household head (EICV7)
# def EICV7_indicator_44_table(df):

# 45. Literacy rate (%) of population aged 15 and above, according to urban/rural, province, consumption quintile and sex, (EICV7)
def EICV7_indicator_45_table(df):
    """
    Reproduce EICV Table 7.5:
    Literacy rate (%) and population size (000s) for age 15–24 and 15+,
    disaggregated by All Rwanda, Area of residence, Province, and Quintile.
    """

    df = df.copy()
    age_col="s1q3y"
    sex_col="s1q1"
    weight_col="weight"
    literacy_cols=("s4bq4", "s4bq5")
    area_col="ur"
    province_col="province"
    quintile_col="quintile"

    # Step 1 — Create literacy indicator
    df["literacy"] = df[list(literacy_cols)].astype(str).apply(
        lambda row: any(v.strip().lower() == "yes" for v in row if pd.notna(v)),
        axis=1
    ).astype(int)

    # Step 2 — Keep only population aged 15+
    df = df[df[age_col] >= 15]

    # Step 3 — Map sex codes to labels
    if pd.api.types.is_numeric_dtype(df[sex_col]):
        sex_map = {1: "Male", 2: "Female"}
        df["sex_label"] = df[sex_col].map(sex_map)
    else:
        df["sex_label"] = df[sex_col]

    # Step 4 — Weighted mean helper
    def wmean(x, value, weight):
        mask = x[value].notna() & x[weight].notna()
        if mask.sum() == 0:
            return np.nan
        return np.sum(x.loc[mask, value] * x.loc[mask, weight]) / np.sum(x.loc[mask, weight])

    # Step 5 — Compute literacy rates and population for a group
    def compute_for_group(sub_df, age_filter):
        temp = sub_df.query(age_filter).copy()
        results = []

        categories = {
            "All Rwanda": None,
            "Area of residence": area_col,
            "Province": province_col,
            "Quintile": quintile_col
        }

        for cat_name, cat_col in categories.items():
            if cat_col is None:
                grouped = [("All Rwanda", temp)]
            else:
                grouped = temp.groupby(cat_col)

            for gname, gdf in grouped:
                row = {"Group": gname if cat_col else "All Rwanda", "Category": cat_name}

                # Male and Female literacy rates
                for sex_name in ["Male", "Female"]:
                    sdf = gdf[gdf["sex_label"] == sex_name]
                    literacy_rate = wmean(sdf, "literacy", weight_col) * 100
                    pop_thousands = sdf[weight_col].sum() / 1000
                    row[f"LitRate_{sex_name}"] = round(literacy_rate, 1) if not np.isnan(literacy_rate) else np.nan
                    row[f"Pop_{sex_name}"] = round(pop_thousands) if not np.isnan(pop_thousands) else 0

                # Total (both sexes)
                literacy_rate_total = wmean(gdf, "literacy", weight_col) * 100
                pop_total = gdf[weight_col].sum() / 1000
                row["LitRate_Total"] = round(literacy_rate_total, 1) if not np.isnan(literacy_rate_total) else np.nan
                row["Pop_Total"] = round(pop_total) if not np.isnan(pop_total) else 0

                results.append(row)

        return pd.DataFrame(results)

    # Step 6 — Compute for age groups
    df_15_24 = compute_for_group(df, f"{age_col} >= 15 and {age_col} <= 24")
    df_15plus = compute_for_group(df, f"{age_col} >= 15")

    # Step 7 — Merge
    merged = df_15_24.merge(df_15plus, on=["Group", "Category"], suffixes=("_15_24", "_15plus"))

    # Step 8 — Organize columns
    final = merged[[
    "Category", "Group",
    "LitRate_Male_15_24", "LitRate_Female_15_24", "LitRate_Total_15_24", "Pop_Total_15_24",
    "LitRate_Male_15plus", "LitRate_Female_15plus", "LitRate_Total_15plus", "Pop_Total_15plus"
]]

# Rename columns
    final.rename(columns={
    "LitRate_Male_15_24": "Male (15-24) %",
    "LitRate_Female_15_24": "Female (15-24) %",
    "LitRate_Total_15_24": "Total (15-24) %",
    "Pop_Total_15_24": "Population (15-24) (000s)",
    "LitRate_Male_15plus": "Male (15+)",
    "LitRate_Female_15plus": "Female (15+)",
    "LitRate_Total_15plus": "Total (15+) %",
    "Pop_Total_15plus": "Population (15+) (000s)"
}, inplace=True)


    # Select only wanted columns
    results = final[[
    "Group",
    "Male (15-24) %",
    "Female (15-24) %",
    "Total (15-24) %",
    "Population (15-24) (000s)",
    "Male (15+)",
    "Female (15+)",
    "Total (15+) %",
    "Population (15+) (000s)"
]]

    return results





    # 46. Computer literacy rate (%) of population aged 15 and above, according to urban/rural, province, consumption quintile and sex, (EICV7)
def EICV7_indicator_46_table(df):
    """
    Reproduce EICV Table 7.6:
    Computer literacy rate (%) and population size (000s) for ages 15–24 and 15+,
    disaggregated by All Rwanda, Area of residence, Province, Quintile.
    """

    df = df.copy()
    age_col="s1q3y"
    sex_col="s1q1"
    weight_col="weight"
    area_col="ur"
    province_col="province"
    quintile_col="quintile"
    literacy_cols=("s4bq4", "s4bq5")
    comp_col="s4bq13b"
    df = df[df[age_col] >= 15]  # Keep only age 15+

    # Literacy indicator
    df["literacy"] = df[list(literacy_cols)].astype(str).apply(
        lambda row: any(v.strip().lower() == "yes" for v in row), axis=1
    ).astype(int)

    # Computer literacy indicator
    df["comp_literacy"] = (df[comp_col].astype(str).str.strip().str.lower() == "yes").astype(int)

    # Map sex labels correctly
    sex_map = {1: "Male", 2: "Female"}
    if pd.api.types.is_numeric_dtype(df[sex_col]):
        df["sex_label"] = df[sex_col].map(sex_map)
    else:
        df["sex_label"] = df[sex_col].astype(str).str.strip()

    # Helper weighted mean
    def wmean(x, value):
        mask = x[value].notna() & x[weight_col].notna()
        if mask.sum() == 0:
            return np.nan
        return np.sum(x.loc[mask, value] * x.loc[mask, weight_col]) / np.sum(x.loc[mask, weight_col])

    # Compute for a given age group
    def compute_for_age(sub_df, age_filter):
        temp = sub_df.query(age_filter).copy()
        results = []

        categories = {
            "All Rwanda": None,
            "Area of residence": area_col,
            "Province": province_col,
            "Quintile": quintile_col
        }

        for cat_name, cat_col in categories.items():
            if cat_col is None:
                grouped = [("All Rwanda", temp)]
            else:
                grouped = temp.groupby(cat_col, dropna=False)

            for gname, gdf in grouped:
                row = {"Group": gname if cat_col else "All Rwanda", "Category": cat_name}

                # Male / Female
                for sex_name in ["Male", "Female"]:
                    sdf = gdf[gdf["sex_label"] == sex_name]
                    comp_rate = wmean(sdf, "comp_literacy") * 100
                    pop_thousands = sdf[weight_col].sum() / 1000
                    row[f"CompRate_{sex_name}"] = round(comp_rate, 1)
                    row[f"Pop_{sex_name}"] = round(pop_thousands)

                # Total (both sexes)
                comp_rate_total = wmean(gdf, "comp_literacy") * 100
                pop_total = gdf[weight_col].sum() / 1000
                row["CompRate_Total"] = round(comp_rate_total, 1)
                row["Pop_Total"] = round(pop_total)

                results.append(row)

        return pd.DataFrame(results)

    # Compute for both age groups
    df_15_24 = compute_for_age(df, f"{age_col} >= 15 and {age_col} <= 24")
    df_15plus = compute_for_age(df, f"{age_col} >= 15")

    # Merge
    merged = df_15_24.merge(df_15plus,
                             on=["Group", "Category"],
                             suffixes=("_15_24", "_15plus"))

    # Reorder + rename columns
    final = merged.rename(columns={
        "CompRate_Male_15_24": "Male (15-24) %",
        "CompRate_Female_15_24": "Female (15-24) %",
        "CompRate_Total_15_24": "Total (15-24) %",
        "Pop_Total_15_24": "Population (15-24) (000s)",
        "CompRate_Male_15plus": "Male (15+) %",
        "CompRate_Female_15plus": "Female (15+) %",
        "CompRate_Total_15plus": "Total (15+) %",
        "Pop_Total_15plus": "Population (15+) (000s)"
    })[[  # Final column order
        "Group",
        "Male (15-24) %", "Female (15-24) %", "Total (15-24) %",
        "Population (15-24) (000s)",
        "Male (15+) %", "Female (15+) %", "Total (15+) %",
        "Population (15+) (000s)"
    ]]

    return final

#=========================================== End =====================================================================================


# ESTABLISHMENT CENSUS INDICATORS-------------------------------------------------------------------------------
#=========================================== Start =====================================================================================
# 2. Distribution of enterprises by size and by sex of manager
def est_census_indicator_2_table(df):
    """
    Generates a DataFrame showing the distribution of enterprises 
    by size and sex of manager, including percentages.
    """

    # Clean and recode manager's sex (q4_2)
    df['q4_2'] = df['q4_2'].astype(str).replace({
        'nan': 'Not stated', 
        'NaN': 'Not stated',
        '1-Male': 'Male',
        '2-Female': 'Female'
    })
    df['q4_2'] = df['q4_2'].where(df['q4_2'].isin(['Male', 'Female']), 'Not stated')

    # Ensure 'size2' is categorical
    df['size2'] = df['size2'].astype('category')

    # Create cross-tab with totals
    ct = pd.crosstab(df['size2'], df['q4_2'], margins=True, margins_name='Total')
    ct.index.name = "Enterprise Size"
    ct.columns.name = None

    # Add % by row (gender % within size)
    ct_percent = ct.div(ct["Total"], axis=0).multiply(100).round(1)
    for col in ['Male', 'Female', 'Not stated']:
        if col not in ct.columns:
            ct[col] = 0
            ct_percent[col] = 0.0
        ct[f"{col} (%)"] = ct_percent[col]

    # Add overall size contribution
    overall_total = ct.loc['Total', 'Total']
    ct["Size Contribution (%)"] = (ct["Total"] / overall_total * 100).round(1)

    # Return as a clean DataFrame
    return ct.reset_index()



    # 3. Distribution of establishments (Number and %) by economic activity by sex of the manager

def est_census_indicator_3_table(df, activity_col='q6_1', gender_col='q4_2'):
    # Ensure categorical
    df[activity_col] = df[activity_col].astype('category')
    df[gender_col] = df[gender_col].astype('category')

    # Cross-tabulation with margins (totals)
    cross_table = pd.crosstab(df[activity_col], df[gender_col], margins=True, margins_name='Total')

    # Remove column name (e.g., "q4_2") from table header
    cross_table.columns.name = None

    # Calculate percentage by gender
    cross_table['Male (%)'] = round((cross_table.get('Male', 0) / cross_table['Total']) * 100, 1)
    cross_table['Female (%)'] = round((cross_table.get('Female', 0) / cross_table['Total']) * 100, 1)
    cross_table['Not stated (%)'] = round((cross_table.get('Not stated', 0) / cross_table['Total']) * 100, 1)

    # Economic contribution (row total as percent of grand total)
    grand_total = cross_table.loc['Total', 'Total']
    cross_table['Economic Contribution (%)'] = round((cross_table['Total'] / grand_total) * 100, 1)

    # Reset index for plotting and rename
    cross_table = cross_table.reset_index().rename(columns={activity_col: 'Economic Activity'})

    return cross_table



    # 5. Distribution of Establishment in Private and mixed sector by Legal status by sex of the manager

def est_census_indicator_5_table(df, legal_col='q10', gender_col='q4_2'):
    """
    Generates a table showing the distribution of enterprises by legal status
    and manager's gender, with percentages and economic contribution.
    """
    # Clean gender column
    df = df.copy()
    df[gender_col] = df[gender_col].fillna('Not stated').astype(str)
    df[gender_col] = df[gender_col].replace({'1': 'Male', '2': 'Female'})
    df[gender_col] = pd.Categorical(df[gender_col], categories=['Male', 'Female', 'Not stated'])

    # Ensure legal status is categorical
    df[legal_col] = df[legal_col].astype('category')

    # Create cross-tab
    table = pd.crosstab(df[legal_col], df[gender_col], margins=True, margins_name='Total')
    table.columns.name = None  # Remove column header name

    # Add percentages
    for col in ['Male', 'Female', 'Not stated']:
        table[f"{col} (%)"] = round((table.get(col, 0) / table['Total']) * 100, 1)

    # Add economic contribution column
    grand_total = table.loc['Total', 'Total']
    table['Economic Contribution (%)'] = round((table['Total'] / grand_total) * 100, 1)

    # Reset index and rename
    table = table.reset_index().rename(columns={legal_col: 'Legal Status'})
    return table

def est_census_indicator_5_figure(df_raw, legal_col='q10', gender_col='q4_2'):
    """
    Generates a static grouped bar chart showing distribution of enterprises
    by legal status and manager's gender.

    Accepts the raw DataFrame and handles preprocessing internally.

    Returns:
        fig: matplotlib Figure
        img_base64: base64-encoded PNG image
    """
    # === STEP 1: Generate table (same logic from your table function) ===
    df = df_raw.copy()
    df[gender_col] = df[gender_col].fillna('Not stated').astype(str)
    df[gender_col] = df[gender_col].replace({'1': 'Male', '2': 'Female'})
    df[gender_col] = pd.Categorical(df[gender_col], categories=['Male', 'Female', 'Not stated'])

    df[legal_col] = df[legal_col].astype('category')

    table = pd.crosstab(df[legal_col], df[gender_col], margins=True, margins_name='Total')
    table.columns.name = None

    for col in ['Male', 'Female', 'Not stated']:
        table[f"{col} (%)"] = round((table.get(col, 0) / table['Total']) * 100, 1)

    grand_total = table.loc['Total', 'Total']
    table['Economic Contribution (%)'] = round((table['Total'] / grand_total) * 100, 1)

    table = table.reset_index().rename(columns={legal_col: 'Legal Status'})

    # === STEP 2: Plotting ===
    df_plot = table[table['Legal Status'] != 'Total'].copy()

    df_long = df_plot.melt(
        id_vars='Legal Status',
        value_vars=['Male (%)', 'Female (%)'],
        var_name='Gender',
        value_name='Percentage'
    )
    df_long['Gender'] = df_long['Gender'].str.replace(' (%)', '')

    # Plot
    import seaborn as sns
    import matplotlib.pyplot as plt
    import io, base64

    sns.set_theme(style="whitegrid")
    palette = {'Male': '#2D51A1', 'Female': '#33A7DF'}

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.barplot(x='Legal Status', y='Percentage', hue='Gender',
                data=df_long, palette=palette, edgecolor="black", ax=ax)

    for p in ax.patches:
        if p.get_height() > 0:
            ax.annotate(f"{p.get_height():.1f}%", 
                        (p.get_x() + p.get_width() / 2., p.get_height()), 
                        ha='center', va='bottom',
                        fontsize=11, fontweight='bold', color='black')

    plt.title("Distribution of Enterprises by Legal Status and Manager's Gender", fontsize=14, fontweight='bold')
    plt.xlabel("Legal Status", fontsize=12)
    plt.ylabel("Percentage (%)", fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.legend(title="Gender")

    # Encode to base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close(fig)

    return fig, img_base64





    # 7. Distribution of establishments’ workers by district and by sex

def est_census_indicator_7_table(df):
    """
    Generates a table of worker distribution by district and sex of workers,
    including province totals and percentage contributions.
    
    Parameters:
        df (pd.DataFrame): DataFrame with 'q1_1' (province), 'q1_2' (district),
                           'Male_worker', and 'Female_worker'.
    
    Returns:
        pd.DataFrame: Formatted table with counts and percentages.
    """
    df = df.copy()

    # Define province label order
    province_order = ["1-Kigali", "2-South", "3-West", "4-North", "5-East"]
    df['q1_1'] = pd.Categorical(df['q1_1'], categories=province_order, ordered=True)

    # Convert to category
    df['q1_1'] = df['q1_1'].astype('category')
    df['q1_2'] = df['q1_2'].astype('category')

    # Ensure numeric
    df['Female_worker'] = pd.to_numeric(df['Female_worker'], errors='coerce')
    df['Male_worker'] = pd.to_numeric(df['Male_worker'], errors='coerce')

    # Grand totals
    total_female = df['Female_worker'].sum(skipna=True)
    total_male = df['Male_worker'].sum(skipna=True)
    total_both = total_female + total_male

    # Group by province and district
    district_table = df.groupby(['q1_1', 'q1_2'], observed=True).agg(
        Female_count=('Female_worker', 'sum'),
        Male_count=('Male_worker', 'sum')
    ).reset_index()

    district_table['Total_count'] = district_table['Female_count'] + district_table['Male_count']
    district_table['Female_percentage'] = round(district_table['Female_count'] / total_female * 100, 1)
    district_table['Male_percentage'] = round(district_table['Male_count'] / total_male * 100, 1)
    district_table['Both_percentage'] = round(district_table['Total_count'] / total_both * 100, 1)

    # Province-level totals
    province_totals = district_table.groupby('q1_1', observed=True).agg(
        Female_count=('Female_count', 'sum'),
        Male_count=('Male_count', 'sum'),
        Total_count=('Total_count', 'sum')
    ).reset_index()

    province_totals['Female_percentage'] = round(province_totals['Female_count'] / total_female * 100, 1)
    province_totals['Male_percentage'] = round(province_totals['Male_count'] / total_male * 100, 1)
    province_totals['Both_percentage'] = round(province_totals['Total_count'] / total_both * 100, 1)

    province_totals['q1_2'] = province_totals['q1_1']  # Assign province name as "district" for grouping

    # Combine
    combined = pd.concat([district_table, province_totals], ignore_index=True)
    combined['is_total_row'] = (combined['q1_1'] == combined['q1_2'])
    combined = combined.sort_values(by=['q1_1', 'is_total_row', 'q1_2'], ascending=[True, False, True])

    # Rename and reorder
    final_table = combined[['q1_2', 'Total_count', 'Male_count', 'Female_count',
                            'Both_percentage', 'Male_percentage', 'Female_percentage']].rename(columns={
        'q1_2': 'District/Province',
        'Total_count': 'Total',
        'Male_count': 'Male',
        'Female_count': 'Female',
        'Both_percentage': 'Total %',
        'Male_percentage': 'Male %',
        'Female_percentage': 'Female %'
    })

    # Clean district/province names
    final_table['District/Province'] = final_table['District/Province'].str.replace(r'^\d+\s*-\s*', '', regex=True).str.strip()

    return final_table



    # 8. Distribution of workers by district and sex

def est_census_indicator_8_table(data):
    """
    Generates Table 8 showing total workers by district, male and female counts,
    and their respective percentages within each district.
    """

    # Convert relevant columns to category
    data['q1_1'] = data['q1_1'].astype('category')
    data['q1_2'] = data['q1_2'].astype('category')

    # Recode province levels (optional)
    province_order = ["1-Kigali", "2-South", "3-West", "4-North", "5-East"]
    data['q1_1'] = pd.Categorical(data['q1_1'], categories=province_order, ordered=True)

    # Convert worker columns to numeric
    data['Female_worker'] = pd.to_numeric(data['Female_worker'], errors='coerce')
    data['Male_worker'] = pd.to_numeric(data['Male_worker'], errors='coerce')

    # Group by Province and District
    district_table = data.groupby(['q1_1', 'q1_2'], observed=True).agg(
        Female=('Female_worker', 'sum'),
        Male=('Male_worker', 'sum')
    ).reset_index()

    # Total per district
    district_table['Total'] = district_table['Female'] + district_table['Male']

    # Percentages by district
    district_table['Female %'] = round(district_table['Female'] / district_table['Total'] * 100, 1)
    district_table['Male %'] = round(district_table['Male'] / district_table['Total'] * 100, 1)
    district_table['Total %'] = 100.0  # Always 100% per district

    # Clean up district names
    district_table['q1_2'] = district_table['q1_2'].str.replace(r'^\d+\s*-\s*', '', regex=True).str.strip()

    # Rename columns for output
    district_table = district_table.rename(columns={
        'q1_2': 'District'
    })

    # Final formatting
    final_table = district_table[['District', 'Total', 'Male', 'Female', 'Total %', 'Male %', 'Female %']]

    return final_table



    # 9. Distribution of workers by economic activities and by sex

def est_census_indicator_9_table(data):
    """
    Generate Table 9 showing the distribution of workers by economic activities and by sex,
    with formatted borders and bold styling.
    """

    # Convert activity to categorical
    data['q6_1'] = data['q6_1'].astype('category')
    
    # Convert worker columns to numeric
    data['Female_worker'] = pd.to_numeric(data['Female_worker'], errors='coerce')
    data['Male_worker'] = pd.to_numeric(data['Male_worker'], errors='coerce')
    
    # Calculate totals
    total_female = data['Female_worker'].sum(skipna=True)
    total_male = data['Male_worker'].sum(skipna=True)
    total_both = total_female + total_male
    
    # Group by economic activity
    economic_table = data.groupby('q6_1', observed=True).agg(
        Female=('Female_worker', 'sum'),
        Male=('Male_worker', 'sum')
    ).reset_index()
    
    # Add total & percentages
    economic_table['Total'] = economic_table['Female'] + economic_table['Male']
    economic_table['Female %'] = round((economic_table['Female'] / total_female) * 100, 1)
    economic_table['Male %'] = round((economic_table['Male'] / total_male) * 100, 1)
    economic_table['Total %'] = round((economic_table['Total'] / total_both) * 100, 1)
    
    # Convert to string
    economic_table['q6_1'] = economic_table['q6_1'].astype(str)
    
    # Add grand total row only
    grand_total_row = pd.DataFrame({
        'q6_1': ['Total'],
        'Female': [total_female],
        'Male': [total_male],
        'Total': [total_both],
        'Female %': [100.0],
        'Male %': [100.0],
        'Total %': [100.0]
    })

    # Combine
    final_table = pd.concat([economic_table, grand_total_row], ignore_index=True)
    final_table = final_table.rename(columns={'q6_1': 'Economic Activity'})

    return final_table



    # 10. Distribution of workers (counts and percentages) by sex and by economic activities

def est_census_indicator_10_table(data):
    """
    Generate Table 10: Distribution of workers (counts and percentages) by sex and by economic activities.
    Percentages are row-based (within each activity).
    """
    # Convert data types
    data['q6_1'] = data['q6_1'].astype('category')
    data['Female_worker'] = pd.to_numeric(data['Female_worker'], errors='coerce')
    data['Male_worker'] = pd.to_numeric(data['Male_worker'], errors='coerce')

    # Group by economic activity
    table = data.groupby('q6_1', observed=True).agg(
        Female=('Female_worker', 'sum'),
        Male=('Male_worker', 'sum')
    ).reset_index()

    # Calculate totals per row and row-based percentages
    table['Total'] = table['Female'] + table['Male']
    table['Female %'] = round((table['Female'] / table['Total']) * 100, 1)
    table['Male %'] = round((table['Male'] / table['Total']) * 100, 1)

    # Grand total row (counts only, percentages blank)
    total_female = table['Female'].sum()
    total_male = table['Male'].sum()
    total_all = table['Total'].sum()

    total_row = pd.DataFrame({
        'q6_1': ['Total'],
        'Female': [total_female],
        'Male': [total_male],
        'Total': [total_all],
        'Female %': [None],
        'Male %': [None]
    })

    # Combine all
    final_table = pd.concat([table, total_row], ignore_index=True)
    final_table = final_table.rename(columns={'q6_1': 'Economic Activity'})

    return final_table



    # 11. Number of Employees by sex and by institutional sector

def est_census_indicator_11_table(data):
    """
    Generate Table 11: Number of employees by sex and by institutional sector,
    including counts and percentages relative to total female, male, and overall.
    """

    # Convert institutional sector column to string (similar to R factor with labels)
    data['q7'] = data['q7'].astype(str)

    # Ensure numeric columns
    data['Female_worker'] = pd.to_numeric(data['Female_worker'], errors='coerce')
    data['Male_worker'] = pd.to_numeric(data['Male_worker'], errors='coerce')

    # Calculate totals
    total_female = data['Female_worker'].sum(skipna=True)
    total_male = data['Male_worker'].sum(skipna=True)
    total_both = total_female + total_male

    # Group by institutional sector and sum counts
    institutional_table = (
        data.groupby('q7', observed=True)
        .agg(
            Female_count=('Female_worker', 'sum'),
            Male_count=('Male_worker', 'sum')
        )
        .reset_index()
    )

    # Calculate totals per row and percentages relative to grand totals
    institutional_table['Total_count'] = institutional_table['Female_count'] + institutional_table['Male_count']
    institutional_table['Female_percentage'] = round((institutional_table['Female_count'] / total_female) * 100, 1)
    institutional_table['Male_percentage'] = round((institutional_table['Male_count'] / total_male) * 100, 1)
    institutional_table['Total_percentage'] = round((institutional_table['Total_count'] / total_both) * 100, 1)

    # Add the grand total row
    grand_total_row = pd.DataFrame({
        'q7': ['Total'],
        'Female_count': [total_female],
        'Male_count': [total_male],
        'Total_count': [total_both],
        'Female_percentage': [100.0],
        'Male_percentage': [100.0],
        'Total_percentage': [100.0]
    })

    # Combine
    final_table = pd.concat([institutional_table, grand_total_row], ignore_index=True)

    # Rename columns for better presentation
    final_table = final_table.rename(columns={
        'q7': 'Institutional Sector',
        'Female_count': 'Female',
        'Male_count': 'Male',
        'Total_count': 'Total',
        'Female_percentage': 'Female (%)',
        'Male_percentage': 'Male (%)',
        'Total_percentage': 'Total (%)'
    })

    return final_table



    # 12. Number of Employees by Establishment’s year of starting operation and by sex

def est_census_indicator_12_table(data):
    """
    Generate Table 12: Distribution of workers by starting year of operation,
    with counts and percentages relative to grand totals,
    including only the grand total row (no column totals).
    """

    # Convert start_y to string
    data['start_y'] = data['start_y'].astype(str)

    # Ensure numeric columns
    data['Female_worker'] = pd.to_numeric(data['Female_worker'], errors='coerce')
    data['Male_worker'] = pd.to_numeric(data['Male_worker'], errors='coerce')

    # Calculate total counts for grand totals
    total_female = data['Female_worker'].sum(skipna=True)
    total_male = data['Male_worker'].sum(skipna=True)
    total_both = total_female + total_male

    # Group by starting year and aggregate counts
    start_year_table = (
        data.groupby('start_y', observed=True)
        .agg(
            Female_count=('Female_worker', 'sum'),
            Male_count=('Male_worker', 'sum')
        )
        .reset_index()
    )

    # Calculate total counts per row and percentages relative to grand totals
    start_year_table['Total_count'] = start_year_table['Female_count'] + start_year_table['Male_count']
    start_year_table['Female_percentage'] = round((start_year_table['Female_count'] / total_female) * 100, 1)
    start_year_table['Male_percentage'] = round((start_year_table['Male_count'] / total_male) * 100, 1)
    start_year_table['Both_percentage'] = round((start_year_table['Total_count'] / total_both) * 100, 1)

    # Add grand total row
    grand_total_row = pd.DataFrame({
        'start_y': ['Total'],
        'Female_count': [total_female],
        'Male_count': [total_male],
        'Total_count': [total_both],
        'Female_percentage': [100.0],
        'Male_percentage': [100.0],
        'Both_percentage': [100.0]
    })

    # Append grand total row
    start_year_table = pd.concat([start_year_table, grand_total_row], ignore_index=True)

    # Rename columns for presentation
    final_table = start_year_table.rename(columns={
        'start_y': 'Starting Year Operation',
        'Female_count': 'Female',
        'Male_count': 'Male',
        'Total_count': 'Total',
        'Female_percentage': 'Female %',
        'Male_percentage': 'Male %',
        'Both_percentage': 'Total %'
    })

    return final_table
#=========================================== End =====================================================================================