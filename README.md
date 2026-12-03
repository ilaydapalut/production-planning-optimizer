# Production Planning Optimizer

Industrial engineering decision support for optimizing a factory's product mix using mixed integer linear programming (MILP). Built with Python, SciPy/HiGHS, pandas and Streamlit.

[![Tests](https://github.com/ilaydapalut/production-planning-optimizer/actions/workflows/tests.yml/badge.svg)](https://github.com/ilaydapalut/production-planning-optimizer/actions/workflows/tests.yml)

## Features

- CSV / XLSX import, editable product and demand data, validation
- Profit maximization under machine, labor, material and demand constraints
- Feasible reference policy or manually specified baseline
- Before/after production and resource utilization dashboard
- Independent capacity sensitivity analysis and five demand/capacity scenarios
- CSV, multi-sheet Excel and executive PDF exports
- Automated tests, Docker configuration and deployment guide

## Quick start

Python 3.11 recommended.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
python -m pytest -q
```

## Model

Maximize `sum(p[i] * x[i])` subject to `A @ x <= b`, `0 <= x <= demand`, with integer quantities. Here p is unit contribution margin, A is resource consumption per unit and b is available capacity. See [model details](docs/mathematical_model.md).

## Example: synthetic factory

The sample has 160 machine hours, 100 labor hours and 240 kg of material. The optimal profit is TRY 9,600; a feasible optimal plan is (20, 40, 0). Multiple optima exist. The input-order greedy reference produces 80 units of A and also earns TRY 9,600, so the default case has zero profit improvement over that reference. Use a feasible manual reference such as (20, 20, 8), earning TRY 8,000, to demonstrate a TRY 1,600 (20%) improvement. These are mathematical example results, not observed industrial savings.

### Input schema

Use [sample_products.csv](data/sample_products.csv): Product (unique identifier), Profit (TRY/unit), Machine (hours/unit), Labor (hours/unit), Material (kg/unit), Demand (nonnegative integer maximum). Capacities are supplied separately via the dashboard.

## Deployment

See [deployment instructions](docs/deployment.md) for local Docker and Streamlit Community Cloud. This repository contains deployable code; a publicly hosted instance is not yet confirmed.

## Limitations

Single-period deterministic model, linear contributions and resource usage, known capacities and demand. No sequencing, setup times, inventory dynamics or stochastic forecasts. Finite MILP sensitivity is not equivalent to LP shadow prices. The default dataset is synthetic.
