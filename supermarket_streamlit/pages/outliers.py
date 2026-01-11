import streamlit as st
from utils import load_transactions
import numpy as np

def app():
    st.title("⚠️ Outlier Detection")
    df = load_transactions()
    if df.empty:
        st.warning("No data found.")
        return

    totals = df.groupby('invoice_id')['line_total'].sum().values
    if len(totals) < 4:
        st.write("Not enough data to compute outliers.")
        return
    q1 = np.percentile(totals,25)
    q3 = np.percentile(totals,75)
    iqr = q3 - q1
    low = q1 - 1.5 * iqr
    high = q3 + 1.5 * iqr
    out_idx = np.where((totals < low) | (totals > high))[0]
    st.write(f"Found {len(out_idx)} outlier invoices.")
    st.write("Outlier invoice totals (sample):")
    st.dataframe(totals[out_idx][:50])
