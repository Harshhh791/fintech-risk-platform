import os
import pandas as pd
import psycopg2
import streamlit as st
import time

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "fintech")
DB_USER = os.getenv("DB_USER", "fintech")
DB_PASS = os.getenv("DB_PASS", "fintech")


def load_data():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
    )

    df = pd.read_sql_query(
        "SELECT * FROM transactions ORDER BY event_time DESC LIMIT 1000", conn
    )

    conn.close()
    return df


st.title("FinTech Risk Dashboard")
st.caption("Auto-refreshing every 3 seconds")

df = load_data()

total_tx = len(df)
fraud_tx = df["is_fraud_pred"].sum()

st.metric("Total Transactions", total_tx)
st.metric("Fraud Predictions", fraud_tx)

st.subheader("Latest Transactions")
st.dataframe(df.head(20))

st.subheader("Fraud Score Distribution")
st.bar_chart(df["fraud_score"])

time.sleep(3)
st.rerun()