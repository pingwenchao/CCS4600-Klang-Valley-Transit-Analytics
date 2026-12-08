"""
CCS4600 Data Mining — Pair Assignment (Task 5: Interactive Dashboard)
Stakeholder: Operations Planning Manager, Prasarana Malaysia Berhad (Rapid KL)

Run with:
    streamlit run dashboard/dashboard.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# 1. Basic page setup (clean wide layout, no custom HTML/CSS needed)
st.set_page_config(page_title="Rapid KL Ridership Dashboard", layout="wide")

# Colour-blind-friendly palette (Ch 3 Design Principles)
NAVY = "#1B4F72"
TEAL = "#148F77"
ORANGE = "#D35400"
RED = "#C0392B"
GREY = "#7F8C8D"

WEATHER_ORDER = ["Cloudy / Dry", "Drizzle", "Light Rain", "Moderate Rain", "Heavy Rain"]

# 2. Load cleaned data (Task 2) and model outputs (Task 4)
ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"


@st.cache_data
def load_data():
    daily = pd.read_csv(PROC / "ridership_weather_cleaned.csv", parse_dates=["date"])
    val = pd.read_csv(PROC / "monthly_validation.csv", parse_dates=["month"])
    fc = pd.read_csv(PROC / "monthly_forecast_6m.csv", parse_dates=["month"])
    metrics = json.loads((PROC / "summary_metrics.json").read_text(encoding="utf-8"))
    return daily, val, fc, metrics


daily_df, val_df, fc_df, metrics = load_data()

# 3. Headline title stating the main finding (Task 5 requirement #1)
st.title(
    f"Klang Valley Rail Carries {metrics['post22_kl_rail_share_pct']:.1f}% of Transit Trips; "
    f"Heavy Rain Cuts Weekday Rail by {abs(metrics['heavy_rain_vs_dry_weekday_pct']):.1f}%"
)
st.caption("CCS4600 Pair Assignment | Stakeholder: Rapid KL Operations Planning Manager | Sources: data.gov.my & Open-Meteo")

# 4. Sidebar interactive filters / slicers (Task 5 requirement #4)
st.sidebar.header("Filters")
year_min, year_max = int(daily_df["year"].min()), int(daily_df["year"].max())
year_range = st.sidebar.slider("Year Range", year_min, year_max, (2022, year_max))
day_choice = st.sidebar.selectbox("Day Type", ["All Days", "Weekday", "Weekend"])

# Filter the cleaned DataFrame using standard pandas syntax
filtered = daily_df[(daily_df["year"] >= year_range[0]) & (daily_df["year"] <= year_range[1])]
if day_choice != "All Days":
    filtered = filtered[filtered["day_type"] == day_choice]

st.sidebar.caption(f"Showing **{len(filtered):,} days** ({year_range[0]}–{year_range[1]})")

# 5. Two clean views using native Streamlit tabs (Descriptive + Predictive)
tab1, tab2 = st.tabs(["Descriptive View (What Happened)", "Predictive View (6-Month Projection)"])

# ==============================================================================
# TAB 1: DESCRIPTIVE VIEW
# ==============================================================================
with tab1:
    # 3–4 KPI Cards (Task 5 requirement #2)
    avg_rail = filtered["core_kl_rail"].mean()
    bus_ok = filtered.dropna(subset=["bus_rkl"])
    rail_share = (
        bus_ok["all_kl_rail"].sum() / (bus_ok["all_kl_rail"].sum() + bus_ok["bus_rkl"].sum()) * 100
        if len(bus_ok) > 0 else np.nan
    )
    wd_med = filtered[filtered["day_type"] == "Weekday"]["core_kl_rail"].median()
    we_med = filtered[filtered["day_type"] == "Weekend"]["core_kl_rail"].median()
    wd_gap = f"{(wd_med / we_med - 1) * 100:+.1f}%" if pd.notna(wd_med) and pd.notna(we_med) and we_med > 0 else "N/A"

    wd_rows = filtered[filtered["day_type"] == "Weekday"]
    heavy_med = wd_rows[wd_rows["weather_category"] == "Heavy Rain"]["core_kl_rail"].median()
    dry_med = wd_rows[wd_rows["weather_category"] == "Cloudy / Dry"]["core_kl_rail"].median()
    rain_eff = f"{(heavy_med / dry_med - 1) * 100:+.1f}%" if pd.notna(heavy_med) and pd.notna(dry_med) and dry_med > 0 else "N/A"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg Daily Core KL Rail", f"{avg_rail:,.0f}" if pd.notna(avg_rail) else "N/A")
    c2.metric("KL Rail Mode Share", f"{rail_share:.1f}%" if pd.notna(rail_share) else "N/A")
    c3.metric("Weekday vs. Weekend", wd_gap)
    c4.metric("Heavy Rain Weekday Effect", rain_eff)

    # Row 1: Chart 1 (Line — Trend) & Chart 2 (Sorted Horizontal Bar — Comparison)
    col1, col2 = st.columns(2)

    with col1:
        monthly = filtered.set_index("date")["core_kl_rail"].resample("ME").sum().reset_index()
        fig_line = px.line(
            monthly, x="date", y=monthly["core_kl_rail"] / 1e6,
            title="Trend: Monthly Core KL Rail Ridership",
            labels={"date": "Month", "y": "Ridership (Millions)"},
            color_discrete_sequence=[NAVY],
        )
        fig_line.update_yaxes(rangemode="tozero")
        st.plotly_chart(fig_line, use_container_width=True)

    with col2:
        corridors = {
            "LRT Kelana Jaya": "rail_lrt_kj",
            "MRT Kajang": "rail_mrt_kajang",
            "Rapid Bus KL": "bus_rkl",
            "LRT Ampang": "rail_lrt_ampang",
            "MRT Putrajaya": "rail_mrt_pjy",
            "KL Monorail": "rail_monorail",
        }
        bar_df = pd.DataFrame([
            {"Corridor": name, "Avg Daily": filtered[col].mean()}
            for name, col in corridors.items()
            if filtered[col].notna().any()
        ]).sort_values("Avg Daily", ascending=True)

        fig_bar = px.bar(
            bar_df, x="Avg Daily", y="Corridor", orientation="h",
            text=bar_df["Avg Daily"].apply(lambda v: f"{v/1e3:.1f}k"),
            title="Comparison: Average Daily Ridership by Corridor",
            color_discrete_sequence=[TEAL],
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_xaxes(range=[0, bar_df["Avg Daily"].max() * 1.22], title="Avg Daily Riders (Zero-Based)")
        st.plotly_chart(fig_bar, use_container_width=True)

    # Row 2: Chart 3 (Box Plot — Distribution) & Chart 4 (Scatter — Relationship / Clusters)
    col3, col4 = st.columns(2)

    with col3:
        fig_box = px.box(
            filtered, x="weather_category", y=filtered["core_kl_rail"] / 1e3,
            category_orders={"weather_category": WEATHER_ORDER},
            title="Distribution: Daily Rail Volume by Weather Category",
            labels={"weather_category": "WMO Weather Category", "y": "Core KL Rail (Thousands)"},
            color_discrete_sequence=[NAVY],
        )
        st.plotly_chart(fig_box, use_container_width=True)

    with col4:
        fig_scatter = px.scatter(
            filtered, x="PC1", y="PC2", color="cluster_name",
            title="Relationship: K-Means Operating-Day Regimes (PC1 vs. PC2)",
            labels={"PC1": "PC1 (Demand & Warm-Dry)", "PC2": "PC2 (Transit vs. Thermal)"},
            color_discrete_sequence=[NAVY, TEAL, ORANGE, GREY],
            opacity=0.65,
        )
        fig_scatter.update_layout(
            height=430,
            margin=dict(b=115),
            legend=dict(title="", orientation="h", yanchor="top", y=-0.28),
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

# ==============================================================================
# TAB 2: PREDICTIVE VIEW (TASK 4 OPTION B RESULTS)
# ==============================================================================
with tab2:
    # Model-performance KPI cards (Task 5 requirement #5)
    mape_delta = metrics["hw_test_mape"] - metrics["seasonal_naive_mape"]
    m1, m2, m3 = st.columns(3)
    m1.metric("Holt-Winters Test MAPE", f"{metrics['hw_test_mape']:.2f}%", f"{mape_delta:+.2f} pp vs. Seasonal Naive", delta_color="inverse")
    m2.metric("Holt-Winters Test MAE", f"{metrics['hw_test_mae']/1e3:,.0f}k / mo", f"-{metrics['hw_improvement_vs_seasonal_pct']:.1f}% error", delta_color="inverse")
    m3.metric("Next 6-Month Avg Forecast", f"{metrics['next_6m_avg_forecast']/1e6:.2f}M / mo", "Nov 2026 – Apr 2027", delta_color="off")

    # Historical + Hold-Out Test + 6-Month Projection with 80% Lower–Upper Range
    train_v = val_df[val_df["split"] == "Train"]
    test_v = val_df[val_df["split"] == "Test"]

    fig_fc = go.Figure()
    fig_fc.add_trace(go.Scatter(x=train_v["month"], y=train_v["actual"] / 1e6, name="Train Actuals (2022–2025)", line=dict(color=NAVY, width=2.3)))
    fig_fc.add_trace(go.Scatter(x=test_v["month"], y=test_v["actual"] / 1e6, name="Test Actuals (Nov 2025–Oct 2026)", line=dict(color="#111", width=2.5)))
    fig_fc.add_trace(go.Scatter(x=test_v["month"], y=test_v["seasonal_naive_pred"] / 1e6, name=f"Seasonal Naive Baseline ({metrics['seasonal_naive_mape']:.2f}%)", line=dict(color=GREY, dash="dot")))
    fig_fc.add_trace(go.Scatter(x=test_v["month"], y=test_v["hw_test_pred"] / 1e6, name=f"Holt-Winters Test Forecast ({metrics['hw_test_mape']:.2f}%)", line=dict(color=TEAL, dash="dash")))

    # Shaded 80% prediction interval around the 6-month projection
    fig_fc.add_trace(go.Scatter(
        x=pd.concat([fc_df["month"], fc_df["month"][::-1]]),
        y=pd.concat([fc_df["upper_80"], fc_df["lower_80"][::-1]]) / 1e6,
        fill="toself", fillcolor="rgba(211, 84, 0, 0.22)",
        line=dict(color="rgba(255,255,255,0)"), name="80% Lower–Upper Range",
    ))
    fig_fc.add_trace(go.Scatter(
        x=fc_df["month"], y=fc_df["forecast"] / 1e6,
        mode="lines+markers", name="6-Month Projection",
        line=dict(color=ORANGE, width=3),
    ))
    fig_fc.update_layout(
        title="Monthly Core KL Rail: Hold-Out Validation & 6-Month Projection (Nov 2026 – Apr 2027)",
        yaxis_title="Monthly Ridership (Millions)",
        height=430, margin=dict(b=90),
        legend=dict(orientation="h", yanchor="top", y=-0.16),
    )
    st.plotly_chart(fig_fc, use_container_width=True)

    # Compact forecast table + short executive takeaway
    left_t, right_t = st.columns([1.15, 1.0])
    with left_t:
        show_fc = pd.DataFrame({
            "Month": fc_df["month"].dt.strftime("%Y-%m"),
            "Projected Trips": fc_df["forecast"].map(lambda x: f"{x:,.0f}"),
            "80% Lower–Upper": fc_df.apply(lambda r: f"{r['lower_80']/1e6:.2f}M – {r['upper_80']/1e6:.2f}M", axis=1),
        })
        st.subheader("6-Month Forecast Summary")
        st.dataframe(show_fc, use_container_width=True, hide_index=True)

    with right_t:
        st.subheader("Recommended Action (Rapid KL)")
        st.info(
            f"Damped Holt-Winters cuts monthly forecast error to **{metrics['hw_test_mape']:.2f}% MAPE** "
            f"(−{metrics['hw_improvement_vs_seasonal_pct']:.1f}% MAE vs. Seasonal Naive) "
            f"and projects **{metrics['next_6m_min_forecast']/1e6:.1f}M–{metrics['next_6m_max_forecast']/1e6:.1f}M** "
            "monthly core rail trips through April 2027.\n\n"
            "**Action:** Schedule heavy trainset maintenance during the predictable **February trough (21.5M)**, "
            "maintain full peak headways during **December (24.2M)**, **January (23.7M)**, and **March (23.1M)** peaks, "
            "and pre-stage feeder-bus contingencies ahead of heavy monsoon rain alerts."
        )
