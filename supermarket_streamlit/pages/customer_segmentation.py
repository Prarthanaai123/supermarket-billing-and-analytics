import streamlit as st
import plotly.express as px
from utils import load_transactions, customer_segmentation

def app():
    st.title("👥 Customer Segmentation")
    df = load_transactions()
    if df.empty:
        st.warning("No data.")
        return

    seg, kmeans = customer_segmentation(df)
    if seg.empty:
        st.write("Not enough data to segment customers.")
        return

    fig = px.pie(seg.groupby('cluster').size().reset_index(name='count'), names='cluster', values='count', title='Cluster Distribution')
    fig.update_layout(height=320, margin=dict(l=8,r=8,t=28,b=8), paper_bgcolor='#ffffff', font=dict(color='#333333'))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Top customers (by monetary)")
    top = df.groupby('customer_id')['line_total'].sum().reset_index().sort_values('line_total', ascending=False).head(10)
    st.dataframe(top)
