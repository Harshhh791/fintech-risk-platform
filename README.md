# Real-time transaction risk monitoring

A Python pipeline generates synthetic payments, scores each event and shows the latest transactions in a live dashboard. The project follows a payment from a Kafka message to a PostgreSQL row, a FastAPI response and a Streamlit view.

![Streamlit dashboard showing transaction activity and risk flags](Dashboard.png)

## How a payment moves through the system

```mermaid
flowchart LR
  G[Python generator] --> K[Kafka]
  K --> C[Risk scoring consumer]
  C --> P[(PostgreSQL)]
  P --> A[FastAPI]
  A --> D[Streamlit]
```

1. The [generator](services/generator/app.py) sends one simulated event per second to the `transactions` topic. Each event includes a user, device, merchant category, country, timestamp and amount.
2. The [consumer](services/consumer/app.py) applies a scoring rule and writes the event, score and binary flag to the [transactions table](db/init.sql). The table has indexes on event time and user ID.
3. The [API](services/api/app.py) serves aggregate metrics and recent transactions. The [dashboard](services/dashboard/app.py) refreshes every three seconds.

## Run locally

Install Docker with Compose, then run the following commands from a terminal.

```bash
git clone https://github.com/Harshhh791/fintech-risk-platform.git
cd fintech-risk-platform
docker compose up --build -d
docker compose ps
docker compose logs --tail=20 generator consumer
```

Allow Kafka and PostgreSQL to initialize. Once the consumer has stored its first rows, open the [dashboard](http://localhost:8501) or [interactive API docs](http://localhost:8000/docs). If the dashboard starts with an empty data frame, refresh it after the first records arrive.

| Request | What to check |
| --- | --- |
| [GET /health](http://localhost:8000/health) | API responds |
| [GET /metrics](http://localhost:8000/metrics) | Total count, flagged count and percentage |
| [GET /transactions?limit=5](http://localhost:8000/transactions?limit=5) | Five most recent transactions with scores and flags |

### Cross-check the dashboard

```bash
docker compose exec postgres psql -U fintech -d fintech
```

```sql
SELECT COUNT(*) AS total,
       SUM(is_fraud_pred) AS flagged,
       ROUND(100.0 * AVG(is_fraud_pred), 2) AS flagged_pct
FROM transactions;
```

Compare the result with the metrics endpoint. A small difference can occur while new events arrive. Use `\q` to leave psql and `docker compose stop` to pause the demo.

## What the score means

The rule starts at 0.05. Amounts above 300 add 0.45 and amounts above 1,000 add another 0.30. Selected merchant categories and countries add smaller increments. A score of at least 0.50 triggers a flag.

**The amount alone determines the current binary flag.** An amount of 300 can score at most 0.20, while 301 scores at least 0.50. Category and country change the score but cannot change that decision. The dashboard's fraud rate measures the share flagged by this rule. Measuring detection accuracy would require labeled outcomes.

## Implementation evidence

[Generator output](generator%20transactions.png) · [Consumer output](consumer.png) · [SQL checks](sql%20queries%20to%20cross%20check%20the%20pipeline.png) · [Compose configuration](docker-compose.yml)

This is a local demonstration with synthetic data and development settings. Keep it isolated from public networks.
