"""Validated inputs, plan evaluation and counterfactual MILP analyses."""
from pathlib import Path
import numpy as np
import pandas as pd
from optimizer import optimize

RESOURCES = ["Machine", "Labor", "Material"]
COLUMNS = ["Product", "Profit", *RESOURCES, "Demand"]
DEFAULT_CAPACITY = [160, 100, 240]


def load_products(source=None, filename="sample_products.csv"):
    if source is None:
        source = Path(__file__).parent / "data" / "sample_products.csv"
    suffix = Path(filename).suffix.lower()
    if suffix == ".csv":
        frame = pd.read_csv(source)
    elif suffix == ".xlsx":
        frame = pd.read_excel(source, engine="openpyxl")
    else:
        raise ValueError("Use CSV or XLSX.")
    return validate_products(frame)


def validate_products(frame):
    if not set(COLUMNS).issubset(frame.columns):
        raise ValueError("Required columns: " + ", ".join(COLUMNS))
    df = frame[COLUMNS].copy().reset_index(drop=True)
    if not 1 <= len(df) <= 500:
        raise ValueError("Enter 1 to 500 products.")
    if df.Product.isna().any():
        raise ValueError("Missing product name.")
    df.Product = df.Product.astype(str).str.strip()
    if df.Product.eq("").any() or df.Product.duplicated().any():
        raise ValueError("Product names must be nonempty and unique.")
    for c in COLUMNS[1:]:
        df[c] = pd.to_numeric(df[c], errors="raise")
    if not np.isfinite(df[COLUMNS[1:]].to_numpy()).all():
        raise ValueError("Numeric inputs must be finite.")
    if (df[RESOURCES + ["Demand"]] < 0).any().any():
        raise ValueError("Resource usage and demand must be nonnegative.")
    if (df.Demand % 1 != 0).any() or (df.Demand > 1_000_000_000).any():
        raise ValueError("Demand must be whole units (maximum 1 billion).")
    return df


def arrays(df, capacities):
    df = validate_products(df)
    b = np.asarray(capacities, dtype=float)
    if b.shape != (3,) or not np.isfinite(b).all() or (b < 0).any():
        raise ValueError("Provide three finite nonnegative capacities.")
    return df.Profit.to_numpy(), df[RESOURCES].to_numpy().T, b, df.Demand.to_numpy()


def solve(df, capacities):
    return optimize(*arrays(df, capacities))


def evaluate(df, capacities, quantities):
    p, a, b, d = arrays(df, capacities)
    x = np.asarray(quantities, dtype=float)
    if x.shape != p.shape or not np.isfinite(x).all() or (x < 0).any() or (x % 1 != 0).any():
        raise ValueError("Baseline quantities must be nonnegative integers.")
    used = a @ x
    feasible = bool(np.all(used <= b + 1e-7) and np.all(x <= d))
    return dict(quantities=x.astype(int), profit=float(p @ x), used=used, slack=b-used, feasible=feasible)


def greedy_baseline(df, capacities):
    """Feasible reference policy: fulfill profitable products in input order."""
    p, a, b, d = arrays(df, capacities)
    remaining = b.copy()
    x = np.zeros(len(p), dtype=int)
    for i in range(len(p)):
        if p[i] <= 0:
            continue
        positive = a[:, i] > 0
        limit = min(d[i], np.min(remaining[positive] / a[positive, i])) if positive.any() else d[i]
        x[i] = max(0, int(np.floor(limit)))
        remaining -= a[:, i] * x[i]
    return evaluate(df, capacities, x)


def resource_table(result, capacities):
    b = np.asarray(capacities, dtype=float)
    utilization = np.divide(100 * result["used"], b, out=np.zeros(3), where=b > 0)
    return pd.DataFrame({"Resource": RESOURCES, "Capacity": b, "Used": result["used"], "Slack": result["slack"], "Utilization (%)": utilization})


def sensitivity(df, capacities, percent=10):
    """Finite changes, not LP shadow prices. Re-solve for each resource."""
    if not 0 <= percent <= 100:
        raise ValueError("Percent must be 0 to 100.")
    base = solve(df, capacities)["profit"]
    rows = []
    for i, resource in enumerate(RESOURCES):
        for sign in (-1, 1):
            b = np.asarray(capacities, dtype=float).copy()
            b[i] *= 1 + sign * percent / 100
            profit = solve(df, b)["profit"]
            rows.append({"Resource": resource, "Change (%)": sign*percent, "Capacity": b[i], "Profit": profit, "Delta": profit-base})
    return pd.DataFrame(rows)


def scenarios(df, capacities, percent=20):
    if not 0 <= percent <= 100:
        raise ValueError("Percent must be 0 to 100.")
    f = percent / 100
    b = np.asarray(capacities, dtype=float)
    base = solve(df, b)["profit"]
    rows = []
    for name, cap_factor, demand_factor in [("Base",1,1),("Capacity shortage",1-f,1),("Capacity expansion",1+f,1),("Demand decline",1,1-f),("Demand growth",1,1+f)]:
        modified = df.copy()
        modified["Demand"] = np.floor(modified.Demand * demand_factor)
        result = solve(modified, b*cap_factor)
        rows.append({"Scenario":name,"Profit":result["profit"],"Delta":result["profit"]-base,"Units":int(result["quantities"].sum())})
    return pd.DataFrame(rows)
