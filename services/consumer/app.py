import json
import os
from datetime import datetime
import time

import numpy as np
import psycopg2
from kafka import KafkaConsumer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")
TOPIC = os.getenv("TOPIC", "transactions")

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "fintech")
DB_USER = os.getenv("DB_USER", "fintech")
DB_PASS = os.getenv("DB_PASS", "fintech")

def connect_db():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def fraud_score(event: dict) -> float:
    amount = float(event["amount"])
    merchant = event["merchant_category"]
    country = event["country"]

    score = 0.05

    if amount > 300:
        score += 0.45
    if amount > 1000:
        score += 0.30
    if merchant in ["luxury", "travel", "electronics"]:
        score += 0.10
    if country in ["AE", "FR", "IN"]:
        score += 0.05

    return float(min(score, 0.99))

def insert_row(conn, event, is_fraud_pred, score):
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO transactions
            (event_time, user_id, merchant_category, amount, country, device_id, is_fraud_pred, fraud_score)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                datetime.fromisoformat(event["event_time"].replace("Z", "+00:00")),
                event["user_id"],
                event["merchant_category"],
                event["amount"],
                event["country"],
                event["device_id"],
                int(is_fraud_pred),
                float(score),
            )
        )
    conn.commit()

print(f"[consumer] reading topic={TOPIC} from {KAFKA_BOOTSTRAP}")

while True:
    try:
        consumer = KafkaConsumer(
            TOPIC,
            bootstrap_servers=KAFKA_BOOTSTRAP,
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            auto_offset_reset="earliest",
            enable_auto_commit=True,
            group_id="fintech-consumer-group",
        )
        print("[consumer] connected to Kafka")
        break
    except Exception as e:
        print(f"[consumer] waiting for Kafka... {e}")
        time.sleep(5)

conn = connect_db()

for msg in consumer:
    event = msg.value
    score = fraud_score(event)
    is_fraud_pred = score >= 0.50
    insert_row(conn, event, is_fraud_pred, score)
    print(f"[consumer] stored: user={event['user_id']} amount={event['amount']} score={score:.2f} fraud={is_fraud_pred}")