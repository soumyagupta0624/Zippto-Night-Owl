
import streamlit as st
import pandas as pd
import plotly.express as px

from components import (
    kpi_card,
    insight_panel,
    style_chart,
    format_inr,
    PURPLE,
    GREEN,
    WHITE,
    MUTED
)


def render_demand(filtered, customer_stats):

    st.subheader("Demand Intelligence")

    st.caption(
        "Understand when customers order, how demand "
        "evolves and what drives midnight activity."
    )

    night = filtered.loc[
        filtered["hour_band"] == "Night"
    ].copy()

    # ======================================
    # DEMAND KPIs
    # ======================================

    hourly = (
        filtered.groupby("order_hour")["orders"]
        .sum()
        .reindex(range(24), fill_value=0)
        .rename("orders")
        .reset_index()
    )

    hourly["hour"] = hourly["order_hour"].apply(
        lambda h: f"{h:02d}:00"
    )

    hourly["hour_band"] = hourly["order_hour"].apply(
        lambda h: "Night" if h < 4 else "Day"
    )

    peak_hour = int(
        hourly.loc[hourly["orders"].idxmax(), "order_hour"]
    )

    night_customers = int(customer_stats["active"]) if not night.empty else 0

    frequency = (
        int(night["orders"].sum()) / night_customers
        if night_customers else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        kpi_card(
            "Peak Demand Hour",
            f"{peak_hour:02d}:00",
            "Highest selected order volume",
            PURPLE
        )

    with col2:
        kpi_card(
            "Night Orders",
            f"{int(night['orders'].sum()):,}",
            "Midnight demand",
            PURPLE
        )

    with col3:
        kpi_card(
            "Night Customers",
            f"{night_customers:,}",
            "Unique active customers",
            WHITE
        )

    with col4:
        kpi_card(
            "Night Frequency",
            f"{frequency:.2f}" if night_customers else "N/A",
            "Orders per active night customer",
            GREEN
        )

    st.divider()

    # ======================================
    # MIDNIGHT DEMAND CLOCK
    # ======================================

    st.subheader("The Midnight Demand Clock")

    st.caption(
        "A 24-hour radial view of delivered order demand. "
        "Purple highlights the midnight operating window."
    )

    left, right = st.columns([1.2, 1])

    with left:

        fig = px.bar_polar(
            hourly,
            r="orders",
            theta="hour",
            color="hour_band",
            color_discrete_map={
                "Night": PURPLE,
                "Day": GREEN
            },
            category_orders={
                "hour": hourly["hour"].tolist()
            },
            hover_data={
                "order_hour": False,
                "hour_band": True,
                "orders": ":,"
            }
        )

        fig.update_layout(
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                angularaxis=dict(
                    direction="clockwise",
                    rotation=90,
                    gridcolor="#263247",
                    tickfont=dict(size=10)
                ),
                radialaxis=dict(
                    gridcolor="#263247",
                    showticklabels=False
                )
            ),
            bargap=0.12
        )

        st.plotly_chart(
            style_chart(fig, height=480),
            use_container_width=True
        )

    with right:

        fig = px.bar(
            hourly,
            x="hour",
            y="orders",
            color="hour_band",
            color_discrete_map={
                "Night": PURPLE,
                "Day": GREEN
            },
            title="Hourly Demand Profile",
            labels={
                "hour": "Hour (IST)",
                "orders": "Delivered Orders"
            }
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            style_chart(fig, height=480),
            use_container_width=True
        )

    st.divider()

    # ======================================
    # WEEKLY DEMAND HEATMAP
    # ======================================

    st.subheader("Demand Fingerprint")

    st.caption(
        "Identify recurring demand concentrations "
        "across project weeks and hours."
    )

    heatmap = filtered.pivot_table(
        index="week", columns="order_hour", values="orders",
        aggfunc="sum", fill_value=0
    ).reindex(
        columns=range(24),
        fill_value=0
    )

    heatmap = heatmap.reindex(
        range(
            int(filtered["week"].min()),
            int(filtered["week"].max()) + 1
        ),
        fill_value=0
    )

    fig = px.imshow(
        heatmap,
        aspect="auto",
        color_continuous_scale=[
            "#131D30",
            "#4338CA",
            "#A78BFA",
            "#E9D5FF"
        ],
        labels={
            "x": "Hour (IST)",
            "y": "Project Week",
            "color": "Orders"
        }
    )

    fig.update_xaxes(
        tickmode="linear",
        dtick=1
    )

    fig.update_yaxes(
        tickmode="linear",
        dtick=1
    )

    st.plotly_chart(
        style_chart(fig, height=350),
        use_container_width=True
    )

    st.divider()

    # ======================================
    # WEEKLY DEMAND TREND
    # ======================================

    st.subheader("Demand Momentum")

    weekly = (
        filtered.groupby(
            ["week", "hour_band"],
            as_index=False
        )
        .agg(
            orders=("orders", "sum"),
            net_gmv=("net_gmv", "sum")
        )
    )

    fig = px.line(
        weekly,
        x="week",
        y="orders",
        color="hour_band",
        markers=True,
        color_discrete_map={
            "Day": GREEN,
            "Night": PURPLE
        },
        labels={
            "week": "Project Week",
            "orders": "Delivered Orders",
            "hour_band": "Hour Band"
        }
    )

    fig.update_traces(line=dict(width=3))

    fig.update_xaxes(dtick=1)

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    st.divider()

    # ======================================
    # CUSTOMER ORDERING BEHAVIOUR
    # ======================================

    st.subheader("Night Customer Behaviour")

    if night.empty:

        st.info(
            "Select the Night hour band "
            "to analyse customer behaviour."
        )

    else:

        segments = pd.DataFrame({
            "segment": [
                "One-time",
                "Repeat (2–3)",
                "Frequent (4–5)",
                "Power Users (6+)"
            ],
            "customers": [
                customer_stats["one_time"],
                customer_stats["repeat_2_3"],
                customer_stats["frequent_4_5"],
                customer_stats["power_6_plus"]
            ]
        })

        repeat_rate = (
            customer_stats["repeat"] / night_customers * 100
        )

        left, right = st.columns(2)

        with left:

            fig = px.pie(
                segments,
                names="segment",
                values="customers",
                hole=0.68,
                color_discrete_sequence=[
                    "#475569",
                    "#6366F1",
                    PURPLE,
                    GREEN
                ]
            )

            fig.add_annotation(
                text=f"{night_customers:,}",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(
                    size=25,
                    color=WHITE
                )
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with right:

            segments["share_pct"] = (
                segments["customers"]
                / night_customers * 100
            )

            st.dataframe(
                segments.style.format({
                    "customers": "{:,}",
                    "share_pct": "{:.2f}%"
                }),
                hide_index=True,
                use_container_width=True
            )

            kpi_card(
                "Night Repeat Rate",
                f"{repeat_rate:.2f}%",
                "Customers with at least two night orders",
                GREEN
            )

    # ======================================
    # DYNAMIC DEMAND INSIGHT
    # ======================================

    st.divider()
    st.subheader("Demand Signal")

    if night.empty:

        insight_panel(
            "NO NIGHT DATA",
            "No night orders are available "
            "within the current selection."
        )

    else:

        peak_night_hour = int(
            night.groupby("order_hour")["orders"].sum().idxmax()
        )

        night_share = (
            int(night["orders"].sum()) / int(filtered["orders"].sum()) * 100
        )

        insight_panel(
            "MIDNIGHT DEMAND PATTERN",
            f"Night orders represent {night_share:.2f}% "
            f"of selected demand. The busiest night hour "
            f"is {peak_night_hour:02d}:00 IST. "
            f"Active night customers place an average "
            f"of {frequency:.2f} orders, and "
            f"{repeat_rate:.2f}% place at least two. "
            "Repeat demand indicates recurring usage, "
            "but profitability must be evaluated separately."
        )

    st.caption(
        "All metrics respond to the sidebar filters. "
        "Customer segments describe behaviour within "
        "the selected period, not lifetime behaviour."
    )
