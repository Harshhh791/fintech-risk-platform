import os
import psycopg2
from fastapi import FastAPI

app = FastAPI(title="Fintech Risk API")

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "fintech")
DB_USER = os.getenv("DB_USER", "fintech")
DB_PASS = os.getenv("DB_PASS", "fintech")


def get_conn():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM transactions")
    total_tx = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM transactions WHERE is_fraud_pred = 1")
    fraud_tx = cur.fetchone()[0]

    conn.close()

    fraud_rate = 0

    if total_tx > 0:
        fraud_rate = round((fraud_tx / total_tx) * 100, 2)

    return {
        "total_transactions": total_tx,
        "fraud_transactions": fraud_tx,
        "fraud_rate": fraud_rate,
    }


@app.get("/transactions")
def transactions(limit: int = 20):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT
            event_time,
            user_id,
            merchant_category,
            amount,
            country,
            fraud_score,
            is_fraud_pred
        FROM transactions
        ORDER BY event_time DESC
        LIMIT %s
        """,
        (limit,),
    )

    rows = cur.fetchall()

    conn.close()

    results = []

    for row in rows:
        results.append(
            {
                "event_time": str(row[0]),
                "user_id": row[1],
                "merchant_category": row[2],
                "amount": float(row[3]),
                "country": row[4],
                "fraud_score": float(row[5]),
                "is_fraud_pred": bool(row[6]),
            }
        )

    return results