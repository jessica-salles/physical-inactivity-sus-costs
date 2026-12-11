# Dashboard data

**Dashboard:** [Physical inactivity and SUS hospital spending (Tableau Public)](https://public.tableau.com/app/profile/jessica.salles.henrique/viz/physical-inactivity-sus-costs/Dashboard1)

These three tables feed the Tableau dashboard. They are built by [`src/prepare_dashboard_data.py`](../src/prepare_dashboard_data.py) with the same calculations as the notebook, in a "long" format (one row per item) that Tableau reads easily.

The attributable amounts are **model-based estimates, not official figures**, and they show associations, **not proven causes**.

## `data/trend_by_year.csv`: one row per disease and year (2015–2025)

| Column | Meaning |
|---|---|
| `year` | Year of the hospital payment |
| `disease` | One of the seven diseases |
| `hospitalizations` | SUS hospitalizations, adults aged 40+ |
| `amount_nominal_brl` | Amount paid, in prices of each year (R$) |
| `amount_2025_prices_brl` | Same amount adjusted to 2025 prices with the IPCA (R$) |

## `data/states_2025.csv`: one row per state (2025)

| Column | Meaning |
|---|---|
| `state_code`, `state_name`, `region` | State abbreviation, full name and region |
| `amount_paid_brl` | Amount paid for the seven diseases, adults aged 40+ (R$) |
| `population_40plus` | Population aged 40+ (IBGE projection) |
| `amount_per_1000_adults_40plus` | Amount paid per 1,000 adults aged 40+ (R$) |

## `data/attributable_2025.csv`: one row per disease and inactivity scenario (2025)

| Column | Meaning |
|---|---|
| `scenario` | Main (inactivity of all adults) or Higher (inactivity of adults 40+) |
| `disease` | One of the seven diseases |
| `inactivity_pct` | Share of physically inactive people used in the scenario (%) |
| `relative_risk` | Relative risk of the disease for inactive people (Katzmarzyk et al., 2022) |
| `paf_pct` | Population attributable fraction (%) |
| `amount_2025_brl` | Amount paid for the disease in 2025 (R$) |
| `attributable_brl` | Part of the amount linked to inactivity in the model (R$) |
| `lower_spending_who_target_brl` | Estimated lower spending per year if inactivity fell by 15%, the WHO target (R$) |
