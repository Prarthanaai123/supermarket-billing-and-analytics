import streamlit as st
from pages import dashboard, sales_forecasting, customer_segmentation, market_basket, inventory_optimization, outliers

st.set_page_config(page_title="Smart Supermarket", layout="wide", initial_sidebar_state="expanded")

# Light theme styling
st.markdown("""
<style>
.stApp {
    font-family: 'Segoe UI', Roboto, sans-serif;
    background-color: #f5f5f5;
}
.stSidebar {
    background-color: #e8e8e8;
}
.card {
    padding: 12px;
    border-radius: 10px;
    background: #ffffff;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    margin-bottom: 12px;
}
.metric-container {
    background-color: #fafafa;
    padding: 15px;
    border-radius: 8px;
}
h1, h2, h3 {
    color: #333333;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("Smart Supermarket")
page = st.sidebar.radio("Navigate", [
    "Dashboard",
    "Sales Forecasting",
    "Customer Segmentation",
    "Market Basket",
    "Inventory Optimization",
    "Outliers"
])

if page == "Dashboard":
    dashboard.app()
elif page == "Sales Forecasting":
    sales_forecasting.app()
elif page == "Customer Segmentation":
    customer_segmentation.app()
elif page == "Market Basket":
    market_basket.app()
elif page == "Inventory Optimization":
    inventory_optimization.app()
elif page == "Outliers":
    outliers.app()
