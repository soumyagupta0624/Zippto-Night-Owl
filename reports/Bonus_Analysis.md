# Zippto Night Owl — Bonus Analysis

## B1. Daytime Spillover

Night users: 8,968  
Day-only users: 28,612

Average daytime orders per customer:
- Night users: 3.4391
- Day-only users: 3.9683

Difference: -0.5292 orders per customer  
Relative difference: -13.34%  
Welch's t-test p-value: 5.98e-47  
95% bootstrap confidence interval: [-0.6018, -0.4581]

Interpretation: Night users placed significantly fewer daytime orders than day-only users. This is an observational comparison and does not establish causation.

## B2. Four-Week Night Demand Forecast

Historical weekly night orders (weeks 9–16): 3,946, 3,766, 3,791, 3,560, 3,538, 3,637, 3,567, 3,538.

Linear trend slope: -51.61 orders/week.  
R-squared: 0.7051.

| Week | Forecast | 95% prediction interval |
|---|---:|---:|
| 17 | 3,436 | 3,161–3,710 |
| 18 | 3,384 | 3,090–3,678 |
| 19 | 3,332 | 3,017–3,648 |
| 20 | 3,281 | 2,941–3,621 |

The forecast indicates a declining night-demand trend. The four-week moving-average baseline is approximately 3,570 orders per week.

Limitations: The forecast uses only eight weekly observations and assumes a linear trend. Results should be treated as directional rather than definitive.