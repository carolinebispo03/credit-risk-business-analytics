from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st

# Load the analysis results
folder = Path(__file__).resolve().parent / 'results'
df = pd.read_csv(folder / 'dashboard_segments.csv')
metrics = json.loads((folder / 'model_metrics.json').read_text())

st.set_page_config(page_title='Credit risk analysis', layout='wide')
st.caption('Caroline Bispo / Business Analytics portfolio')
st.title('Credit risk and customer behavior')
st.write('How can a bank identify credit growth opportunities while managing default risk?')
st.caption('Taiwan, 2005 | Historical credit card data | Currency: TWD')

# Portfolio overview
st.header('1. Portfolio analysis')
customers = df.customers.sum()
defaults = df.defaults.sum()
a, b, c, d = st.columns(4)
a.metric('Customers', f'{customers:,}')
b.metric('Customers in default', f'{defaults:,}')
c.metric('Default rate', f'{defaults/customers:.2%}')
d.metric('Total credit limit', f'TWD {df.total_limit.sum()/1e9:.2f}B')

behavior = ['No positive delays', '1-2 delayed months', '3-6 delayed months']
bands = ['Negative balance', '0-25%', '25-50%', '50-75%', '75-100%', 'Above 100%']
left, right = st.columns(2)

with left:
    st.subheader('Default rate by payment history')
    summary = df.groupby('behavior_segment', as_index=False)[['customers', 'defaults']].sum()
    summary['default_pct'] = 100 * summary.defaults / summary.customers
    fig = px.bar(summary, x='default_pct', y='behavior_segment', orientation='h',
                 text='default_pct', hover_data=['customers', 'defaults'],
                 category_orders={'behavior_segment': behavior},
                 color_discrete_sequence=['#866b9e'],
                 labels={'default_pct': 'Default rate (%)', 'behavior_segment': ''})
    fig.update_traces(texttemplate='%{x:.2f}%', textposition='outside')
    fig.update_layout(yaxis={'autorange': 'reversed'}, xaxis_range=[0, 70], height=300,
                      margin=dict(l=0, r=30, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)
    st.write('Customers with delays in 3–6 months had a default rate of 59.99%, compared with 11.71% for those without positive delays.')

with right:
    st.subheader('Default rate by credit utilization')
    selected = st.selectbox('Payment history', ['All customers'] + behavior)
    filtered = df if selected == 'All customers' else df[df.behavior_segment == selected]
    summary = filtered.groupby('utilization_band', as_index=False)[['customers', 'defaults']].sum()
    summary['default_pct'] = 100 * summary.defaults / summary.customers
    fig = px.bar(summary, x='default_pct', y='utilization_band', orientation='h',
                 text='default_pct', hover_data=['customers', 'defaults'],
                 category_orders={'utilization_band': bands},
                 color_discrete_sequence=['#866b9e'],
                 labels={'default_pct': 'Default rate (%)', 'utilization_band': ''})
    fig.update_traces(texttemplate='%{x:.2f}%', textposition='outside')
    fig.update_layout(yaxis={'autorange': 'reversed'}, xaxis_range=[0, 70], height=330,
                      margin=dict(l=0, r=30, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)
    if selected == 'All customers':
        st.write('Default rates rise across the positive utilization bands. Low utilization alone does not guarantee lower risk.')
    elif selected == 'No positive delays':
        st.write('The 25–50% utilization band has the lowest observed default rate in this group: 8.27%.')
    else:
        st.write('These rates describe the selected group. Interpret small groups with caution.')

st.caption('Default rate = next-month defaults / customers. Utilization = average statement balance / credit limit. Negative balances are shown separately.')

# Model evaluation
st.divider()
st.header('2. Can we estimate default risk?')
st.write('I trained a logistic regression model on 24,000 customers and tested it on another 6,000.')
a, b, c = st.columns(3)
a.metric('Accuracy', f"{metrics['accuracy']:.2%}")
b.metric('ROC AUC', f"{metrics['roc_auc']:.3f}")
c.metric('Recall', f"{metrics['recall']:.2%}")
st.table(pd.DataFrame([[metrics['tn'], metrics['fp']], [metrics['fn'], metrics['tp']]],
                      index=['Actual no default', 'Actual default'],
                      columns=['Predicted no default', 'Predicted default']))
st.caption('Test set, classification threshold: 50%.')
st.write('The model missed 956 of the 1,327 customers who actually defaulted. Predicting no default for everyone would already give 77.88% accuracy. I would compare models and validate the threshold on separate data before using a score in practice.')

# Financial scenario
st.divider()
st.header('3. Credit growth opportunity')
eligible = df[(df.behavior_segment == 'No positive delays') & (df.utilization_band == '25-50%')].iloc[0]
st.write(f"I selected {eligible.customers:,} customers with no positive delays and utilization above 25% and up to 50%. Their observed default rate was {eligible.defaults/eligible.customers:.2%}, but this does not prove they need more credit.")
left, right = st.columns(2)
with left:
    st.subheader('Monthly simulation assumptions')
    increase = st.number_input('Limit increase (%)', 0.0, 100.0, 20.0) / 100
    usage = st.number_input('Additional utilization (%)', 0.0, 100.0, 30.0) / 100
    revenue_rate = st.number_input('Revenue rate (%)', 0.0, 100.0, 2.5, .1) / 100
    funding_rate = st.number_input('Funding cost rate (%)', 0.0, 100.0, .8, .1) / 100
    loss_rate = st.number_input('Financial loss rate (%)', 0.0, 100.0, 1.0, .1) / 100

extra = eligible.total_limit * increase
exposure = extra * usage
revenue = exposure * revenue_rate
funding = exposure * funding_rate
loss = exposure * loss_rate
contribution = revenue - funding - loss

with right:
    st.subheader('Estimated monthly results (TWD)')
    results = pd.DataFrame({'Item': ['Additional limit', 'Additional exposure', 'Revenue', 'Funding cost', 'Credit losses'],
                            'TWD': [extra, exposure, revenue, -funding, -loss]})
    results['TWD'] = results.TWD.map(lambda value: f'{value:,.0f}')
    st.table(results.set_index('Item'))
    st.metric('Estimated contribution', f'TWD {contribution:,.0f}')
    if exposure == 0:
        st.caption('No additional exposure.')
    elif revenue_rate < funding_rate:
        st.caption('Funding cost exceeds revenue before credit losses.')
    else:
        st.caption(f'Break-even loss rate: {revenue_rate-funding_rate:.1%} per month.')

st.write('Additional limit × additional utilization gives estimated exposure. Contribution is revenue minus funding costs and losses.')
st.caption('Hypothetical monthly rates, not actual profit. Historical default is not a financial loss rate. Excludes taxes, operating costs, capital and customer response.')

# Business recommendation
st.divider()
st.header('4. Recommendation and next steps')
st.write('I would not increase limits across the entire segment based only on historical default rates. First, I would investigate demand for more credit, affordability and customer impact.')
st.write('A proposed 90-day A/B test would compare the current policy with an offer of a 20% limit increase, subject to risk and affordability checks. I would track contribution per assigned customer, default, losses and complaints.')
st.caption('No experiment was conducted. Sample size and decision criteria still need validation.')
st.markdown('Data source: [UCI — Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), CC BY 4.0. Historical data from Taiwan, 2005; not Nubank data or a production credit decision tool.')
