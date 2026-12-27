import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title='Zippto Night Owl | Profitability', page_icon='🌙', layout='wide')
BASE = Path(__file__).parent
wb = pd.ExcelFile(BASE / 'Zippto_Night_Owl_Analysis.xlsx')
answers = pd.read_excel(wb, '12 Answers')
metrics = pd.read_excel(wb, 'Key Metrics')

st.title('🌙 Zippto Night Owl')
st.subheader('Are midnight–4 AM orders making or losing money?')
st.caption('Decision dashboard | Analysis period: launch date 28 Sep 2026 onward | Night = 00:00–03:59 IST')

night = metrics.set_index('Metric')['Night']
day = metrics.set_index('Metric')['Day']
cols = st.columns(4)
cols[0].metric('Night orders', f"{int(night['Orders']):,}")
cols[1].metric('Night average order value', f"₹{night['AOV (₹)']:,.2f}")
cols[2].metric('Night contribution / order', f"₹{night['Contribution margin/order (₹)']:,.2f}", delta=f"₹{night['Contribution margin/order (₹)']-day['Contribution margin/order (₹)']:,.2f} vs day", delta_color='inverse')
cols[3].metric('Night repeat rate', '85.72%')

st.divider()
st.header('Night vs day performance')
comp = pd.DataFrame({
    'Period':['Night','Day'],
    'Average order value (₹)':[night['AOV (₹)'],day['AOV (₹)']],
    'On-time delivery (%)':[night['On-time %']*100,day['On-time %']*100],
    'Refund rate (%)':[night['Refund rate']*100,day['Refund rate']*100],
    'Contribution margin/order (₹)':[night['Contribution margin/order (₹)'],day['Contribution margin/order (₹)']]
})
a,b = st.columns(2)
with a:
    fig=px.bar(comp,x='Period',y='Contribution margin/order (₹)',color='Period',title='Contribution margin per order (₹)',text_auto='.2f')
    fig.add_hline(y=0,line_dash='dash')
    st.plotly_chart(fig,use_container_width=True)
with b:
    delivery=comp.melt(id_vars='Period',value_vars=['On-time delivery (%)','Refund rate (%)'],var_name='Metric',value_name='Rate (%)')
    fig=px.bar(delivery,x='Metric',y='Rate (%)',color='Period',barmode='group',title='Delivery and refund rates',text_auto='.1f')
    st.plotly_chart(fig,use_container_width=True)

st.header('City-level net GMV since launch')
city = pd.DataFrame({'City':['Bengaluru','Mumbai','Gurugram','Hyderabad'], 'Net GMV (₹)':[32123771.74,29164027.49,17017372.66,16815852.52]})
fig=px.bar(city.sort_values('Net GMV (₹)'),x='Net GMV (₹)',y='City',orientation='h',text_auto=',.0f',title='Net GMV by city (GMV less linked refunds)')
st.plotly_chart(fig,use_container_width=True)

st.header('All 12 assignment answers')
st.dataframe(answers, use_container_width=True, hide_index=True)

st.header('CFO takeaway')
st.error('Night delivery currently loses ₹24.36 per order, compared with +₹94.88 per daytime order.')
st.write('Night orders have a higher on-time rate (80.31% vs 66.58%) and repeat rate (85.72%), but their lower average order value and the full cost of night-enabled store-nights weigh on contribution. The free-delivery group recorded +14.85% night orders per assigned user versus control; this is an observed lift, not proof of incremental profit or causal impact.')
st.info('Recommendation: do not scale night delivery uniformly. Run a city/store-level cost and demand review, test minimum basket or targeted delivery fees, and evaluate repeat behaviour alongside contribution margin.')

with st.expander('Methodology and assumptions'):
    st.write('Duplicate order IDs were reduced to one row (first occurrence); test orders excluded; city labels standardized; UTC timestamps converted to IST while naive timestamps were treated as IST. Refund rows were linked to their base delivered orders. Night is 00:00–03:59 IST. Night store costs include all enabled store-nights, including nights with zero orders.')
    st.write('The workbook contains the calculation logic and detailed methodology. Review these assumptions before presenting the results.')

st.caption('Prepared for Zippto Night Owl Data Analyst (Gen AI) Build challenge.')
