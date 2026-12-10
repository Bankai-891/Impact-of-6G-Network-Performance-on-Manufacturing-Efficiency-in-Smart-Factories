# Impact of 6G Network Performance on Manufacturing Efficiency in Smart Factories

## 1. Introduction

The **Impact of 6G Network Performance on Manufacturing Efficiency in Smart Factories** project explores how network conditions can relate to manufacturing performance in a smart-factory environment.

Modern smart factories depend on reliable communication between machines, sensors, monitoring systems, and control applications. Network latency and packet loss may affect the timeliness and reliability of this communication. This project analyses manufacturing and network-performance data to examine patterns involving production speed, efficiency status, quality defects, and error rates.

The project includes a **Python-based data analysis workflow** and an interactive **Streamlit dashboard**. The dashboard presents the analysis through charts, KPI cards, and filters so that users can explore the relationship between network performance and manufacturing outcomes.

> **Note:** The dashboard analyses the supplied dataset. Its results describe patterns and associations in that data; they do not by themselves prove that network conditions caused a particular manufacturing outcome.

## 2. Project Objectives

- Examine network latency and packet-loss behaviour.
- Compare manufacturing efficiency across network-quality categories.
- Explore the relationship between latency and production speed.
- Analyse packet loss alongside error rates and quality defects.
- Identify latency ranges and packet-loss levels that may deserve operational attention.
- Present the findings in an interactive dashboard.

## 3. Dashboard Overview

The Streamlit dashboard is organised into four analytical areas.

### 3.1 Network Performance Overview

This section presents network-performance indicators and distributions, including:
- Operation-mode distribution.
- Packet-loss distribution and spread.
- Record counts across High, Medium, and Low network-quality categories.
- KPI cards for high-quality records, latency, and packet loss.

![Network performance overview](https://drive.google.com/file/d/1lD_0u37lN_mjjZqnRddOPsDiCJHDkxq5/view?usp=drive_link)

### 3.2 Network vs Efficiency Dashboard

This section compares production performance across network-quality groups and examines average production speed across latency values or ranges.

![Network vs efficiency dashboard](assets/dashboard_screenshots/03_network_vs_efficiency.png)

### 3.3 Quality and Error Impact Panel

This section explores packet loss against error rate and compares average defect and error rates across network-quality categories.

![Quality and error impact](assets/dashboard_screenshots/04_quality_error_impact.png)

### 3.4 6G Optimization Insights

This section summarises production speed across latency ranges and highlights a packet-loss risk threshold based on the analysed dataset.

![Optimization insights](assets/dashboard_screenshots/05_optimization_insights.png)

## 4. Key Insights from the Dashboard

The following observations are taken from the dashboard screenshots. They are descriptive findings for the displayed dataset and should be rechecked if the dataset or filters change.

1. **Network-quality distribution is heavily concentrated in the Low category.** The records-by-network-quality chart shows substantially more Low-quality records than Medium- or High-quality records. This makes low network quality an important area for further investigation.

2. **The displayed KPI cards report 0.8% high-quality records, 8.1% for the latency KPI, and 10.2% for the packet-loss KPI.** These are the values shown in the screenshot. Refer to the KPI definitions in the application to confirm the exact threshold and denominator used for each percentage.

3. **Operation modes are represented in nearly equal proportions.** The operation-mode donut chart shows Idle at approximately 33.5%, Active at 33.4%, and Maintenance at 33.1%.

4. **Packet loss spans a broad range in the displayed distribution.** The histogram and box plot show observations across approximately 0% to 5% packet loss, with the central spread extending across much of that interval.

5. **Average production speed varies only slightly across the displayed latency points.** The latency-versus-production-speed chart shows mean values around 25.4–25.6 units per hour. The plotted pattern is not consistently decreasing as latency increases, so the screenshot does not establish a simple linear relationship.

6. **Average production speed is broadly similar across the three network-quality groups.** The displayed group means are approximately 270.87 units/hour for High, 276.90 for Medium, and 275.92 for Low. The chart also shows wide ranges, so the means alone do not describe all variation in the data.

7. **The packet-loss versus error-rate chart fluctuates within a relatively narrow range.** The displayed mean error-rate values are approximately 7.44%–7.57% across packet-loss values. There is no clear steadily increasing pattern in this chart.

8. **Defect rates appear close across network-quality categories in the displayed chart.** The average defect rate is around 5% for each category, while the average error rate is roughly 7.4%–7.9%. The differences are modest in the screenshot.

9. **Production speed changes across latency ranges, but not in a steadily declining pattern.** The displayed average is lowest in the 5–10 ms range and highest in the 15–20 ms range, before decreasing in the Above 20 ms group.

10. **The displayed 90th-percentile packet-loss threshold is 4.497%.** The dashboard reports 4,949 records above this threshold. This is a dataset-derived monitoring threshold, not a universal 6G standard or a validated failure boundary.

## 5. Data Analysis and Technology

The project uses the following technologies:

- **Python** – primary programming language.
- **Pandas** – data loading, cleaning, grouping, and analysis.
- **NumPy** – numerical operations.
- **Plotly** – interactive charts.
- **Streamlit** – interactive web dashboard.
- **OpenPyXL** – Excel file support, where required by the project.

The analysis is organised into separate Python modules for data processing, efficiency analysis, operation-mode analysis, and packet-loss diagnostics.

## 6. Project Structure

The repository is organised approximately as follows:

```text
6d network/
├── Analytics/
│   ├── app.py
│   ├── dataprocessing.py
│   ├── efficiency_analysis.py
│   ├── operation_mode_analysis.py
│   ├── packet_loss_diagnostics.py
│   └── requirements.txt
└── README.md
```

The dashboard also requires the source dataset (for example, `6g.csv`) at the file path expected by the data-loading code. Add the dataset to the repository or update the path in the application before deployment. Do not commit confidential or sensitive data.

## 7. Installation and Local Execution

### Step 1: Clone the repository

```bash
git clone <your-repository-url>
```

### Step 2: Open the project folder

Open the repository folder in your code editor.

### Step 3: Install dependencies

If `requirements.txt` is inside the `Analytics` folder, run:

```bash
pip install -r "Analytics/requirements.txt"
```

If your terminal is already inside the `Analytics` folder, run:

```bash
pip install -r requirements.txt
```

### Step 4: Run the Streamlit dashboard

From the repository root:

```bash
streamlit run "Analytics/app.py"
```

If you are already inside the `Analytics` folder:

```bash
streamlit run app.py
```

## 8. Deployment Notes

For Streamlit Community Cloud:

1. Push the application code and `requirements.txt` to GitHub.
2. Select the correct repository and branch.
3. Set the app file path to `Analytics/app.py` if the file is inside that folder.
4. Ensure the dependency file is in the location recognised by the deployment configuration. A root-level `requirements.txt` is the simplest option when the app is deployed from the repository root.
5. Check that every dependency file contains package names and optional version constraints only. Do **not** add a file path such as `network/Analytics/requirements.txt` as a line inside `requirements.txt`.
6. Confirm that the dataset path used by `app.py` is valid in the deployed repository.

Example `requirements.txt`:

```text
streamlit
pandas
numpy
plotly
openpyxl
```

## 9. Limitations and Future Improvements

- The current findings are based on the available dataset and may not represent every smart-factory environment.
- Correlation and grouped averages show association, not causation.
- Thresholds calculated from percentiles are dataset-specific and should not be treated as universal network standards.
- The dashboard should be extended with validated predictive models, anomaly detection, and time-based monitoring if suitable data becomes available.
- KPI labels and chart titles should clearly state their formulas, units, aggregation method, and time period.

## 10. Conclusion

This project provides an interactive way to investigate how network performance and manufacturing indicators behave together in a smart-factory dataset. The dashboard highlights the concentration of records in the Low network-quality category, compares production speed across network and latency groups, and explores packet loss alongside error and defect rates.

The results can help identify areas for deeper monitoring and analysis. Further validation with additional operational data and controlled experiments would be needed before making causal claims or adopting the displayed thresholds as production standards.

---

**Project:** Impact of 6G Network Performance on Manufacturing Efficiency in Smart Factories  
**Dashboard framework:** Streamlit  
**Analysis language:** Python
