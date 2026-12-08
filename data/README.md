# Data

All data are public and aggregated.

## raw/

### DATASUS TabNet: SIH/SUS

Downloaded in November 2026.

Path: *Epidemiológicas e Morbidade → Morbidade Hospitalar do SUS (SIH/SUS) → Geral, por local de internação - a partir de 2008*.

Filters used in all three files:

- **Lista Morb CID-10:** Diabetes mellitus; Hipertensão essencial (primária); Infarto agudo do miocárdio; Outras doenças isquêmicas do coração; Acid vascular cerebr não espec hemorrág ou isquêm; Neoplasia maligna do cólon; Neoplasia maligna da mama.
- **Faixa Etária 1:** 40 years and over.

| File | Rows × columns | Content | Period |
|---|---|---|---|
| `cronicas_internacoes_ano.csv` | disease × year of care | Internações | processed Jan/2015–Sep/2026 |
| `cronicas_valor_ano.csv` | disease × year of care | Valor total (R$) | processed Jan/2015–Sep/2026 |
| `cronicas_valor_uf_2025.csv` | disease × state | Valor total (R$) | processed Jan–Dec/2025 |

Notes:

- **Rows to ignore:** the chapter rows (02, 04, 09) and "Total" only add up the selected diseases. They are dropped.
- **Incomplete years:** columns for 2014 and earlier are leftovers of older care, and 2026 is incomplete, so only 2015–2025 are used.
- **State file period:** this file uses the processing month, so its total (R$ 3.30 billion) is slightly below the 2025 column of the yearly file (R$ 3.32 billion).
- **Format:** a comma is the decimal separator and "-" means zero.

### Other inputs

| File | Source |
|---|---|
| `inactivity_vigitel_2024.csv` | Vigitel Brasil 2006–2024, Table 19: percentage of adults with insufficient physical activity (less than 150 min/week of moderate activity in leisure, commuting and work), 2024, by sex and age |
| `relative_risks.csv` | Katzmarzyk et al. (2022), Table 1: summary relative risks and 95% CI. Coronary heart disease is used for both "heart attack" and "other ischemic heart disease". |
| `ipca_annual.csv` | IBGE, IPCA, annual change (%) |
| `projecoes_2024_tab2_grupo_quinquenal.xlsx` | IBGE population projections, revision 2024 |

## processed/

These files are created by `src/prepare_data.py`.

- `hospital_by_year.csv`
- `amount_by_state_2025.csv`
- `population_40plus.csv`
