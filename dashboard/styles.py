import streamlit as st


def apply_styles():

    st.markdown(
        """
        <style>

        .block-container {
          padding-top: 3.5rem;
          padding-bottom: 2rem;
          max-width: 1500px;
        }

        [data-testid="stSidebar"] {
            background: #131D30;
            border-right: 1px solid #263247;
        }

        h1, h2, h3 {
            letter-spacing: -0.8px;
        }

        .eyebrow {
            color: #A78BFA;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
            margin-bottom: 8px;
        }

        .kpi-card {
            background: linear-gradient(
                145deg, #172238, #101827
            );
            border: 1px solid #263247;
            border-radius: 14px;
            padding: 20px;
            min-height: 135px;
            margin-bottom: 12px;
        }

        .kpi-label {
            color: #94A3B8;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 1.2px;
            text-transform: uppercase;
        }

        .kpi-value {
            font-size: clamp(22px, 2.5vw, 32px);
            font-weight: 750;
            margin-top: 10px;
            margin-bottom: 6px;
            letter-spacing: -1px;
        }

        .kpi-caption {
            color: #94A3B8;
            font-size: 12px;
        }

        .insight-panel {
            background: #131D30;
            border: 1px solid #263247;
            border-left: 4px solid #A78BFA;
            border-radius: 10px;
            padding: 20px;
            margin: 12px 0;
        }

        .insight-label {
            color: #A78BFA;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.5px;
            margin-bottom: 8px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )