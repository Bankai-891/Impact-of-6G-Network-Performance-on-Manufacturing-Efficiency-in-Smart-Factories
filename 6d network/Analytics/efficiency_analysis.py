
from dataprocessing import df ,pd
# Network vs Efficiency Analysis
# Compare Efficiency_Status across network quality bands
# Define network quality bands
def network_quality(row):
    if row['Network_Latency_ms'] <= 5 and row['Packet_Loss_%'] <= 0.5:
        return 'High'
    elif row['Network_Latency_ms'] <= 15 and row['Packet_Loss_%'] <= 2:
        return 'Medium'
    else:
        return 'Low'

# Apply classification
df['Network_Quality'] = df.apply(network_quality, axis=1)

print("--"*25,"Network Quality Classification" ,"--"*25)
# # Compare efficiency status across network quality
efficiency_comparison = pd.crosstab(df['Network_Quality'],df['Efficiency_Status'] , margins=True, margins_name="Total")
print(efficiency_comparison)


print("--"*25,"Network Sensitivity Analysis" ,"--"*25)
def analyze_latency_efficiency(df):
    
    # Group network latency into ranges
    df['Latency_Range'] = pd.cut(
        df['Network_Latency_ms'],
        bins=[0, 5, 10, 15, 20, float('inf')],
        labels=['0-5 ms', '5-10 ms', '10-15 ms',
                '15-20 ms', 'Above 20 ms']
    )

    # Analyze efficiency metrics
    result = df.groupby(
        'Latency_Range',
        observed=False
    ).agg(
        Total_Records=('Machine_ID', 'count'),
        Avg_Production_Speed=('Production_Speed_units_per_hr', 'mean'),
        Avg_Error_Rate=('Error_Rate_%', 'mean'),
        Avg_Defect_Rate=('Quality_Control_Defect_Rate_%', 'mean')
    ).round(2)

    print("--"*25,"LATENCY VS MANUFACTURING EFFICIENCY" ,"--"*25)
    print(result)

    # Efficiency status percentage
    if 'Efficiency_Status' in df.columns:

        efficiency_status = pd.crosstab(
            df['Latency_Range'],
            df['Efficiency_Status'],
            normalize='index'
        ).mul(100).round(2)

        print("--"*25,"EFFICIENCY STATUS DISTRIBUTION (%)" ,"--"*25)
        print(efficiency_status)

    return result
latency_analysis = analyze_latency_efficiency(df)


print("  "*25,"Network Sensitivity Analysis" ,"  "*25)
def identify_sensitivity_zones(df):
    
    # Divide latency into ranges
    df['Latency_Range'] = pd.cut(
        df['Network_Latency_ms'],
        bins=[0, 5, 10, 15, 20, float('inf')],
        labels=['0-5 ms', '5-10 ms', '10-15 ms',
                '15-20 ms', 'Above 20 ms'],
        include_lowest=True
    )

    # Calculate performance metrics
    analysis = df.groupby(
        'Latency_Range',
        observed=False
    ).agg(
        Avg_Production_Speed=('Production_Speed_units_per_hr', 'mean'),
        Avg_Error_Rate=('Error_Rate_%', 'mean'),
        Avg_Defect_Rate=('Quality_Control_Defect_Rate_%', 'mean')
    ).round(2)

    # Calculate percentage change in production speed
    analysis['Speed_Change_%'] = (
        analysis['Avg_Production_Speed'].pct_change() * 100
    ).round(2)

    # Identify sensitivity zones
    analysis['Performance_Zone'] = analysis['Speed_Change_%'].apply(
        lambda x: (
            'High Sensitivity' if x <= -10
            else 'Moderate Sensitivity' if x <= -5
            else 'Low Sensitivity'
        ) if pd.notna(x) else 'Baseline'
    )

    print("--"*25,"NETWORK LATENCY PERFORMANCE SENSITIVITY" ,"--"*25)
    print(analysis)

    return analysis
sensitivity_results = identify_sensitivity_zones(df)
