import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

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


def render(filtered):

    st.subheader("Unit Economics")

    st.caption(
        "Follow the money. Understand where "
        "midnight demand creates or destroys value."
    )

    night = filtered[
        filtered["hour_band"] == "Night"
    ].copy()

    day = filtered[
        filtered["hour_band"] == "Day"
    ].copy()

    if night.empty:
        st.warning(
            "Select Night in the Hour Band filter "
            "to explore night economics."
        )
        return

    # Financial metrics
    n = int(night["orders"].sum())

    revenue = night["net_revenue"].sum()
    rider = night["rider_cost_per_order"].sum()
    packaging = night["packaging_cost"].sum()
    fixed = night["night_store_cost"].sum()
    contribution = night["contribution_margin"].sum()

    pre_fixed = revenue - rider - packaging

    night_cm = contribution / n

    day_cm = (
        day["contribution_margin"].sum() / day["orders"].sum()
        if not day.empty else None
    )

    # KPI cards
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi_card(
            "Night Revenue",
            format_inr(revenue),
            "Platform net revenue",
            WHITE
        )

    with c2:
        kpi_card(
            "Pre-Fixed Contribution",
            format_inr(pre_fixed),
            "Before store operating costs",
            margin_color(pre_fixed)
        )

    with c3:
        kpi_card(
            "Night Store Cost",
            format_inr(fixed),
            "Allocated fixed operating cost",
            AMBER
        )

    with c4:
        kpi_card(
            "Night Contribution",
            format_inr(contribution),
            "After all modelled costs",
            margin_color(contribution)
        )

    st.divider()

    # Waterfall chart
    st.markdown("### The Profitability Autopsy")

    st.caption(
        "Trace every rupee from platform revenue "
        "to final contribution."
    )

    waterfall = go.Figure(
        go.Waterfall(
            measure=[
                "relative",
                "relative",
                "relative",
                "relative",
                "total"
            ],
            x=[
                "Net Revenue",
                "Rider Cost",
                "Packaging",
                "Store Cost",
                "Contribution"
            ],
            y=[
                revenue,
                -rider,
                -packaging,
                -fixed,
                0
            ],
            text=[
                format_inr(revenue),
                format_inr(-rider),
                format_inr(-packaging),
                format_inr(-fixed),
                format_inr(contribution)
            ],
            textposition="outside",
            connector={
                "line": {
                    "color": MUTED,
                    "dash": "dot"
                }
            },
            increasing={
                "marker": {"color": GREEN}
            },
            decreasing={
                "marker": {"color": RED}
            },
            totals={
                "marker": {
                    "color": margin_color(contribution)
                }
            }
        )
    )

    waterfall.update_layout(
        showlegend=False,
        yaxis_title="Amount (INR)"
    )

    st.plotly_chart(
        style_chart(waterfall, 440),
        use_container_width=True
    )

    st.divider()

    # Cost breakdown
    st.markdown("### Cost Anatomy")

    left, right = st.columns(2)

    cost_data = pd.DataFrame({
        "Cost": [
            "Rider",
            "Packaging",
            "Night Store"
        ],
        "Amount": [
            rider,
            packaging,
            fixed
        ]
    })

    with left:

        donut = px.pie(
            cost_data,
            names="Cost",
            values="Amount",
            hole=0.72,
            color="Cost",
            color_discrete_map={
                "Rider": PURPLE,
                "Packaging": GREEN,
                "Night Store": AMBER
            }
        )

        donut.update_traces(
            textinfo="percent",
            textposition="inside"
        )

        donut.add_annotation(
            text=format_inr(
                rider + packaging + fixed
            ),
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=22, color=WHITE)
        )

        st.plotly_chart(
            style_chart(donut, 380),
            use_container_width=True
        )

    with right:

        st.markdown("#### Cost per Night Order")

        for label, amount in [
            ("Rider Cost", rider),
            ("Packaging Cost", packaging),
            ("Store Operating Cost", fixed),
            ("Total Operating Cost",
             rider + packaging + fixed)
        ]:

            st.metric(
                label,
                f"₹{amount / n:,.2f}"
            )

    st.divider()

    # Hourly profitability
    st.markdown("### Midnight Profitability Map")

    st.caption(
        "Contribution per order by midnight hour, "
        "using the original fixed-cost allocation."
    )

    hourly = (
        night.groupby("order_hour")
        .agg(
            orders=("orders", "sum"),
            total_cm=("contribution_margin", "sum")
        )
        .reset_index()
    )

    hourly["cm_per_order"] = (
        hourly["total_cm"] / hourly["orders"]
    )

    hourly["hour"] = hourly["order_hour"].apply(
        lambda x: f"{int(x):02d}:00"
    )

    hourly["status"] = hourly[
        "cm_per_order"
    ].apply(
        lambda x: (
            "Profitable" if x >= 0 else "Loss-making"
        )
    )

    fig = px.bar(
        hourly,
        x="hour",
        y="cm_per_order",
        color="status",
        color_discrete_map={
            "Profitable": GREEN,
            "Loss-making": RED
        },
        hover_data=["orders", "total_cm"],
        text_auto=".2f",
        labels={
            "hour": "Hour (IST)",
            "cm_per_order": "Contribution / Order (₹)"
        }
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color=MUTED
    )

    st.plotly_chart(
        style_chart(fig, 380),
        use_container_width=True
    )

    st.divider()

    # Break-even analysis
    st.markdown("### Road to Break-even")

    variable_cm = pre_fixed / n

    if variable_cm > 0:

        import math

        required_orders = math.ceil(
            fixed / variable_cm
        )

        additional_orders = max(
            required_orders - n, 0
        )

        required_growth = (
            additional_orders / n * 100
        )

        b1, b2, b3 = st.columns(3)

        with b1:
            kpi_card(
                "Current Night Orders",
                f"{n:,}",
                "Selected period",
                PURPLE
            )

        with b2:
            kpi_card(
                "Break-even Orders",
                f"{required_orders:,}",
                "Estimated required volume",
                AMBER
            )

        with b3:
            kpi_card(
                "Required Demand Growth",
                f"{required_growth:.2f}%",
                f"{additional_orders:,} additional orders",
                RED if additional_orders else GREEN
            )

    else:

        st.warning(
            "Additional demand alone cannot achieve "
            "break-even because pre-fixed contribution "
            "per order is non-positive."
        )

    st.caption(
        "Break-even scenario assumes unchanged allocated "
        "fixed costs and constant pre-fixed contribution "
        "per order. This is a scenario, not a forecast."
    )

    st.divider()

    # Financial signal
    st.markdown("### Financial Signal")

    if contribution < 0:

        insight_panel(
            "PROFITABILITY ALERT",
            f"Night operations lose ₹{abs(night_cm):.2f} "
            f"per order after allocated operating costs. "
            f"Total contribution is "
            f"{format_inr(contribution)}. "
            "Evaluate store utilization and delivery "
            "subsidies before expanding operations."
        )

    else:

        insight_panel(
            "POSITIVE CONTRIBUTION",
            f"The selected night segment generates "
            f"₹{night_cm:.2f} contribution per order."
        )

    if day_cm is not None:

        st.caption(
            f"Day contribution per order: ₹{day_cm:.2f} | "
            f"Night contribution per order: ₹{night_cm:.2f}"
        )

    st.caption(
        "All metrics respond to global filters. "
        "Fixed costs retain their original allocation. "
        "Filtered costs are not necessarily avoidable costs."
    )