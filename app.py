"""Production planning decision support dashboard."""
import hashlib
from io import BytesIO
import pandas as pd
import streamlit as st
from planning import load_products, validate_products, solve, evaluate, greedy_baseline, resource_table, scenarios, sensitivity, RESOURCES, DEFAULT_CAPACITY
from reporting import executive_pdf

st.set_page_config(page_title="Production Planning | Decision Support", page_icon="🏭", layout="wide")
st.title("Production Planning Optimizer")
st.caption("OPERATIONS RESEARCH  /  PRODUCT MIX  /  DECISION SUPPORT")
st.sidebar.header("Planning inputs")
upload = st.sidebar.file_uploader("Upload product data", type=["csv","xlsx"])
st.sidebar.download_button("Download CSV template", load_products().to_csv(index=False), "sample_products.csv", "text/csv")
capacities = [st.sidebar.number_input(f"{name} capacity ({unit})", min_value=0.0, value=float(value), step=5.0) for name,unit,value in zip(RESOURCES, ["hours","hours","kg"], DEFAULT_CAPACITY)]
change = st.sidebar.slider("Capacity sensitivity (%)", 0, 50, 10)
scenario_change = st.sidebar.slider("Scenario change (%)", 0, 50, 20)
st.sidebar.info("Default data is synthetic. All monetary values are contribution profit in TRY.")
try:
    raw = upload.getvalue() if upload else None
    key = hashlib.sha256(raw).hexdigest() if raw else "sample"
    source = load_products(BytesIO(raw), upload.name) if upload else load_products()
    with st.expander("Product data and demand limits", expanded=True):
        products = validate_products(st.data_editor(source, key="products_"+key, num_rows="dynamic", hide_index=True))
    mode = st.radio("Reference production plan", ["Input-order heuristic", "Manual plan"], horizontal=True)
    if mode == "Manual plan":
        seed = pd.DataFrame({"Product": products.Product, "Units": 0})
        baseline_input = st.data_editor(seed, disabled=["Product"], hide_index=True, key="baseline_"+key+"_"+hashlib.sha256("|".join(products.Product).encode()).hexdigest())
        baseline = evaluate(products, capacities, baseline_input.Units)
        if not baseline["feasible"]:
            st.error("Reference plan exceeds available capacity or demand. Enter a feasible plan to compare.")
            st.stop()
    else:
        baseline = greedy_baseline(products, capacities)
    result = solve(products, capacities)
    delta = result["profit"]-baseline["profit"]
    pct = f"{delta/baseline['profit']:.1%}" if baseline["profit"] > 0 else "N/A"
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Optimal profit (TRY)", f"{result['profit']:,.2f}")
    k2.metric("Reference profit (TRY)", f"{baseline['profit']:,.2f}")
    k3.metric("Profit improvement (TRY)", f"{delta:,.2f}", pct if pct != "N/A" else None)
    k4.metric("Optimal units", f"{sum(result['quantities']):,}")
    plan = pd.DataFrame({"Product":products.Product,"Reference units":baseline["quantities"],"Optimal units":result["quantities"]})
    resources = resource_table(result, capacities)
    sen = sensitivity(products, capacities, change)
    sce = scenarios(products, capacities, scenario_change)
    t1,t2,t3,t4 = st.tabs(["Production plan","Resources","What-if analysis","Export"])
    with t1:
        st.subheader("Reference vs optimized plan")
        st.bar_chart(plan.set_index("Product"))
        st.dataframe(plan, hide_index=True, use_container_width=True)
        st.caption("Reference: input-order greedy heuristic unless you supply a feasible manual plan.")
    with t2:
        st.subheader("Resource utilization")
        st.bar_chart(resources.set_index("Resource")[["Utilization (%)"]])
        st.dataframe(resources, hide_index=True, use_container_width=True)
        st.caption("Zero capacity is shown as 0% utilization by convention. Binding capacity alone is not proof of a profitable expansion.")
    with t3:
        st.subheader("Capacity sensitivity")
        chart = sen.copy()
        chart["Capacity change"] = chart["Change (%)"].map(lambda n: f"{n:+g}%")
        st.bar_chart(chart, x="Resource", y="Delta", color="Capacity change")
        st.dataframe(sen, hide_index=True, use_container_width=True)
        st.caption("Each result is a separate integer optimization; these are not LP shadow prices.")
        st.subheader("Demand and capacity scenarios")
        st.bar_chart(sce.set_index("Scenario")[["Profit"]])
        st.dataframe(sce, hide_index=True, use_container_width=True)
        st.caption("Scenario assumptions are deterministic, not forecasts.")
    with t4:
        st.subheader("Decision support exports")
        st.download_button("Production plan CSV", plan.to_csv(index=False), "production_plan.csv", "text/csv")
        st.download_button("Sensitivity CSV", sen.to_csv(index=False), "sensitivity.csv", "text/csv")
        st.download_button("Scenarios CSV", sce.to_csv(index=False), "scenarios.csv", "text/csv")
        workbook = BytesIO()
        with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
            for name,frame in [("Products",products),("Plan",plan),("Resources",resources),("Sensitivity",sen),("Scenarios",sce)]:
                frame.to_excel(writer,sheet_name=name,index=False)
        st.download_button("Full Excel workbook", workbook.getvalue(), "planning_results.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        st.download_button("Executive PDF report", executive_pdf(plan,resources,result["profit"],baseline["profit"],sce,sen), "executive_report.pdf", "application/pdf")
except (ValueError,RuntimeError,TypeError,KeyError,OSError) as error:
    st.error(f"Unable to calculate plan: {error}")
