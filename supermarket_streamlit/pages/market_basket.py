import streamlit as st
from utils import load_transactions, apriori_rules

def app():
    st.title("🧺 Market Basket Analysis")
    df = load_transactions()
    if df.empty:
        st.warning("No data.")
        return

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Frequent Itemsets & Rules")
    frequent, rules = apriori_rules(df[['invoice_id','product_name']].copy(), min_support=0.01, min_threshold=0.3)
    if frequent is None:
        st.write("Apriori analysis failed or not enough data.")
    else:
        st.write("Top frequent itemsets (support):")
        st.dataframe(frequent.head(12))
        st.write("Top association rules:")
        st.dataframe(rules[['antecedents','consequents','support','confidence','lift']].head(12))
    st.markdown('</div>', unsafe_allow_html=True)
