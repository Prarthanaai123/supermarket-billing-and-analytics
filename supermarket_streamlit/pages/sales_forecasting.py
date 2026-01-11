import streamlit as st
import plotly.express as px
from utils import load_transactions, daily_totals_forecast
import pandas as pd

def app():
    st.title("📈 Sales Forecasting")
    df = load_transactions()
    if df.empty:
        st.warning("No data found.")
        return

    daily = df.groupby('date')['line_total'].sum().reset_index().sort_values('date')
    fig = px.line(daily, x='date', y='line_total', title='Daily Sales (Historic)')
    fig.update_layout(height=380, margin=dict(l=8,r=8,t=28,b=8), plot_bgcolor='#ffffff', paper_bgcolor='#ffffff', font=dict(color='#333333'))
    fig.update_xaxes(gridcolor='#e8e8e8')
    fig.update_yaxes(gridcolor='#e8e8e8')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Forecast (simple linear model)")
    pred = daily_totals_forecast(df)
    if pred:
        st.metric("Next-day predicted sales (₹)", f"{pred:,.0f}")

    st.markdown("---")
    st.write("You can extend this page to use more advanced models (RandomForest, ARIMA or Prophet).")
