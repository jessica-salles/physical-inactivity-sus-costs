# Physical inactivity and hospital costs in Brazil's public health system

**A learning project combining epidemiology, public finance and public health data**

> This project is for learning purposes and for showing how I approach a public health policy question. It applies a published method (the population attributable fraction) to recent public data. It is **not an official estimate**, and the "attributable" share is a **model-based estimate** that depends on relative risks from other studies. It makes **no causal claims** of its own. Only SUS hospital costs are included.

## Questions

1. How much does the SUS spend on hospitalizations of adults aged 40+ for seven chronic diseases linked to physical inactivity, and how has this changed after inflation?
2. Which diseases and states account for most of the spending?
3. What share of this spending can be attributed to physical inactivity?
4. If Brazil reached the WHO 2030 target for physical activity, what change would the method suggest?

## Data

| Source | What |
|---|---|
| DATASUS, SIH/SUS (TabNet) | Hospitalizations and amount paid, adults 40+, 2015–2025: diabetes, hypertension, heart attack, other ischemic heart disease, stroke, colon cancer and breast cancer |
| Vigitel 2024 (Brazilian Ministry of Health) | Share of adults with insufficient physical activity |
| Katzmarzyk et al. (2022) | Relative risk of each disease for inactive people |
| IBGE | Population projections (revision 2024) and inflation (IPCA) |

## What I did

1. **Cleaning.** Tidied the TabNet exports, removing chapter and total rows and keeping only complete years ([`src/prepare_data.py`](src/prepare_data.py)).
2. **Inflation adjustment.** Converted spending to 2025 prices using the IPCA.
3. **Population rates.** Calculated spending per 1,000 adults aged 40+ in each state.
4. **Attributable fraction.** Used two inactivity scenarios to show how sensitive the result is.
5. **Policy scenario.** Applied the WHO target of a 15% relative reduction in inactivity by 2030.
6. **Dashboard.** Reshaped the results into three tables ([`src/prepare_dashboard_data.py`](src/prepare_dashboard_data.py)) and built an interactive dashboard in Tableau Public.

## Main results

- **Spending growth:** spending went from R$ 1.48 billion (2015) to R$ 3.32 billion (2025). In 2025 prices, that is real growth of about 36%, close to the 32% growth in hospitalizations.
- **Heart disease:** it accounts for about 70% of the amount.
- **States:** spending per adult aged 40+ varies about five-fold between states, which likely reflects the supply of hospital services.
- **Attributable to inactivity:** about **R$ 185 to 216 million** in 2025 (about 6% of the amount).
- **WHO target:** reaching it would correspond to about **R$ 28 to 32 million less per year** in these hospital costs.

![Spending attributable to physical inactivity by disease](reports/figures/attributable_by_disease.png)

## Interactive dashboard

**[Open the dashboard in Tableau Public](https://public.tableau.com/app/profile/jessica.salles.henrique/viz/physical-inactivity-sus-costs/Dashboard1)**

It shows the spending trend, spending per 1,000 adults aged 40+ by state, spending by disease, and the amount linked to inactivity, with a filter to choose the inactivity scenario. The numbers match the notebook. The tables behind it, and what each column means, are in [`dashboard/`](dashboard/).

## What I learned

- **Following an existing method** and explaining why my result differs from earlier estimates. Here the difference comes mainly from the inactivity measure used.
- **Sensitivity analysis.** The inputs drive the result, so I show a range instead of a single number.
- **Real versus nominal values.** Nominal spending more than doubled, while real spending grew about a third.
- **Building a dashboard.** Choosing a chart for each question, and setting up the scenario filter so the two estimates are never added together.

## Limitations

- **Model-based estimate.** It **assumes** causal relative risks taken from other studies, which come mostly from high-income countries; it does **not** test causality.
- **One prevalence for all diseases.** Vigitel covers state capitals only and changed its method in 2023.
- **SUS hospital costs only.** Medicines, outpatient care and productivity losses are not included.

## How to run it

```bash
pip install -r requirements.txt
python src/prepare_data.py
python src/prepare_dashboard_data.py   # tables for the dashboard
cd notebooks
jupyter notebook analysis.ipynb
```

## Tools

Python · pandas · matplotlib · seaborn · Jupyter · Tableau Public

## Sources

- DATASUS, SIH/SUS (TabNet). Ministério da Saúde, Vigitel Brasil 2006–2024. IBGE, population projections and IPCA.
- Katzmarzyk PT, et al. (2022). *Br J Sports Med* 56:101–106. https://doi.org/10.1136/bjsports-2020-103640
- Bielemann RM, et al. (2015). *Rev Saúde Pública* 49:75. https://doi.org/10.1590/S0034-8910.2015049005650
- World Health Organization (2018). Global Action Plan on Physical Activity 2018–2030.
