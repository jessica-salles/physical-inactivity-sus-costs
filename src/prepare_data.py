"""
Turn the raw public files into tidy tables ready for analysis.

Inputs (data/raw/)
------------------
- cronicas_internacoes_ano.csv   DATASUS/TabNet: hospitalizations by disease and year (ages 40+)
- cronicas_valor_ano.csv         DATASUS/TabNet: amount paid (R$) by disease and year (ages 40+)
- cronicas_valor_uf_2025.csv     DATASUS/TabNet: amount paid (R$) by disease and state, 2025 (ages 40+)
- projecoes_2024_tab2_grupo_quinquenal.xlsx   IBGE population projections, revision 2024

Outputs (data/processed/)
-------------------------
- hospital_by_year.csv    one row per disease and year (2015-2025): hospitalizations and amount paid
- amount_by_state_2025.csv  one row per disease and state: amount paid in 2025
- population_40plus.csv   one row per state and 5-year age group (40+), 2025, plus national totals for 2024

Usage
-----
    python src/prepare_data.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"

# TabNet labels -> short names. Chapter rows (e.g. "09 Doenças do aparelho circulatório") and "Total"
# only add up the selected diseases, so they are left out.
DISEASES = {
    ".. Diabetes mellitus": "diabetes",
    ".. Hipertensão essencial (primária)": "hypertension",
    ".. Infarto agudo do miocárdio": "myocardial_infarction",
    ".. Outras doenças isquêmicas do coração": "other_ischemic",
    ".. Acid vascular cerebr não espec hemorrág ou isq": "stroke",
    ".. Neoplasia maligna do cólon": "colon_cancer",
    ".. Neoplasia maligna da mama": "breast_cancer",
}
FIRST_YEAR, LAST_YEAR = 2015, 2025  # 2014 and earlier are leftovers; 2026 is incomplete
AGES_40_PLUS = ["40-44", "45-49", "50-54", "55-59", "60-64", "65-69", "70-74", "75-79", "80-84", "85-89", "90+"]


def read_tabnet(file_name: str) -> pd.DataFrame:
    """Read a TabNet export: ';' separator, ',' as decimal mark, '-' meaning zero."""
    table = pd.read_csv(RAW / file_name, sep=";", decimal=",", na_values="-")
    first = table.columns[0]
    table[first] = table[first].str.strip()
    table = table[table[first].isin([k.strip() for k in DISEASES])]
    table["disease"] = table[first].map({k.strip(): v for k, v in DISEASES.items()})
    return table.drop(columns=[first, "Total"]).fillna(0)


def prepare_by_year() -> pd.DataFrame:
    counts = read_tabnet("cronicas_internacoes_ano.csv").melt(id_vars="disease", var_name="year", value_name="hospitalizations")
    amount = read_tabnet("cronicas_valor_ano.csv").melt(id_vars="disease", var_name="year", value_name="amount_paid_brl")
    data = counts.merge(amount, on=["disease", "year"], how="left")
    data["year"] = data["year"].astype(int)
    data = data[data["year"].between(FIRST_YEAR, LAST_YEAR)]
    data["hospitalizations"] = data["hospitalizations"].astype(int)
    return data.sort_values(["disease", "year"]).reset_index(drop=True)


def prepare_by_state() -> pd.DataFrame:
    # In this file the diseases are rows and the states are columns
    wide = read_tabnet("cronicas_valor_uf_2025.csv")
    return wide.melt(id_vars="disease", var_name="state", value_name="amount_paid_brl")


def prepare_population() -> pd.DataFrame:
    pop = pd.read_excel(RAW / "projecoes_2024_tab2_grupo_quinquenal.xlsx", header=5)
    pop = pop.rename(columns={c: 2000 + i for i, c in enumerate(pop.columns[5:])})
    pop = pop.rename(columns={"GRUPO ETÁRIO": "age_group", "SEXO": "sex", "CÓD.": "code", "SIGLA": "state"})
    pop["age_group"] = pop["age_group"].str.strip()
    pop = pop[(pop["sex"] == "Ambos") & (pop["code"] >= 11) & pop["age_group"].isin(AGES_40_PLUS)]
    long = pop.melt(id_vars=["state", "age_group"], value_vars=[2024, 2025], var_name="year", value_name="population")
    long["year"] = long["year"].astype(int)
    long["population"] = long["population"].astype(int)
    return long


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    by_year, by_state, population = prepare_by_year(), prepare_by_state(), prepare_population()

    # Checks
    assert by_year["disease"].nunique() == 7 and by_year["year"].nunique() == 11
    assert by_state["state"].nunique() == 27
    assert population["state"].nunique() == 27

    by_year.to_csv(OUT / "hospital_by_year.csv", index=False)
    by_state.to_csv(OUT / "amount_by_state_2025.csv", index=False)
    population.to_csv(OUT / "population_40plus.csv", index=False)
    print(f"By year: {len(by_year)} rows | By state: {len(by_state)} rows | Population: {len(population)} rows")
