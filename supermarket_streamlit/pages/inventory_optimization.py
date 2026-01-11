import streamlit as st
from utils import load_transactions, load_products, reorder_suggestions
import pandas as pd

def app():
    st.title("📦 Inventory Optimization")
    tx = load_transactions()
    products = load_products()
    if tx.empty or products.empty:
        st.warning("Transactions or products data missing.")
        return

    suggestions = reorder_suggestions(tx, products, days_threshold=15)
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Products needing reorder (days_left < 15)")
    st.dataframe(suggestions[suggestions['reorder']].head(20))
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Products sorted by days_left")
    st.dataframe(suggestions[['product_id','name','category','stock','avg_daily','days_left']].head(40))
    st.markdown('</div>', unsafe_allow_html=True)
