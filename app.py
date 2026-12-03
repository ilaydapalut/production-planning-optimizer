import pandas as pd
import streamlit as st
from optimizer import optimize

st.set_page_config(page_title='Production Planning Optimizer', layout='wide')
st.title('Production Planning Optimizer')
st.caption('Integer product-mix optimization | Illustrative factory data')
example = pd.DataFrame({'Product':['A','B','C'],'Profit':[120,180,250],'Machine':[2,3,5],'Labor':[1,2,2],'Material':[3,4,6],'Demand':[100,100,100]})
products = st.data_editor(example, num_rows='dynamic', hide_index=True)
a,b,c = st.columns(3)
capacities = [a.number_input('Machine hours',min_value=0,value=160), b.number_input('Labor hours',min_value=0,value=100), c.number_input('Material (kg)',min_value=0,value=240)]
try:
    r=optimize(products.Profit,products[['Machine','Labor','Material']].to_numpy().T,capacities,products.Demand)
    st.metric('Maximum contribution profit (TRY)',f'{r["profit"]:,.2f}')
    plan=pd.DataFrame({'Product':products.Product,'Units':r['quantities']})
    st.dataframe(plan,hide_index=True)
    st.bar_chart(plan.set_index('Product'))
    resources=pd.DataFrame({'Resource':['Machine','Labor','Material'],'Capacity':capacities,'Used':r['used'],'Remaining':r['slack']})
    st.dataframe(resources,hide_index=True)
    st.download_button('Download production plan',plan.to_csv(index=False),'production_plan.csv','text/csv')
except (ValueError,RuntimeError,TypeError) as e:
    st.error(str(e))
