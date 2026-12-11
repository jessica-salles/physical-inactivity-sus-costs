"""Build the three tables used by the Tableau dashboard.

The calculations are the same as in notebooks/analysis.ipynb. Only the shape of the tables changes:
one row per item, in "long" format, which is the format Tableau reads most easily.

Usage (from the project folder):
    python src/prepare_dashboard_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, PROCESSED, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed", ROOT / "dashboard" / "data"

STATES = {
    "AC": ("Acre", "North"), "AL": ("Alagoas", "Northeast"), "AM": ("Amazonas", "North"),
    "AP": ("Amapá", "North"), "BA": ("Bahia", "Northeast"), "CE": ("Ceará", "Northeast"),
    "DF": ("Distrito Federal", "Center-West"), "ES": ("Espírito Santo", "Southeast"),
    "GO": ("Goiás", "Center-West"), "MA": ("Maranhão", "Northeast"), "MG": ("Minas Gerais", "Southeast"),
    "MS": ("Mato Grosso do Sul", "Center-West"), "MT": ("Mato Grosso", "Center-West"), "PA": ("Pará", "North"),
    "PB": ("Paraíba", "Northeast"), "PE": ("Pernambuco", "Northeast"), "PI": ("Piauí", "Northeast"),
    "PR": ("Paraná", "South"), "RJ": ("Rio de Janeiro", "Southeast"), "RN": ("Rio Grande do Norte", "Northeast"),
    "RO": ("Rondônia", "North"), "RR": ("Roraima", "North"), "RS": ("Rio Grande do Sul", "South"),
    "SC": ("Santa Catarina", "South"), "SE": ("Sergipe", "Northeast"), "SP": ("São Paulo", "Southeast"),
    "TO": ("Tocantins", "North"),
}
VIGITEL_GROUP = {"40-44": "35-44", "45-49": "45-54", "50-54": "45-54", "55-59": "55-64", "60-64": "55-64",
                 "65-69": "65+", "70-74": "65+", "75-79": "65+", "80-84": "65+", "85-89": "65+", "90+": "65+"}


def paf(p, rr):
    """Population attributable fraction (Levin's formula)."""
    return p * (rr - 1) / (1 + p * (rr - 1))


def main():
    hospital = pd.read_csv(PROCESSED / "hospital_by_year.csv")
    by_state = pd.read_csv(PROCESSED / "amount_by_state_2025.csv")
    population = pd.read_csv(PROCESSED / "population_40plus.csv")
    risks = pd.read_csv(RAW / "relative_risks.csv")
    inactivity = pd.read_csv(RAW / "inactivity_vigitel_2024.csv").set_index("group")["insufficient_activity_pct"]
    ipca = pd.read_csv(RAW / "ipca_annual.csv").set_index("year")["ipca_pct"]
    labels = risks.set_index("disease")["disease_label"]
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Trend: one row per disease and year, in prices of each year and in 2025 prices (IPCA)
    factor = {}
    for year in ipca.index:
        f = 1.0
        for later in ipca.index[ipca.index > year]:
            f *= 1 + ipca[later] / 100
        factor[year] = f
    trend = hospital.assign(
        disease=hospital["disease"].map(labels),
        amount_2025_prices_brl=hospital["amount_paid_brl"] * hospital["year"].map(factor),
    ).rename(columns={"amount_paid_brl": "amount_nominal_brl"})
    trend = trend[["year", "disease", "hospitalizations", "amount_nominal_brl", "amount_2025_prices_brl"]]
    trend.round(2).to_csv(OUT / "trend_by_year.csv", index=False)

    # 2. States: one row per state, with the amount per 1,000 adults aged 40+
    pop_state = population[population["year"] == 2025].groupby("state")["population"].sum()
    states = by_state.groupby("state")["amount_paid_brl"].sum().to_frame()
    states["population_40plus"] = pop_state
    states["amount_per_1000_adults_40plus"] = 1000 * states["amount_paid_brl"] / states["population_40plus"]
    states["state_name"] = [STATES[s][0] for s in states.index]
    states["region"] = [STATES[s][1] for s in states.index]
    states = states.reset_index().rename(columns={"state": "state_code"})
    states = states[["state_code", "state_name", "region", "amount_paid_brl", "population_40plus",
                     "amount_per_1000_adults_40plus"]]
    states.round(2).to_csv(OUT / "states_2025.csv", index=False, encoding="utf-8")

    # 3. Attributable amount: one row per disease and inactivity scenario
    pop2024 = population[population["year"] == 2024].groupby("age_group")["population"].sum()
    weights = pop2024 / pop2024.sum()
    p_40plus = sum(weights[g] * inactivity[VIGITEL_GROUP[g]] for g in weights.index) / 100
    women_ratio = inactivity["women"] / inactivity["total"]
    scenarios = {
        "Main (inactivity of all adults)": {"all": inactivity["total"] / 100, "women": inactivity["women"] / 100},
        "Higher (inactivity of adults 40+)": {"all": p_40plus, "women": min(p_40plus * women_ratio, 1)},
    }
    amount_2025 = hospital[hospital["year"] == 2025].set_index("disease")["amount_paid_brl"]
    rows = []
    for scenario, p in scenarios.items():
        for _, r in risks.iterrows():
            p_now = p[r["prevalence_group"]]
            rr = r["relative_risk"]
            amount = amount_2025[r["disease"]]
            # WHO target: 15% less inactivity; lower spending = change in the expected number of cases
            p_target = p_now * 0.85
            lower = (1 - (1 + p_target * (rr - 1)) / (1 + p_now * (rr - 1))) * amount
            rows.append({
                "scenario": scenario,
                "disease": r["disease_label"],
                "inactivity_pct": 100 * p_now,
                "relative_risk": rr,
                "paf_pct": 100 * paf(p_now, rr),
                "amount_2025_brl": amount,
                "attributable_brl": paf(p_now, rr) * amount,
                "lower_spending_who_target_brl": lower,
            })
    attributable = pd.DataFrame(rows)
    attributable.round(4).to_csv(OUT / "attributable_2025.csv", index=False)

    # Checks against the notebook results
    for scenario, group in attributable.groupby("scenario", sort=False):
        print(f"{scenario}: attributable R$ {group['attributable_brl'].sum() / 1e6:.0f} million, "
              f"WHO target R$ {group['lower_spending_who_target_brl'].sum() / 1e6:.0f} million lower per year")
    print(f"States: {len(states)} | trend rows: {len(trend)} | attributable rows: {len(attributable)}")


if __name__ == "__main__":
    main()
