from io import BytesIO
import numpy as np
import pandas as pd
import pytest
from planning import load_products, solve, evaluate, greedy_baseline, resource_table, sensitivity, scenarios, DEFAULT_CAPACITY
from reporting import executive_pdf

def test_csv_xlsx():
    df = load_products()
    buf = BytesIO()
    df.to_excel(buf, index=False)
    buf.seek(0)
    pd.testing.assert_frame_equal(df, load_products(buf, "test.xlsx"))

def test_baseline_and_solve():
    df = load_products()
    base = greedy_baseline(df, DEFAULT_CAPACITY)
    assert base["feasible"]
    assert solve(df, DEFAULT_CAPACITY)["profit"] == 9600
    assert base["profit"] <= 9600
    assert not evaluate(df, DEFAULT_CAPACITY, [100,100,100])["feasible"]

def test_sensitivity():
    df = load_products()
    s = sensitivity(df, DEFAULT_CAPACITY)
    assert len(s) == 6
    assert (s.loc[s["Change (%)"] > 0, "Delta"] >= -1e-6).all()
    assert (s.loc[s["Change (%)"] < 0, "Delta"] <= 1e-6).all()

def test_scenarios():
    s = scenarios(load_products(), DEFAULT_CAPACITY)
    assert s.iloc[0].Profit == 9600
    assert s.iloc[1].Profit <= s.iloc[0].Profit <= s.iloc[2].Profit

def test_zero_capacity():
    r = solve(load_products(), [0,0,0])
    assert np.isfinite(resource_table(r,[0,0,0]).to_numpy()[:,1:].astype(float)).all()

def test_invalid_upload():
    with pytest.raises(ValueError):
        load_products(BytesIO(b"bad\n1\n"))

def test_pdf():
    df = load_products()
    r = solve(df, DEFAULT_CAPACITY)
    plan = pd.DataFrame({"Product":df.Product,"Units":r["quantities"]})
    pdf = executive_pdf(plan, resource_table(r, DEFAULT_CAPACITY), r["profit"], 9000, scenarios(df, DEFAULT_CAPACITY), sensitivity(df, DEFAULT_CAPACITY))
    assert pdf.startswith(b"%PDF-")
    assert len(pdf) > 1000
