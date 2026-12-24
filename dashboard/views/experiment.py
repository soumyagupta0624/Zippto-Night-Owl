import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from components import (
    kpi_card,
    insight_panel,
    style_chart,
    PURPLE,
    GREEN,
    RED,
    AMBER,
    WHITE,
    MUTED
)


def render():

    st.subheader("Experiment Lab")

    st.caption(
        "Did free delivery create profitable demand?"
    )

    st.info(
        "Full experiment population: 42,000 assigned customers. "
        "This page uses validated M4 results and is independent "
        "of the sidebar filters."
    )

    # 1. Experiment KPIs

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi_card(
            "Night Order Lift",
            "+14.85%",
            "Statistically significant",
            GREEN
        )

    with c2:
        kpi_card(
            "Incremental Night CM",
            "-₹2.63 L",
            "Before shared fixed costs",
            RED
        )

    with c3:
        kpi_card(
            "Conversion Difference",
            "+0.35 pp",
            "Not statistically significant",
            AMBER
        )

    with c4:
        kpi_card(
            "AOV Change",
            "+0.21%",
            "Descriptive comparison",
            WHITE
        )

    st.divider()

    # 2. Growth vs Profitability

    st.subheader("The Cost of Growth")

    st.caption(
        "Free delivery increased ordering frequency "
        "but reduced contribution per assigned customer."
    )

    comparison = pd.DataFrame({
        "Group": ["Control", "Free Delivery"],
        "Orders per User": [0.650129, 0.746706],
        "Contribution per User": [40.298440, 27.821053]
    })

    left, right = st.columns(2)

    colors = {
        "Control": MUTED,
        "Free Delivery": PURPLE
    }

    with left:

        fig = px.bar(
            comparison,
            x="Group",
            y="Orders per User",
            color="Group",
            color_discrete_map=colors,
            text="Orders per User",
            title="Night Orders per Assigned User"
        )

        fig.update_traces(
            texttemplate="%{y:.3f}",
            textposition="outside"
        )

        fig.update_layout(showlegend=False)
        fig.update_yaxes(range=[0, 0.9])

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with right:

        fig = px.bar(
            comparison,
            x="Group",
            y="Contribution per User",
            color="Group",
            color_discrete_map={
                "Control": GREEN,
                "Free Delivery": RED
            },
            text="Contribution per User",
            title="Night Pre-Fixed CM per Assigned User"
        )

        fig.update_traces(
            texttemplate="₹%{y:.2f}",
            textposition="outside"
        )

        fig.update_layout(showlegend=False)
        fig.update_yaxes(range=[0, 48])

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    st.divider()

    # 3. Statistical Confidence

    st.subheader("Beyond the Average")

    st.caption(
        "Estimated treatment effects with individual "
        "95% confidence intervals."
    )

    effects = pd.DataFrame({
        "Metric": [
            "Night CM / User",
            "Day CM / User",
            "Total CM / User"
        ],
        "Effect": [
            -12.477387,
            5.012357,
            -7.465030
        ],
        "Lower": [
            -14.1554,
            -1.068733,
            -13.772105
        ],
        "Upper": [
            -10.7993,
            11.093446,
            -1.157954
        ],
        "Color": [RED, AMBER, RED]
    })

    fig = go.Figure()

    for _, row in effects.iterrows():

        fig.add_trace(
            go.Scatter(
                x=[row["Effect"]],
                y=[row["Metric"]],
                mode="markers",
                marker=dict(
                    size=14,
                    color=row["Color"]
                ),
                error_x=dict(
                    type="data",
                    symmetric=False,
                    array=[
                        row["Upper"] - row["Effect"]
                    ],
                    arrayminus=[
                        row["Effect"] - row["Lower"]
                    ],
                    thickness=2,
                    width=7
                ),
                hovertemplate=(
                    "Effect: ₹%{x:.2f}"
                    "<extra></extra>"
                ),
                showlegend=False
            )
        )

    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color=MUTED
    )

    fig.update_xaxes(
        title="Incremental Contribution per User (INR)"
    )

    st.plotly_chart(
        style_chart(fig, height=320),
        use_container_width=True
    )

    insight_panel(
        "STATISTICAL SIGNAL",
        "Night contribution declined significantly. "
        "Daytime contribution showed no statistically "
        "significant improvement. The combined effect "
        "remained negative at the individual 5% test level."
    )

    st.divider()

    # 4. Daytime Spillover

    st.subheader("The Spillover Effect")

    st.caption(
        "Did additional daytime contribution compensate "
        "for the midnight losses?"
    )

    fig = go.Figure(
        go.Waterfall(
            measure=[
                "relative",
                "relative",
                "total"
            ],
            x=[
                "Night Impact",
                "Day Impact",
                "Combined Impact"
            ],
            y=[
                -12.477387,
                5.012357,
                0
            ],
            text=[
                "-₹12.48",
                "+₹5.01",
                "-₹7.47"
            ],
            textposition="outside",
            decreasing={
                "marker": {"color": RED}
            },
            increasing={
                "marker": {"color": GREEN}
            },
            totals={
                "marker": {"color": RED}
            },
            connector={
                "line": {"color": MUTED}
            }
        )
    )

    fig.update_yaxes(
        title="Contribution Impact per User (INR)"
    )

    st.plotly_chart(
        style_chart(fig, height=380),
        use_container_width=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi_card(
            "Estimated Extra Night Orders",
            "2,038",
            "Adjusted for assignment size",
            GREEN
        )

    with c2:
        kpi_card(
            "Combined Financial Impact",
            "-₹1.57 L",
            "Day + night, before shared fixed costs",
            RED
        )

    with c3:
        kpi_card(
            "Combined Impact P-value",
            "0.0204",
            "Individual statistical test",
            AMBER
        )

    st.divider()

    # 5. Experiment Scorecard

    st.subheader("Experiment Scorecard")

    scorecard = pd.DataFrame({
        "Metric": [
            "Assigned Customers",
            "Night Conversion",
            "Night Orders / User",
            "Night AOV",
            "Night Pre-Fixed CM / User",
            "Day Orders / User",
            "Combined Pre-Fixed CM / User"
        ],
        "Control": [
            "20,902",
            "21.18%",
            "0.6501",
            "₹474.54",
            "₹40.30",
            "3.4213",
            "₹371.84"
        ],
        "Free Delivery": [
            "21,098",
            "21.53%",
            "0.7467",
            "₹475.54",
            "₹27.82",
            "3.4539",
            "₹364.37"
        ],
        "Evidence": [
            "Assignment counts",
            "Not significant",
            "Significant increase",
            "Descriptive only",
            "Significant decline",
            "Not significant",
            "Significant decline"
        ]
    })

    st.dataframe(
        scorecard,
        hide_index=True,
        use_container_width=True
    )

    st.divider()

    # 6. Decision

    st.subheader("Experiment Verdict")

    insight_panel(
        "DO NOT SCALE BLANKET FREE DELIVERY",
        "The promotion increased night orders by 14.85% "
        "but reduced night contribution by an estimated "
        "₹2.63 lakh. Even after including daytime "
        "spillover, estimated contribution declined "
        "by ₹1.57 lakh."
    )

    insight_panel(
        "NEXT EXPERIMENT",
        "Test targeted delivery discounts, minimum basket "
        "thresholds and selective customer incentives. "
        "Use incremental contribution per assigned "
        "customer as the primary success metric."
    )

    st.caption(
        "Source: M4 validated experiment analysis. "
        "Intent-to-treat population includes zero-order "
        "customers. Financial impact assumes unchanged "
        "shared fixed operating costs. Confidence intervals "
        "and p-values are not adjusted for multiple testing."
    )