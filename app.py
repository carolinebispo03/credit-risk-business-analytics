from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

# Load the analysis results
folder = Path(__file__).resolve().parent / 'results'
df = pd.read_csv(folder / 'dashboard_segments.csv')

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
st.write('I started with logistic regression. Accuracy was 80.78%, but recall was only 27.96%. I compared five models and expanded the feature set from 7 to 43.')
st.caption('Follow-up experiment: 18,000 training, 6,000 validation and 6,000 test customers.')
comparison = pd.read_csv(folder / 'credit_feature_comparison.csv')
comparison = comparison[(comparison.features == 'expanded') & (comparison.split == 'test')]
columns = ['model', 'accuracy', 'precision', 'recall', 'roc_auc']
summary = comparison[columns].copy()
for col in ['accuracy', 'precision', 'recall']:
    summary[col] = summary[col].map(lambda value: f'{value:.2%}')
summary['roc_auc'] = summary['roc_auc'].map(lambda value: f'{value:.3f}')
st.table(summary.set_index('model'))
st.caption('Test results, 43 features, threshold 50%. LightGBM had the highest validation ROC AUC.')
thresholds = pd.read_csv(folder / 'credit_feature_thresholds.csv')
choice = st.selectbox('LightGBM classification threshold', ['25.76% — selected on validation', '50% — original'])
scenario = 'selected_on_validation' if choice.startswith('25') else 'default'
model = thresholds[(thresholds.scenario == scenario) & (thresholds.split == 'test')].iloc[0]
a, b, c, d = st.columns(4)
a.metric('Accuracy', f'{model.accuracy:.2%}')
b.metric('Precision', f'{model.precision:.2%}')
c.metric('Recall', f'{model.recall:.2%}')
d.metric('ROC AUC', f'{model.roc_auc:.3f}')
st.table(pd.DataFrame([[int(model.tn), int(model.fp)], [int(model.fn), int(model.tp)]],
                      index=['Actual no default', 'Actual default'],
                      columns=['Predicted no default', 'Predicted default']))
st.write(f'The model identified {int(model.tp):,} actual defaults, missed {int(model.fn):,} and incorrectly flagged {int(model.fp):,} non-defaulting customers.')
st.write('The adjusted threshold targeted 50% precision on validation, but reached 48.60% on test. I would investigate the missed defaults and look for additional payment history, active debts, account balances, cash flow and income. These data are not available here.')
st.caption('The test set has been explored before. New data are needed for independent evaluation. This is not a production score.')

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
