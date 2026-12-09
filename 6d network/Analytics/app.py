import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="6G Smart Factory Analytics", page_icon="📡", layout="wide")

st.markdown("""
<style>

/* White shadow for all chart containers */
[class*="st-key-chart_"] {
    box-shadow: 6px 6px 15px rgb(28, 41, 85) !important;
    border: 1px solid rgb(28, 41, 85) !important;
    border-radius: 0px !important;
    transition: all 0.3s ease;
}

/* Hover effect */
[class*="st-key-chart_"]:hover {
    box-shadow: 8px 8px 22px rgb(28, 41, 85) !important;
    border-color: white !important;
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
.stApp{background:#0b1220;color:#e5e7eb}
[data-testid="stSidebar"]{background:#111b2e}
[data-testid="stMetric"]{background:#142238;border:1px solid #263b57;padding:14px;border-radius:12px}
[data-testid="stMetricLabel"]{color:#a8bad0}
[data-testid="stMetricValue"]{color:#f8fafc}
h1,h2,h3{color:#f8fafc}

.st.tabs [role="tab"]{background:#142238;color:#a8bad0;border:1px solid #263b57;border-radius:12px 12px 0 0;margin-right:4px;padding:6px 12px}
.st.tabs [role="tab"][aria-selected="true"]{background:#1e2a3f;color:#f8fafc;border-bottom:1px solid #1e2a3f}
</style>
""", unsafe_allow_html=True)

REQUIRED = [
    "Machine_ID", "Operation_Mode", "Temperature_C", "Vibration_Hz",
    "Power_Consumption_kW", "Network_Latency_ms", "Packet_Loss_%",
    "Quality_Control_Defect_Rate_%", "Production_Speed_units_per_hr",
    "Predictive_Maintenance_Score", "Error_Rate_%", "Efficiency_Status "]
NUMERIC = [
    "Temperature_C", "Vibration_Hz", "Power_Consumption_kW",
    "Network_Latency_ms", "Packet_Loss_%",
    "Quality_Control_Defect_Rate_%", "Production_Speed_units_per_hr",
    "Predictive_Maintenance_Score", "Error_Rate_%"
]

def prepare_data(raw):
    data = raw.copy()
    data.columns = data.columns.astype(str).str.strip()
    for col in NUMERIC:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")
    time_col = None
    for col in ["Timestamp", "Date"]:
        if col in data.columns:
            parsed = pd.to_datetime(data[col], errors="coerce")
            if parsed.notna().any():
                data[col] = parsed
                time_col = col
                break
    data["Operation_Mode"] = data["Operation_Mode"].fillna("Unknown").astype(str)
    data["Efficiency_Status"] = data["Efficiency_Status"].fillna("Unknown").astype(str)
    latency, loss = data["Network_Latency_ms"], data["Packet_Loss_%"]
    data["Network_Quality"] = np.select(
        [(latency <= 5) & (loss <= 0.5), (latency <= 15) & (loss <= 2)],
        ["High", "Medium"], default="Low"
    )
    data["Latency_Range"] = pd.cut(
        latency, [-np.inf, 5, 10, 15, 20, np.inf],
        labels=["0–5 ms", "5–10 ms", "10–15 ms", "15–20 ms", "Above 20 ms"]
    )
    data["Packet_Loss_Range"] = pd.cut(
        loss, [-np.inf, 0.5, 1, 2, np.inf],
        labels=["Low", "Moderate", "High", "Very High"]
    )
    return data, time_col

def chart(fig):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=15,r=15,t=45,b=15))
    st.plotly_chart(fig, use_container_width=True)

st.title("📡 6G Smart Factory Analytics",text_alignment="center")
st.caption("Network performance • Manufacturing efficiency • Quality impact • Optimization",text_alignment="center")

upload = st.sidebar.file_uploader("Upload 6g.csv", type=["csv"])
if upload is not None:
    raw = pd.read_csv(upload)
else:
    try:
        raw = pd.read_csv("6g.csv")
    except FileNotFoundError:
        raw = None

if raw is None:
    st.info("Upload your 6g.csv dataset using the sidebar. Alternatively, put 6g.csv in the same folder as app.py.")
    st.write("Required columns:", REQUIRED)
    st.stop()

missing = [c for c in REQUIRED if c not in raw.columns]
if missing:
    st.error("Missing required columns:" + ",".join(missing))
    st.write("Columns found:", raw.columns.tolist())
    st.stop()
# st.sidebar.write("Efficiency column diagnostic")

# st.sidebar.write(
#     "Original values:",
#     raw["Efficiency_Status"].value_counts(dropna=False).to_dict()
# )

# st.sidebar.write(
#     "Missing values:",
#     raw["Efficiency_Status"].isna().sum()
# )
data, time_col = prepare_data(raw)
data = data.dropna(subset=["Network_Latency_ms", "Packet_Loss_%"])
if data.empty:
    st.error("No usable rows found in Network_Latency_ms and Packet_Loss_%.")
    st.stop()
    
    


# 5. DATE RANGE FILTER

st.sidebar.markdown("## Dashboard Filters")

enable_filters = st.sidebar.toggle(
    "Enable Dashboard Filters",
    value=False,
    key="enable_dashboard_filters"
)

# Start with the complete dataset
view = data.copy()

if enable_filters:

    st.sidebar.success("Filters are ON")

    # Network Quality
    selected_quality = st.sidebar.radio(
        "Network Quality",
        ["High", "Medium", "Low"],
        key="network_quality"
    )

    view = view[
        view["Network_Quality"] == selected_quality
    ].copy()

    # Efficiency Status
    efficiency_options = sorted(
        data["Efficiency_Status"].dropna().unique().tolist()
    )

    selected_efficiency = st.sidebar.multiselect(
        "Efficiency Class",
        efficiency_options,
        default=efficiency_options,
        key="efficiency_filter"
    )

    view = view[
        view["Efficiency_Status"].isin(selected_efficiency)
    ].copy()

    # Operation Mode
    operation_options = sorted(
        data["Operation_Mode"].dropna().unique().tolist()
    )

    selected_modes = []

    for mode in operation_options:
        if st.sidebar.checkbox(
            mode,
            value=True,
            key=f"mode_{mode}"
        ):
            selected_modes.append(mode)

    view = view[
        view["Operation_Mode"].isin(selected_modes)
    ].copy()

else:
    st.sidebar.info("Filters are OFF — showing complete dataset.")
    view = data.copy()


# Select the correct date column
if "Date" in data.columns and pd.to_datetime(
    data["Date"], errors="coerce"
).notna().any():
    date_col = "Date"

elif "Timestamp" in data.columns and pd.to_datetime(
    data["Timestamp"], errors="coerce"
).notna().any():
    date_col = "Timestamp"

else:
    date_col = None

if date_col is not None:

    # Convert date values
    data[date_col] = pd.to_datetime(
        data[date_col], errors="coerce"
    )

    valid_dates = data[date_col].dropna()

    min_date = valid_dates.min().date()
    max_date = valid_dates.max().date()

    st.sidebar.markdown("### 📅 Time Window")

    selected_dates = st.sidebar.date_input(
        "Select start and end dates",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="dashboard_time_window",
        label_visibility="collapsed"
    )

    if isinstance(selected_dates, (tuple, list)):

        if len(selected_dates) == 2:
            start_date, end_date = selected_dates

            # Filter the actual view DataFrame
            view_dates = pd.to_datetime(
                view[date_col], errors="coerce"
            ).dt.date

            view = view[
                view_dates.between(start_date, end_date)
            ].copy()

else:
    st.sidebar.warning("No valid date column found.")
    
if view.empty:
    st.warning("No records match these filters.")
    st.stop()
st.sidebar.write("Date column:", date_col)
st.sidebar.write("Minimum date:", min_date)
st.sidebar.write("Maximum date:", max_date)
            
    # Streamlit returns a 2-item tuple when both endpoints are selected.
# if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
#         start_date, end_date = selected_dates
#         view = view[
#             view[time_col].dt.date.between(start_date, end_date)
#         ].copy()
# elif isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 1:
#         st.sidebar.caption("Choose an end date to complete the range.")
# else:
#     st.sidebar.warning("No valid Timestamp or Date column was found; the time filter is unavailable.")



st.caption(f"Showing {len(view):,} of {len(data):,} records",text_alignment="center")
m = st.columns(5)
m[0].metric("No. of Records", f"{len(view):,}")
m[1].metric("Average latency", f"{view['Network_Latency_ms'].mean():.2f} ms")
m[2].metric("Average packet loss", f"{view['Packet_Loss_%'].mean():.2f}%")
m[3].metric("Production speed", f"{view['Production_Speed_units_per_hr'].mean():.2f}")
m[4].metric("Defect rate", f"{view['Quality_Control_Defect_Rate_%'].mean():.2f}%")

tab1, tab2, tab3, tab4 = st.tabs([
    
    "🌐 Network Performance", "⚙️ Network vs Efficiency",
    "🧪 Quality & Error Impact", "🚀 6G Optimization Insights", 
])
st.markdown("""
            <style>
                div[data-testid="stVerticalBlockBorderWrapper"] {
                border: 1px solid rgba(255, 255, 255, 0.35) !important;
                border-radius: 12px !important;

            box-shadow:
            0px 0px 8px rgba(255, 255, 255, 0.20),
            0px 0px 18px rgba(255, 255, 255, 0.12) !important;

                transition: all 0.3s ease;
            }
            
            .stTitle {
                justify-content:center;
            }
            .stTabs [role="tab"] {
                
                font-family: 'Verdana', sans-serif !important;
                font-size: 16px !important;
                font-weight: 700 !important;
                padding: 10px 20px !important;
}
            .stTabs [role="tablist"] {
                
                gap: 150px !important;
}
            .stTabs [role="tab"] p {
                align-items: center !important;
                font-family: 'Verdana', sans-serif !important;
                font-size: 16px !important;
                font-weight: 700 !important;
                gap: 4px !important;++++++
}
            
            
            """, unsafe_allow_html=True) 
with tab1:
    
    st.subheader("Latency & Packet Loss Trends",text_alignment="center")
    plot_data = view.copy()

    # Calculate average values by operation mode
    trend_data = plot_data.groupby("Operation_Mode",as_index=False).agg(
        Avg_Latency=("Network_Latency_ms", "mean"),
        Avg_Packet_Loss=("Packet_Loss_%", "mean"))

    left, right = st.columns(2)

    # GRAPH 1: Average Latency
    
    with left:
        
        
        with st.container(border=True , key="chart_latency"):
            st.subheader("Latency Trends",text_alignment="center")
            pie_data = (view.groupby("Operation_Mode", as_index=False)
            .agg({"Network_Latency_ms": "mean","Packet_Loss_%": "mean"}))
            fig = px.pie(pie_data,names="Operation_Mode",values="Network_Latency_ms",hole=0.35,hover_data=["Packet_Loss_%"])
            fig.update_traces(
            textinfo="label+percent",
            textfont_size=17, 
            hovertemplate=(
                "Operation Mode: %{label}<br>"
                "Latency: %{value:.2f} ms<br>"
                "Packet Loss: %{customdata[0]:.2f}%<extra></extra>"
            ))

            chart(fig)
    
    # GRAPH 2: Average Packet Loss
    with right:

        with st.container(border=True , key="chart_packet_loss"):
        
            st.subheader("Packet Loss Distribution",text_alignment="center")
            fig = px.histogram(view,x="Packet_Loss_%",nbins=30,labels={"Packet_Loss_%": "Packet Loss (%)","mean": "Number of Records"},marginal="box")
            fig.update_layout(height=450,xaxis_title="Packet Loss (%)",yaxis_title="Frequency",bargap=0.08) 
            chart(fig)
    


    st.markdown("---------")
    st.markdown("""
<style>
.{
    border: 1px solid rgba(255, 255, 255, 0.4) !important;
    border-radius: 12px !important;
    box-shadow: 0px 0px 12px rgba(255, 255, 255, 0.3) !important;
    transition: all 0.3s ease;
}

/* KPI card design */
[data-testid="stMetric"] {
    background-color: #0b1220;
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 40px 15px;
    min-height: 180px;
    display: flex;
    justify-content: center;
    transition: all 0.3s ease;
    fornt-size: 50px;
    
}


/* Hover effect */
[data-testid="stMetric"]:hover {
    transform: translateY(-6px);
    border: 1px solid #00BFA6;
    box-shadow: 0px 6px 18px rgba(0, 191, 166, 0.25);
    background-color: #1C2632;
}

/* Center KPI text */
[data-testid="stMetric"] {
    text-size: 50px;
    text-align: center;
    font-family: 'Verdana';
    font-size: 50px !important;     
}

[data-testid="stMetricLabel"] {
    justify-content: center;
    font-size: 16px !important;
    font-weight: 700 !important;
    
    
}

[data-testid="stMetricValue"] {
    justify-content: center;
    font-size: 38px !important;
    font-weight: 800 !important;
    
}

div[data-testid="stPlotlyChart"] {
    box-shadow: 0px 5px 15px rgb(226, 232, 238);
    border-radius: 12px;
    border: 1px solid #0B1520;
    padding: 10px;
}
)

</style>
""", unsafe_allow_html=True)

            
    st.header("Network stability scorecards",text_alignment="center")
    a,b,c = st.columns(3)
    st.markdown("""
<style>

/* KPI label: Records, Average latency */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] div {
    font-size: 18px !important;
    font-weight: 700 !important;
    color: #FFFFFF !important;
}

/* KPI value: 100,000 and 25.56 ms */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    font-size: 42px !important;
    font-weight: 800 !important;
    color: #FFFFFF !important;
}

/* KPI card */
[data-testid="stMetric"] {
    min-height: 125px !important;
    padding: 20px !important;
}

</style>
""", unsafe_allow_html=True)
    with st.container(border=True , key="chart_stability"):
        a.metric( "High-quality records", f"{(view['Network_Quality'].eq('High').mean()*100):.1f}%")
        b.metric( "Latency", f"{(view['Network_Latency_ms'].le(5).mean()*100):.1f}%")
        c.metric("Packet loss ", f"{(view['Packet_Loss_%'].le(0.5).mean()*100):.1f}%")
        counts = view["Network_Quality"].value_counts().reindex(["High","Medium","Low"], fill_value=0)
        chart(px.bar(x=counts.index, y=counts.values, color=counts.index,
                title="Records by network quality", labels={"x":"Network quality","y":"Records"}))

with tab2:
    left, right = st.columns(2 , gap = "small")
    with left:
        with st.container(border=True , key="chart_efficiency"):
            st.subheader("Network vs Efficiency Dashboard",text_alignment="center")
            
            std_data = (view.groupby("Network_Quality")["Production_Speed_units_per_hr"].agg(Mean="mean", SD="std")
                        .reindex(["High", "Medium", "Low"]).reset_index())

            fig = px.scatter(
                std_data,
                x="Network_Quality",
                y="Mean",
                error_y="SD",
                text=std_data["Mean"].round(2),
                category_orders={"Network_Quality": ["High", "Medium", "Low"]})

            fig.update_traces(
                marker=dict(size=12),
                error_y=dict(thickness=2, width=8),
                textposition="top center"
            )

            fig.update_layout(
                height=430,
                paper_bgcolor="#161B22",
                plot_bgcolor="#161B22",
                font=dict(color="white"),
                xaxis_title="Network Quality",
                yaxis_title="Mean Production Speed (units/hr)"
            )

            chart(fig)
    with right:
        

        with st.container(border=True , key="chart_latency_efficiency"):
            st.subheader("Latency vs Production Efficiency",text_alignment="center")

            # Step 1: Select required columns
            plot_data = view[["Network_Latency_ms", "Production_Speed_units_per_hr"]].dropna().copy()

            # Step 2: Create Production Speed ranges
            plot_data["Speed_Range"] = ((plot_data["Production_Speed_units_per_hr"] // 100) * 100)

            # Step 3: Calculate mean values for each range
            mean_data = (plot_data.groupby("Speed_Range").agg(
                    Mean_Speed=("Production_Speed_units_per_hr", "mean"),
                    Mean_Latency=("Network_Latency_ms", "mean"),
                    Records=("Network_Latency_ms", "count")).reset_index().sort_values("Mean_Speed") )

            # Step 4: Create scatter plot
            fig = px.line(
                mean_data,
                x="Mean_Speed",
                y="Mean_Latency",
                markers=True,
            )

            fig.update_traces(
                line=dict(color="#00CC96", width=2),
                marker=dict(size=10, color="#00BFA6")
            )

            # Step 5: Check and create regression trend line
            if (
                len(mean_data) >= 2
                and mean_data["Mean_Latency"].nunique() >= 2
            ):

                x = mean_data["Mean_Speed"].to_numpy()
                y = mean_data["Mean_Latency"].to_numpy()

                slope, intercept = np.polyfit(x, y, 1)

                # Calculate correlation
                correlation = np.corrcoef(x, y)[0, 1]

            else:
                correlation = None

            # Step 6: Chart styling
            fig.update_layout(
                height=450,
                paper_bgcolor="#161B22",
                plot_bgcolor="#161B22",
                font=dict(color="white"),
                xaxis_title="Mean Network Latency (ms)",
                yaxis_title="Mean Production Speed (units/hr)",
                legend_title="Chart Details"
            )

            chart(fig)

        
    summary = view.groupby("Latency_Range", observed=False).agg(
        Total_Records=("Machine_ID","count"),
        Avg_Production_Speed=("Production_Speed_units_per_hr","mean"),
        Avg_Error_Rate=("Error_Rate_%","mean"),
        Avg_Defect_Rate=("Quality_Control_Defect_Rate_%","mean")
    ).reset_index()
    st.markdown("#### Manufacturing performance by latency range")
    st.dataframe(summary.round(3), use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Quality & Error Impact Panel",text_alignment="center")
    left, right = st.columns(2)
    with left:

        with st.container(border=True ,key="chart_packetloss" ):

            st.subheader("Packet Loss vs Error Rate",text_alignment="center")

            # Step 1: Select required columns
            plot_data = view[
                ["Packet_Loss_%", "Error_Rate_%"]
            ].dropna().copy()

            # Step 2: Divide packet loss into 10 intervals
            plot_data["Packet_Loss_Range"] = pd.cut(
                plot_data["Packet_Loss_%"],
                bins=10,
                duplicates="drop"
            )

            # Step 3: Calculate mean values for each interval
            mean_data = (
                plot_data.groupby(
                    "Packet_Loss_Range", observed=True
                )
                .agg(
                    Mean_Packet_Loss=("Packet_Loss_%", "mean"),
                    Mean_Error_Rate=("Error_Rate_%", "mean"),
                    Records=("Error_Rate_%", "count")
                )
                .dropna()
                .reset_index()
                .sort_values("Mean_Packet_Loss")
            )

            # Step 4: Connect mean-value dots
            if len(mean_data) >= 2:

                fig = px.line(
                    mean_data,
                    x="Mean_Packet_Loss",
                    y="Mean_Error_Rate",
                    markers=True,
                    hover_data=["Records"],
                    title="Mean Packet Loss vs Mean Error Rate"
                )

                fig.update_traces(
                    line=dict(color="#00CC96", width=2),
                    marker=dict(
                        size=10,
                        color="#00BFA6"
                    )
                )

                fig.update_layout(
                    height=450,
                    paper_bgcolor="#161B22",
                    plot_bgcolor="#161B22",
                    font=dict(color="white"),
                    xaxis_title="Mean Packet Loss (%)",
                    yaxis_title="Mean Error Rate (%)"
                )

                chart(fig)

            else:
                st.warning(
                    "Not enough packet-loss intervals to create the chart."
                )
            
    with right:
        with st.container(border = True , key="chart_error_rates"):
            st.subheader("Defect and error rates by network quality",text_alignment="center")
            
            q = view.groupby("Network_Quality").agg(
                Avg_Defect_Rate=("Quality_Control_Defect_Rate_%","mean"),Avg_Error_Rate=("Error_Rate_%","mean")).reset_index()
            qlong = q.melt("Network_Quality", var_name="Metric", value_name="Rate")
            chart(px.bar(qlong, x="Network_Quality", y="Rate", color="Metric",
                        barmode="group", title="Defect and error rates by network quality"))
        loss = view.groupby("Packet_Loss_Range", observed=False).agg(
            Records=("Machine_ID","count"),
            Avg_Packet_Loss=("Packet_Loss_%","mean"),
            Avg_Error_Rate=("Error_Rate_%","mean"),
            Avg_Defect_Rate=("Quality_Control_Defect_Rate_%","mean")
        ).reset_index()
    st.markdown("#### Error and defect rates across packet-loss bands")
    st.dataframe(loss.round(3), use_container_width=True, hide_index=True)
    if len(view) > 1:
        st.metric("Packet loss / error-rate correlation",f"{view[['Packet_Loss_%','Error_Rate_%']].corr().iloc[0,1]:.3f}")

with tab4:
    st.subheader("6G Optimization Insights",text_alignment="center")
    latency = view.groupby("Latency_Range", observed=False).agg(
        Records=("Machine_ID","count"),
        Avg_Latency=("Network_Latency_ms","mean"),
        Avg_Production_Speed=("Production_Speed_units_per_hr","mean"),
        Avg_Error_Rate=("Error_Rate_%","mean"),
        Avg_Defect_Rate=("Quality_Control_Defect_Rate_%","mean")
    ).reset_index()
    latency["Speed_Change_%"] = latency["Avg_Production_Speed"].pct_change() * 100
    latency["Sensitivity_Zone"] = latency["Speed_Change_%"].apply(
        lambda v: "High Sensitivity" if pd.notna(v) and v <= -10
        else "Moderate Sensitivity" if pd.notna(v) and v <= -5
        else "Low Sensitivity" if pd.notna(v) else "Baseline"
    )
    with st.container(border =True, key="chart_tolerance"):
        st.markdown("#### Latency tolerance benchmarks",text_alignment="center")
    st.dataframe(latency.round(3), use_container_width=True, hide_index=True)
    with st.container(border=True ,key="chart_production_latency"):
        st.subheader("Production speed across latency ranges",text_alignment="center")
        chart(px.line(latency, x="Latency_Range", y="Avg_Production_Speed", markers=True,))

    st.markdown("#### Packet-loss risk zones",text_alignment="center")
    threshold = view["Packet_Loss_%"].quantile(0.90)
    normal = view[view["Packet_Loss_%"] <= threshold]
    spike = view[view["Packet_Loss_%"] > threshold]
    a,b = st.columns(2)
    a.metric("90th percentile packet-loss threshold", f"{threshold:.3f}%")
    b.metric("Records above threshold", f"{len(spike):,}")
    risk = pd.DataFrame({
        "Period":["Normal (≤ P90)","Spike (> P90)"],
        "Records":[len(normal),len(spike)],
        "Avg Packet Loss (%)":[normal["Packet_Loss_%"].mean(),spike["Packet_Loss_%"].mean()],
        "Avg Error Rate (%)":[normal["Error_Rate_%"].mean(),spike["Error_Rate_%"].mean()],
        "Avg Defect Rate (%)":[normal["Quality_Control_Defect_Rate_%"].mean(),spike["Quality_Control_Defect_Rate_%"].mean()]
    })
    st.dataframe(risk.round(3), use_container_width=True, hide_index=True)

    st.markdown("#### Operation-mode sensitivity",text_alignment="center")
    rows = []
    for name, group in view.groupby("Operation_Mode"):
        corr = group["Network_Latency_ms"].corr(group["Production_Speed_units_per_hr"]) if len(group)>1 else np.nan
        level = ("Highly Sensitive" if corr <= -0.7 else
                 "Moderately Sensitive" if corr <= -0.3 else
                 "Low Sensitivity" if corr < 0 else
                 "No Negative Relationship") if pd.notna(corr) else "Insufficient Data"
        rows.append({"Operation_Mode":name,"Records":len(group),
                     "Avg_Latency":group["Network_Latency_ms"].mean(),
                     "Avg_Production_Speed":group["Production_Speed_units_per_hr"].mean(),
                     "Latency_Speed_Correlation":corr,"Sensitivity_Level":level})
    st.dataframe(pd.DataFrame(rows).round(3), use_container_width=True, hide_index=True)

st.divider()
st.download_button("Download filtered data (CSV)", view.to_csv(index=False).encode("utf-8"),
                   "6g_filtered_data.csv", "text/csv")
st.caption("6G Smart Factory Analytics | Results are calculated from the dataset and active filters.")
