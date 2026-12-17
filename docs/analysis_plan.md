# Analysis 1 plan (draft)

Write the choices below down before fitting any model, so the results can't steer them.

## Question

Among Texas counties, are primary-care HPSA designations associated with lower use of
preventive care, as estimated by CDC PLACES, after accounting for social vulnerability and
demographics?

## Unit and data

- Unit: county (254 in Texas).
- Outcomes: measures in the PLACES `PREVENT` category. TODO: list them after the first
  download, check which cover all 254 counties, and pick **one primary outcome** in advance.
  If the category includes an insurance measure, decide whether it is an outcome or a
  covariate.
- Exposure: primary-care HPSA status (rule in decisions.md, D-005).
- Covariates: TODO, from SVI and ACS. Keep the list short and justify each one.

## Model (TODO)

- Start with descriptive tables: outcome by HPSA status, by urban/rural.
- Then a linear regression of the outcome on HPSA status plus covariates.
- Decide in advance: crude or age-adjusted values (D-004), standard errors, and whether to
  weight by population.

## Known limits to state with any result

- Ecological: county-level associations say nothing certain about individuals.
- PLACES values are model-based estimates; check the methodology for which inputs the model
  uses before adding demographic covariates that may overlap with them.
- Not causal: designation follows need, so reverse direction and confounding are likely.
- Neighboring counties are not independent.
- Several prevention measures means several tests; the primary outcome is chosen in advance
  and the others are reported as secondary.
