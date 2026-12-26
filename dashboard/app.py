
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

from views import city
from views import experiment
from views import simulator
from styles import apply_styles
from views.demand import render_demand
from views import economics


from components import (
    format_inr,
    kpi_card,
    insight_panel,
    margin_color,
    style_chart,
    PURPLE,
    GREEN,
    RED,
    AMBER,
    WHITE,
    MUTED
)

# Page configuration
st.set_page_config(
    page_title="Zippto | Night Owl Intelligence",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "dashboard"


# Load dashboard data
@st.cache_data
def load_data():
    return (
        pd.read_parquet(DATA / "public_hourly.parquet"),
        pd.read_parquet(DATA / "public_stores.parquet"),
        pd.read_parquet(DATA / "public_customer_stats.parquet")
    )


df, store_data, customer_data = load_data()


def selection_key(values):
    return "|".join(sorted(map(str, values)))


def customer_stats_for(cities, groups, weeks):
    result = customer_data.loc[
        customer_data["cities"].eq(selection_key(cities))
        & customer_data["groups"].eq(selection_key(groups))
        & customer_data["week_start"].eq(weeks[0])
        & customer_data["week_end"].eq(weeks[1])
    ]
    if result.empty:
        return dict(active=0, repeat=0, one_time=0, repeat_2_3=0,
                    frequent_4_5=0, power_6_plus=0, night_orders=0)
    return result.iloc[0].to_dict()


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("NIGHT OWL")
st.sidebar.caption("Midnight Intelligence")

page = st.sidebar.radio(
    "COMMAND CENTER",
    [
        "Executive Overview",
        "Demand Intelligence",
        "Unit Economics",
        "City Performance",
        "Experiment Lab",
        "Decision Simulator"
    ]
)

st.sidebar.divider()
st.sidebar.markdown("### Analysis Filters")

cities = sorted(df["city"].unique())

selected_cities = st.sidebar.multiselect(
    "City",
    cities,
    default=cities
)

selected_bands = st.sidebar.multiselect(
    "Hour Band",
    ["Day", "Night"],
    default=["Day", "Night"]
)

selected_weeks = st.sidebar.slider(
    "Project Week",
    min_value=int(df["week"].min()),
    max_value=int(df["week"].max()),
    value=(
        int(df["week"].min()),
        int(df["week"].max())
    )
)

groups = sorted(df["experiment_group"].unique())

selected_groups = st.sidebar.multiselect(
    "Experiment Group",
    groups,
    default=groups
)


# ==========================================
# GLOBAL FILTERS
# ==========================================

filtered = df.loc[
    df["city"].isin(selected_cities)
    & df["hour_band"].isin(selected_bands)
    & df["week"].between(*selected_weeks)
    & df["experiment_group"].isin(selected_groups)
].copy()

# Separate store summaries preserve exact store-level totals without order rows.
filtered_stores = store_data.loc[
    store_data["city"].isin(selected_cities)
    & store_data["week"].between(*selected_weeks)
    & store_data["experiment_group"].isin(selected_groups)
].copy()
if "Night" not in selected_bands:
    filtered_stores = filtered_stores.iloc[0:0]

customer_stats = customer_stats_for(selected_cities, selected_groups, selected_weeks)
city_customer_counts = {
    c: customer_stats_for([c], selected_groups, selected_weeks)["active"]
    for c in selected_cities
}

st.sidebar.divider()

st.sidebar.metric(
    "Orders in Selection",
    f"{int(filtered['orders'].sum()):,}"
)


# ==========================================
# MAIN APPLICATION
# ==========================================

st.caption("ZIPPTO / BUSINESS INTELLIGENCE")
st.title("Night Owl Intelligence")

st.caption(
    "28 September – 22 November 2026 | IST"
)

st.caption("Public edition: aggregated metrics only; no individual customer or order records.")
st.divider()

if filtered.empty and page != "Experiment Lab":
    st.warning("No orders match the selected filters.")
    st.stop()


# ==========================================
# EXECUTIVE OVERVIEW
# ==========================================

if page == "Executive Overview":

    st.subheader("Executive Overview")

    st.caption(
        "Demand, customer behaviour and profitability "
        "in a single decision-focused view."
    )

    # Calculate dynamic metrics

    total_orders = int(filtered["orders"].sum())
    total_net_gmv = filtered["net_gmv"].sum()

    aov = filtered["gmv"].sum() / total_orders

    night = filtered.loc[
        filtered["hour_band"] == "Night"
    ]

    day = filtered.loc[
        filtered["hour_band"] == "Day"
    ]

    night_orders = int(night["orders"].sum())

    night_share = night_orders / total_orders * 100

    night_total_cm = night["contribution_margin"].sum()

    night_cm = (
        night_total_cm / night_orders
        if night_orders else 0
    )

    repeat_rate = (
        customer_stats["repeat"] / customer_stats["active"] * 100
        if night_orders and customer_stats["active"] else 0
    )

    night_on_time = (
        night["on_time"].sum() / night_orders * 100
        if night_orders else 0
    )

    # KPI Row 1

    col1, col2, col3 = st.columns(3)

    with col1:
        kpi_card(
            "Delivered Orders",
            f"{total_orders:,}",
            "Orders in current selection",
            PURPLE
        )

    with col2:
        kpi_card(
            "Net GMV",
            format_inr(total_net_gmv),
            "After refunds",
            WHITE
        )

    with col3:
        kpi_card(
            "Night Margin / Order",
            f"₹{night_cm:,.2f}" if night_orders else "N/A",
            "After allocated operating costs",
            margin_color(night_cm)
        )

    # KPI Row 2

    col4, col5, col6 = st.columns(3)

    with col4:
        kpi_card(
            "Night Demand Share",
            f"{night_share:.2f}%",
            "Share of selected orders",
            PURPLE
        )

    with col5:
        kpi_card(
            "Night Repeat Rate",
            f"{repeat_rate:.2f}%" if night_orders else "N/A",
            "Customers with 2+ night orders",
            WHITE
        )

    with col6:
        kpi_card(
            "Night On-Time Rate",
            f"{night_on_time:.2f}%" if night_orders else "N/A",
            "Delivered within promised time",
            GREEN
        )

    # KPI Row 3

    col7, col8, col9 = st.columns(3)

    with col7:
        kpi_card(
            "Average Order Value",
            f"₹{aov:,.2f}",
            "Gross GMV per order",
            WHITE
        )

    with col8:
        kpi_card(
            "Night Orders",
            f"{night_orders:,}",
            "00:00–04:00 IST",
            PURPLE
        )

    with col9:
        kpi_card(
            "Night Contribution",
            format_inr(night_total_cm) if night_orders else "N/A",
            "Total allocated contribution",
            margin_color(night_total_cm)
        )

    st.divider()

    # ======================================
    # PROFITABILITY PULSE
    # ======================================

    st.subheader("Profitability Pulse")

    st.caption(
        "Is demand translating into sustainable contribution?"
    )

    comparison = (
        filtered.groupby("hour_band", as_index=False)
        .agg(
            orders=("orders", "sum"),
            net_gmv=("net_gmv", "sum"),
            gross_gmv=("gmv", "sum"),
            total_cm=("contribution_margin", "sum"),
            on_time_count=("on_time", "sum")
        )
    )

    comparison["aov"] = comparison["gross_gmv"] / comparison["orders"]
    comparison["cm_per_order"] = comparison["total_cm"] / comparison["orders"]
    comparison["on_time_rate"] = comparison["on_time_count"] / comparison["orders"] * 100
    comparison = comparison.drop(columns=["gross_gmv", "on_time_count"])

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            comparison,
            x="cm_per_order",
            y="hour_band",
            orientation="h",
            color="hour_band",
            color_discrete_map={
                "Day": GREEN,
                "Night": PURPLE
            },
            text="cm_per_order",
            title="Contribution Margin per Order",
            labels={
                "cm_per_order": "Contribution (INR)",
                "hour_band": ""
            }
        )

        fig.update_traces(
              texttemplate="₹%{text:.2f}",
              textposition="inside",
              insidetextanchor="middle",
              textfont=dict(
                  size=13,
                  color="#FFFFFF"
              ),
              cliponaxis=False
          )

        fig.add_vline(
            x=0,
            line_dash="dash",
            line_color=MUTED
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with right:

        fig = px.bar(
            comparison,
            x="hour_band",
            y="orders",
            color="hour_band",
            color_discrete_map={
                "Day": GREEN,
                "Night": PURPLE
            },
            text="orders",
            title="Delivered Order Volume",
            labels={
                "hour_band": "",
                "orders": "Orders"
            }
        )

        fig.update_traces(
            texttemplate="%{text:,}",
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    # ======================================
    # DYNAMIC BUSINESS SIGNAL
    # ======================================

    st.divider()

    st.subheader("Business Signal")

    if night_orders == 0:

        insight_panel(
            "NO NIGHT DATA",
            "Select the Night hour band to evaluate "
            "night operations."
        )

    elif night_cm < 0:

        insight_panel(
            "PROFITABILITY ALERT",
            f"Night operations generate "
            f"{night_share:.2f}% of selected orders "
            f"but lose ₹{abs(night_cm):.2f} per order "
            f"after allocated operating costs. "
            f"Total night contribution is "
            f"{format_inr(night_total_cm)}. "
            "Investigate store-level costs, delivery "
            "subsidies and demand concentration."
        )

    else:

        insight_panel(
            "NON-NEGATIVE CONTRIBUTION",
            f"Night operations generate "
            f"₹{night_cm:.2f} contribution per order "
            "within the current selection."
        )

    # ======================================
    # DAY VS NIGHT COMPARISON
    # ======================================

    st.subheader("Day vs Night Comparison")

    display_table = comparison.rename(
        columns={
            "hour_band": "Hour Band",
            "orders": "Orders",
            "net_gmv": "Net GMV",
            "aov": "AOV",
            "total_cm": "Total Contribution",
            "cm_per_order": "Margin / Order",
            "on_time_rate": "On-Time %"
        }
    )

    st.dataframe(
        display_table.style.format({
            "Orders": "{:,.0f}",
            "Net GMV": "₹{:,.2f}",
            "AOV": "₹{:,.2f}",
            "Total Contribution": "₹{:,.2f}",
            "Margin / Order": "₹{:,.2f}",
            "On-Time %": "{:.2f}%"
        }),
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Metrics respond to sidebar filters. "
        "Repeat rate is calculated within the selected "
        "period. Fixed operating costs retain their "
        "original allocation."
    )


# ==========================================
# REMAINING DASHBOARD PAGES
# ==========================================

elif page == "Demand Intelligence":

    render_demand(filtered, customer_stats)

elif page == "Unit Economics":
    economics.render(filtered)

elif page == "City Performance":
    city.render(filtered, filtered_stores, city_customer_counts)

elif page == "Experiment Lab":
    experiment.render()

elif page == "Decision Simulator":
    simulator.render(filtered)

