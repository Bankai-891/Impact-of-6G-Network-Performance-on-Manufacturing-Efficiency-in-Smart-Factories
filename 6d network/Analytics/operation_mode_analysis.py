from dataprocessing import df, pd
print("--"*25,"Operation Mode Analysis" ,"--"*25)
def evaluate_network_operation_modes(df):
    
    # Group data by operation mode
    result = df.groupby('Operation_Mode').agg(Total_Records=('Machine_ID', 'count'),

        Avg_Latency=('Network_Latency_ms', 'mean'),

        Avg_Packet_Loss=('Packet_Loss_%', 'mean'),

        Avg_Production_Speed=('Production_Speed_units_per_hr', 'mean'),

        Avg_Error_Rate=('Error_Rate_%', 'mean'),

        Avg_Defect_Rate=('Quality_Control_Defect_Rate_%', 'mean'),

        Avg_Maintenance_Score=('Predictive_Maintenance_Score', 'mean')).round(3)

    # Calculate network performance correlation
    correlation = df.groupby('Operation_Mode').apply(lambda group: group[['Network_Latency_ms', 'Packet_Loss_%','Production_Speed_units_per_hr', 'Error_Rate_%']].corr().loc[['Network_Latency_ms', 'Packet_Loss_%'],
            ['Production_Speed_units_per_hr', 'Error_Rate_%']],include_groups=False)

    print("--"*10,"NETWORK IMPACT ACROSS OPERATION MODES","--"*10)
    print(result)

    print("--"*10,"NETWORK PERFORMANCE CORRELATION BY OPERATION MODE","--"*10)
    print(correlation.round(3))

    return result, correlation

operation_mode_results, operation_correlations = (evaluate_network_operation_modes(df))

def identify_delay_sensitive_modes(df):
    
    results = []

    for mode, group in df.groupby('Operation_Mode'):

        # Calculate latency and production speed correlation
        correlation = group['Network_Latency_ms'].corr(
            group['Production_Speed_units_per_hr']
        )

        # Calculate average performance
        avg_latency = group['Network_Latency_ms'].mean()

        avg_speed = group['Production_Speed_units_per_hr'].mean()

        # Classify sensitivity
        if pd.isna(correlation):
            sensitivity = 'Insufficient Data'

        elif correlation <= -0.7:
            sensitivity = 'Highly Sensitive'

        elif correlation <= -0.3:
            sensitivity = 'Moderately Sensitive'

        elif correlation < 0:
            sensitivity = 'Low Sensitivity'

        else:
            sensitivity = 'No Negative Relationship'

        results.append({
            'Operation_Mode': mode,
            'Total_Records': len(group),
            'Avg_Latency': avg_latency,
            'Avg_Production_Speed': avg_speed,
            'Latency_Speed_Correlation': correlation,
            'Sensitivity_Level': sensitivity
        })

    # Convert results into DataFrame
    result = pd.DataFrame(results)

    # Rank most sensitive modes first
    result = result.sort_values(
        by='Latency_Speed_Correlation',
        ascending=True,
        na_position='last'
    )
    

    print("--"*10,"COMMUNICATION DELAY SENSITIVITY BY OPERATION MODE","--"*10)
    print(result.round(3).to_string(index=False))

    return result

delay_sensitivity = identify_delay_sensitive_modes(df)

def compare_efficiency_stability(df):
    
    # Create mechanical condition groups
    df['Mechanical_Condition'] = (
        df.groupby('Operation_Mode')[
            ['Temperature_C', 'Vibration_Hz', 'Power_Consumption_kW']
        ]
        .transform(
            lambda x: pd.qcut(
                x.rank(method='first'),
                q=3,
                labels=['Low', 'Medium', 'High']
            )
        )
        .astype(str)
        .agg('_'.join, axis=1)
    )

    # Divide network conditions
    df['Network_Condition'] = pd.cut(
        df['Network_Latency_ms'],
        bins=[-float('inf'), 5, 15, float('inf')],
        labels=['Good', 'Moderate', 'Poor']
    )

    # Compare efficiency under similar mechanical conditions
    result = df.groupby(
        ['Operation_Mode', 'Mechanical_Condition', 'Network_Condition'],
        observed=False
    ).agg(
        Total_Records=('Machine_ID', 'count'),
        Avg_Latency=('Network_Latency_ms', 'mean'),
        Avg_Production_Speed=('Production_Speed_units_per_hr', 'mean'),
        Avg_Error_Rate=('Error_Rate_%', 'mean'),
        Avg_Defect_Rate=('Quality_Control_Defect_Rate_%', 'mean')
    ).round(3)

    print("--"*10,"EFFICIENCY STABILITY UNDER IDENTICAL MECHANICAL CONDITIONS","--"*10)
    print(result)

    return result

stability_results = compare_efficiency_stability(df)