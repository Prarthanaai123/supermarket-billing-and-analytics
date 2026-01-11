import streamlit as st
import plotly.express as px
from utils import load_transactions, load_products, daily_totals_forecast

def app():
    st.title("📊 Dashboard Overview")
    df = load_transactions()
    products = load_products()
    if df.empty:
        st.warning("No transaction data found. Run dataset generator first.")
        return

    # KPIs
    col1, col2, col3 = st.columns(3)
    total_rev = df['line_total'].sum()
    invoices = df['invoice_id'].nunique()
    customers = df['customer_id'].nunique()
    with col1:
        st.metric("Total Revenue (₹)", f"{total_rev:,.2f}")
    with col2:
        st.metric("Invoices", f"{invoices}")
    with col3:
        st.metric("Customers", f"{customers}")

    # Daily sales (small card)
    st.markdown('<div class="card">', unsafe_allow_html=True)
    daily = df.groupby('date')['line_total'].sum().reset_index().sort_values('date')
    fig = px.line(daily, x='date', y='line_total', labels={'line_total':'Sales'}, title='Daily Sales Trend')
    fig.update_layout(margin=dict(l=8,r=8,t=28,b=8), height=320, plot_bgcolor='#ffffff', paper_bgcolor='#ffffff', font=dict(color='#333333'))
    fig.update_xaxes(gridcolor='#e8e8e8')
    fig.update_yaxes(gridcolor='#e8e8e8')
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Category performance + Top products
    colA, colB = st.columns([1.2,1])
    with colA:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        cat = df.groupby('category')['line_total'].sum().reset_index().sort_values('line_total', ascending=False).head(8)
        fig2 = px.bar(cat, x='category', y='line_total', labels={'line_total':'Revenue'}, title='Category Performance')
        fig2.update_layout(margin=dict(l=8,r=8,t=28,b=8), height=300, plot_bgcolor='#ffffff', paper_bgcolor='#ffffff', font=dict(color='#333333'))
        fig2.update_xaxes(gridcolor='#e8e8e8')
        fig2.update_yaxes(gridcolor='#e8e8e8')
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with colB:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        top = df.groupby('product_name')['line_total'].sum().reset_index().sort_values('line_total', ascending=False).head(8)
        fig3 = px.pie(top, names='product_name', values='line_total', title='Top Products')
        fig3.update_layout(margin=dict(l=8,r=8,t=28,b=8), height=300, paper_bgcolor='#ffffff', font=dict(color='#333333'))
        st.plotly_chart(fig3, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Forecast quick metric
    st.markdown('<div class="card">', unsafe_allow_html=True)
    pred = daily_totals_forecast(df)
    if pred:
        st.subheader("Forecast")
        st.write(f"Predicted next-day total sales (simple linear): ₹{pred:,.0f}")
    else:
        st.write("Not enough data for forecast.")
    st.markdown('</div>', unsafe_allow_html=True)
