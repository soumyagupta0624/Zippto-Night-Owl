import streamlit as st
import pandas as pd
import plotly.express as px

from components import (
    kpi_card,
    format_inr,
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


def render(filtered, filtered_stores, city_customer_counts):

    st.subheader("City Performance")

    st.caption(
        "Locate demand hotspots, financial pressure "
        "and store-level optimization opportunities."
    )

    night = filtered.loc[
        filtered["hour_band"] == "Night"
    ].copy()

    if night.empty:
        st.warning(
            "Select Night in the Hour Band filter."
        )
        return

    # City-level aggregation
    city = (
        night.groupby("city")
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            revenue=("net_revenue", "sum"),
            fixed_cost=("night_store_cost", "sum"),
            total_cm=("contribution_margin", "sum"),
            on_time_count=("on_time", "sum")
        )
        .reset_index()
    )

    city["aov"] = (
        city["gross_gmv"] / city["orders"]
    )

    city["cm_per_order"] = (
        city["total_cm"] / city["orders"]
    )

    city["on_time_pct"] = city["on_time_count"] / city["orders"] * 100
    city["customers"] = city["city"].map(city_customer_counts).astype(int)

    city["pre_fixed_cm"] = (
        city["total_cm"] + city["fixed_cost"]
    )

    city["status"] = city["cm_per_order"].apply(
        lambda x: (
            "Profitable" if x >= 0
            else "Loss-making"
        )
    )

    # Store-level aggregation
    stores = (
        filtered_stores.groupby(["city", "store_id"])
        .agg(
            orders=("orders", "sum"),
            net_gmv=("net_gmv", "sum"),
            total_cm=("contribution_margin", "sum"),
            fixed_cost=("night_store_cost", "sum"),
            on_time_count=("on_time", "sum")
        )
        .reset_index()
    )

    stores["cm_per_order"] = (
        stores["total_cm"] / stores["orders"]
    )

    stores["pre_fixed_cm"] = (
        stores["total_cm"] + stores["fixed_cost"]
    )

    stores["on_time_pct"] = stores["on_time_count"] / stores["orders"] * 100

    highest_demand = city.loc[
        city["orders"].idxmax()
    ]

    worst_city = city.loc[
        city["cm_per_order"].idxmin()
    ]

    best_city = city.loc[
        city["cm_per_order"].idxmax()
    ]

    loss_stores = (
        stores["total_cm"] < 0
    ).sum()

    # KPI cards
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi_card(
            "Demand Leader",
            highest_demand["city"],
            f"{highest_demand['orders']:,} night orders",
            PURPLE
        )

    with c2:
        kpi_card(
            "Lowest Margin City",
            worst_city["city"],
            f"₹{worst_city['cm_per_order']:.2f} / order",
            margin_color(worst_city["cm_per_order"])
        )

    with c3:
        kpi_card(
            "Highest Margin City",
            best_city["city"],
            f"₹{best_city['cm_per_order']:.2f} / order",
            margin_color(best_city["cm_per_order"])
        )

    with c4:
        kpi_card(
            "Stores Under Pressure",
            f"{loss_stores}/{len(stores)}",
            "Observed stores with negative contribution",
            RED if loss_stores else GREEN
        )

    st.divider()

    # Profitability matrix
    st.markdown("### The Midnight Battlefield")

    st.caption(
        "Compare city demand against contribution "
        "per order. Bubble size represents net GMV."
    )

    median_orders = city["orders"].median()

    matrix = px.scatter(
        city,
        x="orders",
        y="cm_per_order",
        size="net_gmv",
        color="status",
        text="city",
        size_max=65,
        hover_data=[
            "total_cm",
            "net_gmv",
            "customers",
            "on_time_pct"
        ],
        color_discrete_map={
            "Profitable": GREEN,
            "Loss-making": RED
        },
        labels={
            "orders": "Night Orders",
            "cm_per_order": "Contribution / Order (₹)"
        }
    )

    matrix.update_traces(
        textposition="top center",
        marker=dict(
            opacity=0.85,
            line=dict(width=1, color=WHITE)
        )
    )

    matrix.add_hline(
        y=0,
        line_dash="dash",
        line_color=GREEN,
        annotation_text="Break-even"
    )

    matrix.add_vline(
        x=median_orders,
        line_dash="dot",
        line_color=MUTED,
        annotation_text="Median demand"
    )

    matrix.update_yaxes(
        rangemode="tozero"
    )

    st.plotly_chart(
        style_chart(matrix, 460),
        use_container_width=True
    )

    st.caption(
        "The median demand line is a relative "
        "benchmark within the selected cities."
    )

    st.divider()

    # City rankings
    st.markdown("### City Leaderboard")

    left, right = st.columns(2)

    with left:

        st.markdown("#### Night Demand")

        demand_chart = px.bar(
            city.sort_values("orders"),
            x="orders",
            y="city",
            orientation="h",
            text_auto=",",
            color_discrete_sequence=[PURPLE],
            labels={
                "orders": "Delivered Orders",
                "city": ""
            }
        )

        st.plotly_chart(
            style_chart(demand_chart, 350),
            use_container_width=True
        )

    with right:

        st.markdown("#### Contribution per Order")

        margin_chart = px.bar(
            city.sort_values("cm_per_order"),
            x="cm_per_order",
            y="city",
            orientation="h",
            color="status",
            text_auto=".2f",
            color_discrete_map={
                "Profitable": GREEN,
                "Loss-making": RED
            },
            labels={
                "cm_per_order": "Contribution (₹)",
                "city": ""
            }
        )

        margin_chart.add_vline(
            x=0,
            line_dash="dash",
            line_color=MUTED
        )

        margin_chart.update_layout(
            showlegend=False
        )

        st.plotly_chart(
            style_chart(margin_chart, 350),
            use_container_width=True
        )

    st.dataframe(
        city[
            [
                "city",
                "orders",
                "net_gmv",
                "aov",
                "total_cm",
                "cm_per_order",
                "on_time_pct"
            ]
        ]
        .sort_values("cm_per_order")
        .style.format({
            "orders": "{:,.0f}",
            "net_gmv": "₹{:,.2f}",
            "aov": "₹{:,.2f}",
            "total_cm": "₹{:,.2f}",
            "cm_per_order": "₹{:,.2f}",
            "on_time_pct": "{:.2f}%"
        }),
        hide_index=True,
        use_container_width=True
    )

    st.divider()

    # City-hour heatmap
    st.markdown(
        "### City × Hour Profitability Heatmap"
    )

    st.caption(
        "Identify geographic and hourly "
        "concentrations of financial pressure."
    )

    hourly = (
        night.groupby(["city", "order_hour"])
        .agg(
            orders=("orders", "sum"),
            total_cm=("contribution_margin", "sum")
        )
        .reset_index()
    )

    hourly["cm_per_order"] = (
        hourly["total_cm"] / hourly["orders"]
    )

    heatmap_data = hourly.pivot(
        index="city",
        columns="order_hour",
        values="cm_per_order"
    ).reindex(columns=[0, 1, 2, 3])

    heatmap_data.columns = [
        "00:00",
        "01:00",
        "02:00",
        "03:00"
    ]

    color_limit = max(
        float(
            heatmap_data.abs().max().max()
        ),
        1
    )

    heatmap = px.imshow(
        heatmap_data,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale=[
            [0, RED],
            [0.5, "#131D30"],
            [1, GREEN]
        ],
        zmin=-color_limit,
        zmax=color_limit,
        labels={
            "x": "Hour (IST)",
            "y": "City",
            "color": "CM / Order (₹)"
        }
    )

    st.plotly_chart(
        style_chart(heatmap, 360),
        use_container_width=True
    )

    st.divider()

    # Store drill-down
    st.markdown("### Store Intelligence")

    st.caption(
        "Investigate individual stores before "
        "making operating decisions."
    )

    selected_city = st.selectbox(
        "Drill down into city",
        sorted(stores["city"].unique())
    )

    city_stores = stores.loc[
        stores["city"] == selected_city
    ].copy()

    city_stores["signal"] = (
        city_stores["total_cm"].apply(
            lambda x: (
                "Review costs" if x < 0
                else "Maintain"
            )
        )
    )

    city_stores = city_stores.sort_values(
        "cm_per_order"
    )

    store_chart = px.bar(
        city_stores,
        x="store_id",
        y="cm_per_order",
        color="signal",
        color_discrete_map={
            "Review costs": RED,
            "Maintain": GREEN
        },
        hover_data=[
            "orders",
            "total_cm",
            "pre_fixed_cm"
        ],
        labels={
            "store_id": "Store",
            "cm_per_order": "Contribution / Order (₹)"
        }
    )

    store_chart.add_hline(
        y=0,
        line_dash="dash",
        line_color=MUTED
    )

    st.plotly_chart(
        style_chart(store_chart, 400),
        use_container_width=True
    )

    st.dataframe(
        city_stores[
            [
                "store_id",
                "orders",
                "net_gmv",
                "fixed_cost",
                "pre_fixed_cm",
                "total_cm",
                "cm_per_order",
                "on_time_pct",
                "signal"
            ]
        ].style.format({
            "orders": "{:,.0f}",
            "net_gmv": "₹{:,.2f}",
            "fixed_cost": "₹{:,.2f}",
            "pre_fixed_cm": "₹{:,.2f}",
            "total_cm": "₹{:,.2f}",
            "cm_per_order": "₹{:,.2f}",
            "on_time_pct": "{:.2f}%"
        }),
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        "Download Store Analysis",
        city_stores.to_csv(index=False),
        file_name="night_store_analysis.csv",
        mime="text/csv"
    )

    st.divider()

    # Dynamic business insight
    st.markdown("### Geographic Strategy Signal")

    insight_panel(
        "DEMAND CONCENTRATION",
        f"{highest_demand['city']} leads the selected "
        f"market with {highest_demand['orders']:,} "
        "night orders."
    )

    if worst_city["cm_per_order"] < 0:

        insight_panel(
            "PRIORITY INVESTIGATION",
            f"{worst_city['city']} has the lowest "
            "contribution per night order at "
            f"₹{worst_city['cm_per_order']:.2f}. "
            "Review store utilization, order density "
            "and delivery subsidies."
        )

    else:

        insight_panel(
            "POSITIVE CITY ECONOMICS",
            "All selected cities have non-negative "
            "allocated contribution per night order."
        )

    st.caption(
        "Fixed costs retain their original allocation. "
        "Store rankings cover stores represented in "
        "the selected order data. Negative allocated "
        "contribution alone does not justify closure."
    )