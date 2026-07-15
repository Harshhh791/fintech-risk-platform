import time
import requests
import pandas as pd
import streamlit as st

API_URL = "http://api:8000"

st.title("FinTech Risk Dashboard")
st.caption("Auto-refreshing every 3 seconds")


metrics = requests.get(f"{API_URL}/metrics").json()
transactions = requests.get(f"{API_URL}/transactions").json()

df = pd.DataFrame(transactions)

st.metric("Total Transactions", metrics["total_transactions"])
st.metric("Fraud Predictions", metrics["fraud_transactions"])
st.metric("Fraud Rate %", metrics["fraud_rate"])

st.subheader("Latest Transactions")
st.dataframe(df)

st.subheader("Fraud Score Distribution")
st.bar_chart(df["fraud_score"])

time.sleep(3)
st.rerun()