# 🦉 Zippto Night Owl Intelligence
### Business Intelligence | Data Analytics | Experimentation | Unit Economics

[![Python](https://img.shields.io/badge/Python-3.13-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Data-Pandas-150458)](https://pandas.pydata.org/)
[![Status](https://img.shields.io/badge/Status-Completed-success)]()

**An end-to-end business intelligence project investigating whether midnight grocery delivery creates sustainable growth or destroys profitability.**

🌐 **Live Dashboard:** [Night Owl Intelligence](https://zippto-night-owl-intelligence06.streamlit.app/)

📊 **Final Analytical Report:** [Zippto Final Report](reports/Zippto_Final_Report.pdf)

---

## 1. Executive Summary

Zippto is a 10-minute grocery delivery platform that introduced midnight-to-4 AM delivery across four Indian cities.

The initiative created a business debate:

- **Finance:** Night operations are consuming cash.
- **Growth:** Night delivery creates recurring customer habits.

This project investigates the debate using approximately 300,000 raw order records, customer information, delivery data, promotional experiments, refund records, and operating cost data.

The objective is to determine whether night operations should be expanded, restructured, or discontinued.

### Business Recommendation

**Continue selectively, restructure operations, and pause blanket expansion.**

Night demand demonstrates meaningful repeat behaviour, but negative unit economics make unrestricted growth financially unattractive.

---

## 2. Key Business Findings

| Metric | Result |
|---|---:|
| Cleaned delivered orders | 173,726 |
| Night orders | 29,343 |
| Night demand share | 16.89% |
| Night repeat rate | 85.72% |
| Night AOV | ₹475.08 |
| Day AOV | ₹575.30 |
| Night contribution/order | -₹21.52 |
| Day contribution/order | +₹97.17 |
| Night contribution | -₹6.32 lakh |
| Worst night-profitability city | Hyderabad |

### City-level Profitability

| City | Night Margin / Order |
|---|---:|
| Hyderabad | -₹52.14 |
| Gurugram | -₹50.65 |
| Mumbai | -₹9.41 |
| Bengaluru | -₹1.77 |

**Key insight:** Bengaluru has the least negative night contribution per order, while Hyderabad has the weakest night unit economics.

---

## 3. Project Objectives

The analysis addresses seven major business requirements:

1. **Data Quality:** Identify duplicates, inconsistent city names, mixed UTC/IST timestamps, refunds, and test orders.
2. **Unit Economics:** Calculate contribution margins after discounts, rider costs, packaging, and night store operating costs.
3. **Business Questions:** Answer all 12 questions using reproducible analytical queries.
4. **Experiment Analysis:** Evaluate free-delivery treatment versus control, including randomisation, statistical significance, confidence intervals, and novelty effects.
5. **Interactive Dashboard:** Build a decision-focused business intelligence application.
6. **CFO Decision Memo:** Translate analytical findings into an actionable business recommendation.
7. **AI Judgment:** Document where AI assisted, how outputs were validated, and where AI-generated suggestions required correction.

---

## 4. Interactive Dashboard

**Explore the live application:**

[Launch Night Owl Intelligence →](https://zippto-night-owl-intelligence06.streamlit.app/)

The Streamlit dashboard includes:

- Executive Overview
- Demand Intelligence
- Unit Economics
- City Performance
- Experiment Lab
- Decision Simulator
- Ask the Data

### Dashboard Features

- City-level filtering
- Day versus night comparisons
- Project-week filtering
- Experiment-group filtering
- Contribution margin analysis
- Customer repeat behaviour
- Delivery performance
- Interactive charts and tables
- Business question and answer interface

The dashboard uses aggregated public datasets rather than exposing individual customer or order records.

---

## 5. Experiment Analysis

The project evaluates a randomised free-delivery experiment.

The analysis examines:

- Treatment and control group balance
- Conversion
- Orders per assigned user
- Average order value
- Contribution margin
- Statistical significance
- Confidence intervals
- Weekly treatment effects and novelty decay

### Important Findings

The treatment group initially showed higher night ordering frequency, but the incremental effect weakened over subsequent weeks.

AOV difference was approximately ₹0.99, with a 95% confidence interval of -₹4.23 to ₹6.30.

The AOV difference was not statistically significant at the 5% level.

The analysis therefore distinguishes early promotional response from sustained incremental customer behaviour.

---

## 6. Bonus Analysis

### B1. Daytime Spillover

Investigated whether customers using night delivery also generate additional daytime demand.

| Metric | Result |
|---|---:|
| Night users | 8,968 |
| Day-only users | 28,612 |
| Night users' average day orders | 3.4391 |
| Day-only users' average day orders | 3.9683 |
| Difference in day orders/user | -0.5292 |
| Relative difference | -13.34% |

Night users showed fewer daytime orders than day-only users.

This is an observational comparison and should not be interpreted as proof that night usage causes lower daytime demand.

### B2. Four-Week Night Demand Forecast

A linear trend model was developed using eight observed weekly night-order totals.

- Historical trend slope: -51.61 orders/week
- R-squared: 0.7051

| Forecast Week | Expected Night Orders | 95% Prediction Interval |
|---|---:|---:|
| 17 | 3,436 | 3,161–3,710 |
| 18 | 3,384 | 3,090–3,678 |
| 19 | 3,332 | 3,017–3,648 |
| 20 | 3,281 | 2,941–3,621 |

The forecast indicates a declining demand trend.

**Limitation:** Only eight weekly observations were available. The forecast is directional, not a definitive prediction.

---

## 7. Technology Stack

| Technology | Application |
|---|---|
| Python | Data analysis and processing |
| Pandas | Data cleaning and transformation |
| NumPy | Numerical calculations |
| SciPy | Statistical testing |
| Matplotlib | Analytical visualisations |
| Plotly | Interactive dashboard charts |
| Streamlit | Dashboard development |
| SQL | Analytical queries |
| Jupyter Notebook | Reproducible analysis |
| Git & GitHub | Version control and documentation |

---

## 8. Repository Structure

```text
Zippto-Night-Owl/
│
├── .streamlit/
│
├── dashboard/
│   ├── app.py
│   ├── components.py
│   ├── styles.py
│   ├── prepare_dashboard_data.py
│   ├── prepare_public_dashboard.py
│   └── views/
│       ├── city.py
│       ├── demand.py
│       ├── economics.py
│       ├── experiment.py
│       └── simulator.py
│
├── data/
│   ├── cleaned/
│   │   ├── business_answers.csv
│   │   ├── data_quality_audit.csv
│   │   ├── profitability_summary.csv
│   │   ├── refund_rate_summary.csv
│   │   └── experiment analysis and validation outputs
│   │
│   └── dashboard/
│       ├── public_customer_stats.parquet
│       ├── public_hourly.parquet
│       └── public_stores.parquet
│
├── notebooks/
│   ├── 01_data_quality.ipynb
│   ├── 02_unit_economics.ipynb
│   ├── 03_business_questions.ipynb
│   ├── 04_experiment_analysis.ipynb
│   └── 05_bonus_analysis.ipynb
│
├── reports/
│   ├── AI_Judgment.md
│   ├── Bonus_Analysis.md
│   ├── CFO_Memo.md
│   ├── Zippto_Final_Report.pdf
│   ├── daytime_spillover.csv
│   ├── daytime_spillover.png
│   ├── night_demand_forecast.csv
│   └── night_demand_forecast.png
│
├── sql/
│   └── .gitkeep
│
├── .gitignore
├── requirements.txt
└── README.md

**Note:** The SQL directory is reserved for future SQL queries. The current analytical implementation is documented in the Python notebooks.
```

---

## 9. Run Locally

### Prerequisites

- Python 3.10 or later
- Git
- pip

### Step 1: Clone the repository

```bash
git clone https://github.com/soumyagupta0624/Zippto-Night-Owl.git

cd Zippto-Night-Owl
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Launch the dashboard

```bash
streamlit run dashboard/app.py
```

The application will open in your browser.

---

## 10. Project Deliverables

| Deliverable | Location |
|---|---|
| Source code | GitHub repository |
| Data quality analysis | `notebooks/01_data_quality.ipynb` |
| Unit economics | `notebooks/02_unit_economics.ipynb` |
| 12 business questions | `notebooks/03_business_questions.ipynb` |
| Experiment analysis | `notebooks/04_experiment_analysis.ipynb` |
| Bonus analysis | `notebooks/05_bonus_analysis.ipynb` |
| Final report | `reports/Zippto_Final_Report.pdf` |
| CFO memo | `reports/CFO_Memo.md` |
| AI judgment | `reports/AI_Judgment.md` |
| Live dashboard | [Streamlit Application](https://zippto-night-owl-intelligence06.streamlit.app/) |

---

## 11. Limitations and Considerations

- Historical observations do not guarantee future demand.
- Promotional experiments may have novelty and behavioural effects.
- Statistical significance does not automatically imply commercial significance.
- Customer-level observational comparisons do not establish causality.
- Forecast uncertainty is high with only eight weekly observations.
- Contribution margin depends on the completeness and accuracy of allocated operating costs.

All recommendations should be evaluated alongside operational capacity and financial constraints.

---

## 12. Final Conclusion

Night delivery creates a recurring customer segment, but recurring demand alone does not establish economic viability.

The analysis highlights a substantial gap between daytime and nighttime contribution margins.

The appropriate business response is not simply to maximise night orders. It is to improve the economics of night operations, optimise city-level execution, reconsider promotional subsidies, and monitor sustainable customer behaviour.

**The central lesson: Growth should be measured by profitable customer behaviour, not order volume alone.**

---

### Project Information

**Project:** Zippto Night Owl Intelligence  
**Domain:** Business Intelligence & Data Analytics  
**Application:** Streamlit  
**Repository:** [GitHub – Zippto Night Owl](https://github.com/soumyagupta0624/Zippto-Night-Owl)  
**Dashboard:** [Live Application](https://zippto-night-owl-intelligence06.streamlit.app/)

*Developed as an end-to-end data analytics and business decision-making project.*