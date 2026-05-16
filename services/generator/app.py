import json
import os
import random
import time
from datetime import datetime, timezone
from kafka.errors import NoBrokersAvailable

from kafka import KafkaProducer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")
TOPIC = os.getenv("TOPIC", "transactions")

producer = None

while producer is None:
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        )
        print("[generator] connected to Kafka")
    except NoBrokersAvailable:
        print("[generator] waiting for Kafka...")
        time.sleep(5)

MERCHANTS = ["grocery", "fuel", "electronics", "restaurant", "travel", "pharmacy", "luxury"]
COUNTRIES = ["US", "CA", "MX", "IN", "GB", "FR", "AE"]
DEVICES = ["ios", "android", "web"]

def make_event():
    user_id = f"u{random.randint(1, 500):04d}"
    amount = round(max(1.0, random.gauss(45, 30)), 2)

    if random.random() < 0.03:
        amount = round(random.uniform(300, 2500), 2)

    return {
        "event_time": datetime.now(timezone.utc).isoformat(),
        "user_id": user_id,
        "merchant_category": random.choice(MERCHANTS),
        "amount": amount,
        "country": random.choice(COUNTRIES),
        "device_id": random.choice(DEVICES),
    }

print(f"[generator] producing to topic={TOPIC} on {KAFKA_BOOTSTRAP}")

while True:
    event = make_event()
    producer.send(TOPIC, event)
    producer.flush()
    print("[generator] sent:", event)
    time.sleep(1)