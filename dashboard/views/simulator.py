import math
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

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


def render(filtered):

    st.subheader("Decision Simulator")

    st.caption(
        "Design a path to profitable midnight operations."
    )

    night = filtered.loc[
        filtered["hour_band"] == "Night"
    ].copy()

    if night.empty:
        st.warning(
            "Select Night in the Hour Band filter "
            "to run the simulator."
        )
        return

    # 1. Baseline economics

    base_orders = int(night["orders"].sum())

    base_cm = night["contribution_margin"].sum()

    base_fixed = night["night_store_cost"].sum()

    base_rider = night["rider_cost_per_order"].sum() / base_orders

    base_variable_cm = (
        base_cm + base_fixed
    ) / base_orders

    st.caption(
        "Baseline reflects the current sidebar selection."
    )

    # 2. Strategy presets

    st.markdown("### Strategy Playbook")

    presets = {
        "Custom Scenario": (0, 0, 0, 0),
        "Demand Expansion": (45, 0, 0, 0),
        "Delivery Fee Recovery": (0, 25, 0, 0),
        "Operational Efficiency": (0, 0, 10, 20),
        "Balanced Recovery": (15, 10, 5, 15)
    }

    strategy = st.selectbox(
        "Choose a business strategy",
        list(presets.keys())
    )

    if (
        st.session_state.get("last_strategy")
        != strategy or any(k not in st.session_state for k in
                          ["sim_growth", "sim_fee", "sim_rider", "sim_fixed"])
    ):

        values = presets[strategy]

        st.session_state["sim_growth"] = values[0]
        st.session_state["sim_fee"] = values[1]
        st.session_state["sim_rider"] = values[2]
        st.session_state["sim_fixed"] = values[3]

        st.session_state["last_strategy"] = strategy

    st.divider()

    # 3. Scenario controls

    st.subheader("Scenario Controls")

    left, right = st.columns(2)

    with left:

        growth = st.slider(
            "Night demand change (%)",
            min_value=-30,
            max_value=100,
            step=5,
            key="sim_growth"
        )

        fee = st.slider(
            "Additional delivery fee per order (₹)",
            min_value=0,
            max_value=40,
            step=1,
            key="sim_fee"
        )

    with right:

        rider = st.slider(
            "Rider cost savings per order (₹)",
            min_value=0,
            max_value=20,
            step=1,
            key="sim_rider"
        )

        fixed_reduction = st.slider(
            "Night fixed-cost reduction (%)",
            min_value=0,
            max_value=50,
            step=5,
            key="sim_fixed"
        )

    rider = min(rider, base_rider)

    # 4. Scenario calculations

    projected_orders = round(
        base_orders * (1 + growth / 100)
    )

    projected_variable_cm = (
        base_variable_cm + fee + rider
    )

    projected_fixed = (
        base_fixed * (1 - fixed_reduction / 100)
    )

    projected_cm = (
        projected_orders * projected_variable_cm
        - projected_fixed
    )

    projected_cm_per_order = (
        projected_cm / projected_orders
    )

    improvement = projected_cm - base_cm

    break_even_orders = (
        math.ceil(
            projected_fixed / projected_variable_cm
        )
        if projected_variable_cm > 0
        else None
    )

    st.divider()

    # 5. Projected business impact

    st.subheader("Projected Business Impact")

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi_card(
            "Baseline Contribution",
            format_inr(base_cm),
            "Current operating model",
            margin_color(base_cm)
        )

    with c2:
        kpi_card(
            "Simulated Contribution",
            format_inr(projected_cm),
            "Under selected assumptions",
            margin_color(projected_cm)
        )

    with c3:
        kpi_card(
            "Contribution Improvement",
            format_inr(improvement),
            "Change from baseline",
            margin_color(improvement)
        )

    c4, c5, c6 = st.columns(3)

    with c4:
        kpi_card(
            "Projected Night Orders",
            f"{projected_orders:,}",
            "Scenario demand",
            PURPLE
        )

    with c5:
        kpi_card(
            "Projected Margin / Order",
            f"₹{projected_cm_per_order:,.2f}",
            "After operating costs",
            margin_color(projected_cm_per_order)
        )

    with c6:
        kpi_card(
            "Break-even Orders",
            (
                f"{break_even_orders:,}"
                if break_even_orders is not None
                else "Not achievable"
            ),
            "Required under scenario economics",
            AMBER
        )

    st.divider()

    # 6. Profitability comparison

    st.subheader("The Recovery Path")

    comparison = pd.DataFrame({
        "Scenario": [
            "Current Model",
            "Simulated Model"
        ],
        "Contribution": [
            base_cm,
            projected_cm
        ]
    })

    fig = go.Figure(
        go.Bar(
            x=comparison["Scenario"],
            y=comparison["Contribution"],
            marker_color=[
                margin_color(base_cm),
                margin_color(projected_cm)
            ],
            text=[
                format_inr(base_cm),
                format_inr(projected_cm)
            ],
            textposition="outside",
            cliponaxis=False
        )
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color=MUTED
    )

    fig.update_yaxes(
        title="Total Contribution (INR)"
    )

    st.plotly_chart(
        style_chart(fig, height=380),
        use_container_width=True
    )

    st.divider()

    # 7. Contribution recovery waterfall

    st.subheader("What Drives the Recovery?")

    demand_impact = (
        projected_orders - base_orders
    ) * base_variable_cm

    fee_impact = projected_orders * fee

    rider_impact = projected_orders * rider

    fixed_impact = base_fixed - projected_fixed

    fig = go.Figure(
        go.Waterfall(
            measure=[
                "absolute",
                "relative",
                "relative",
                "relative",
                "relative",
                "total"
            ],
            x=[
                "Baseline",
                "Demand",
                "Delivery Fee",
                "Rider Savings",
                "Fixed Savings",
                "Final CM"
            ],
            y=[
                base_cm,
                demand_impact,
                fee_impact,
                rider_impact,
                fixed_impact,
                0
            ],
            text=[
                format_inr(base_cm),
                format_inr(demand_impact),
                format_inr(fee_impact),
                format_inr(rider_impact),
                format_inr(fixed_impact),
                format_inr(projected_cm)
            ],
            textposition="outside",
            increasing={
                "marker": {"color": GREEN}
            },
            decreasing={
                "marker": {"color": RED}
            },
            totals={
                "marker": {"color": PURPLE}
            },
            connector={
                "line": {"color": MUTED}
            }
        )
    )

    fig.update_yaxes(
        title="Contribution (INR)"
    )

    st.plotly_chart(
        style_chart(fig, height=400),
        use_container_width=True
    )

    st.divider()

    # 8. Sensitivity heatmap

    st.subheader("The Profitability Frontier")

    st.caption(
        "Explore combinations of demand growth and "
        "fixed-cost savings. Delivery fee and rider "
        "savings follow the selected scenario."
    )

    growth_levels = np.arange(-30, 101, 10)

    reduction_levels = np.arange(0, 51, 5)

    matrix = []

    for reduction in reduction_levels:

        row = []

        for demand in growth_levels:

            orders = round(
                base_orders * (1 + demand / 100)
            )

            fixed = (
                base_fixed * (1 - reduction / 100)
            )

            contribution = (
                orders * projected_variable_cm
                - fixed
            )

            row.append(contribution / 100000)

        matrix.append(row)

    matrix = np.array(matrix)

    limit = max(
        abs(matrix.min()),
        abs(matrix.max()),
        0.01
    )

    fig = go.Figure(
        go.Heatmap(
            z=matrix,
            x=growth_levels,
            y=reduction_levels,
            colorscale=[
                [0, RED],
                [0.5, "#131D30"],
                [1, GREEN]
            ],
            zmin=-limit,
            zmax=limit,
            text=np.round(matrix, 1),
            texttemplate="%{text}",
            colorbar=dict(
                title="CM (₹ L)"
            ),
            hovertemplate=(
                "Demand change: %{x}%"
                "<br>Fixed savings: %{y}%"
                "<br>Contribution: ₹%{z:.2f} L"
                "<extra></extra>"
            )
        )
    )

    fig.update_xaxes(
        title="Night Demand Change (%)"
    )

    fig.update_yaxes(
        title="Fixed-Cost Reduction (%)"
    )

    st.plotly_chart(
        style_chart(fig, height=480),
        use_container_width=True
    )

    st.caption(
        "Red indicates negative contribution. "
        "Teal indicates positive contribution. "
        "Values are in lakh INR."
    )

    st.divider()

    # 9. Dynamic decision signal

    st.subheader("Strategic Decision Signal")

    if projected_cm > 0:

        insight_panel(
            "PROFITABLE SCENARIO",
            f"The selected assumptions produce "
            f"{format_inr(projected_cm)} in contribution. "
            "Validate operational feasibility and customer "
            "response before implementing the strategy."
        )

    elif projected_cm == 0:

        insight_panel(
            "BREAK-EVEN SCENARIO",
            "The selected assumptions cover modeled "
            "operating costs without generating surplus."
        )

    elif improvement > 0:

        insight_panel(
            "RECOVERY IN PROGRESS",
            f"Contribution improves by "
            f"{format_inr(improvement)}, but a loss of "
            f"{format_inr(abs(projected_cm))} remains. "
            "Further revenue or cost optimization is required."
        )

    else:

        insight_panel(
            "LOSS-MAKING SCENARIO",
            "The selected operating model remains "
            "unprofitable. Reconsider demand assumptions, "
            "delivery subsidies and store operating costs."
        )

    if projected_cm < 0:

        additional_fee = (
            abs(projected_cm) / projected_orders
        )

        st.caption(
            f"Remaining break-even gap: "
            f"₹{additional_fee:.2f} additional "
            "contribution per projected order."
        )

    # 10. Export scenario

    scenario = pd.DataFrame({
        "Metric": [
            "Baseline orders",
            "Demand change (%)",
            "Additional delivery fee",
            "Rider savings per order",
            "Fixed-cost reduction (%)",
            "Projected orders",
            "Baseline contribution",
            "Projected contribution",
            "Contribution improvement",
            "Projected margin per order",
            "Break-even orders"
        ],
        "Value": [
            base_orders,
            growth,
            fee,
            rider,
            fixed_reduction,
            projected_orders,
            base_cm,
            projected_cm,
            improvement,
            projected_cm_per_order,
            break_even_orders
        ]
    })

    st.download_button(
        "Download Scenario Analysis",
        data=scenario.to_csv(index=False),
        file_name="night_owl_scenario.csv",
        mime="text/csv"
    )

    st.divider()

    with st.expander("Model assumptions and limitations"):

        st.markdown("""
        - This is sensitivity analysis, not a demand forecast.
        - Average basket economics remain unchanged.
        - Additional delivery fees are assumed to be retained.
        - Demand response to pricing is not estimated.
        - Rider savings may affect service quality.
        - Fixed-cost savings must be operationally achievable.
        - Capacity constraints are not modeled.
        - Filtered fixed costs retain their original allocation.
        - Experiment-group allocations do not represent
          independently avoidable store costs.
        """)