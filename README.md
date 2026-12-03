# Production Planning Optimizer

An industrial engineering decision-support prototype for maximizing contribution profit under limited production resources.

## Features

- Mixed integer linear programming (MILP) with SciPy and HiGHS
- Editable product mix and resource capacities in Streamlit
- Machine, labor, material and demand constraints
- Resource utilization and downloadable production plan
- Automated tests with pytest

## Mathematical model

Maximize `sum(p[i] * x[i])` subject to `A @ x <= b`, `0 <= x <= demand`, and integer production quantities. Here p is unit contribution profit, A is resource usage per unit, and b is available resource capacity. See [the mathematical model](docs/mathematical_model.md).

## Run locally

Requires Python 3.11 or newer.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
python -m pytest -q
```

## Example case

The synthetic case has 160 machine hours, 100 labor hours and 240 kg of material available. An optimal plan is 20 units of A, 40 units of B and 0 units of C, with total contribution profit of TRY 9,600. Other optimal plans may exist. The sample is in [data/sample_products.csv](data/sample_products.csv).

## Assumptions and limitations

Synthetic data; single-period deterministic product mix; constant contribution margins and resource requirements. No setup times, inventory dynamics or machine-level scheduling. Results are illustrative, not measured industrial savings.
