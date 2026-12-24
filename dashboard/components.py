from html import escape

import streamlit as st


# Dashboard color palette
PURPLE = "#A78BFA"
GREEN = "#2DD4BF"
RED = "#FB7185"
AMBER = "#FBBF24"
WHITE = "#F1F5F9"
MUTED = "#94A3B8"
BACKGROUND = "#090F1D"
SURFACE = "#131D30"


def format_inr(value):

    sign = "-" if value < 0 else ""
    value = abs(value)

    if value >= 1e7:
        return f"{sign}₹{value / 1e7:.2f} Cr"

    if value >= 1e5:
        return f"{sign}₹{value / 1e5:.2f} L"

    if value >= 1e3:
        return f"{sign}₹{value / 1e3:.2f} K"

    return f"{sign}₹{value:,.2f}"


def kpi_card(label, value, caption="", color=WHITE):

    html = (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{escape(str(label))}</div>'
        f'<div class="kpi-value" style="color:{color};">'
        f'{escape(str(value))}</div>'
        f'<div class="kpi-caption">{escape(str(caption))}</div>'
        f'</div>'
    )

    st.markdown(html, unsafe_allow_html=True)

def insight_panel(label, message):

    html = (
        f'<div class="insight-panel">'
        f'<div class="insight-label">{escape(str(label))}</div>'
        f'<div style="color:#E2E8F0;font-size:15px;">'
        f'{escape(str(message))}</div>'
        f'</div>'
    )

    st.markdown(html, unsafe_allow_html=True)

def margin_color(value):

    if value > 0:
        return GREEN

    if value < 0:
        return RED

    return MUTED


def style_chart(fig, height=380):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color=WHITE,
            family="Arial"
        ),
        height=height,
        margin=dict(
            l=20,
            r=20,
            t=45,
            b=20
        ),
        legend=dict(
            orientation="h",
            y=-0.18
        ),
        hoverlabel=dict(
            bgcolor=SURFACE,
            font_color=WHITE
        )
    )

    fig.update_xaxes(
        gridcolor="#263247",
        zerolinecolor="#475569"
    )

    fig.update_yaxes(
        gridcolor="#263247",
        zerolinecolor="#475569"
    )

    return fig