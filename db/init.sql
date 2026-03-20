CREATE TABLE IF NOT EXISTS transactions (
  id SERIAL PRIMARY KEY,
  event_time TIMESTAMP NOT NULL,
  user_id TEXT NOT NULL,
  merchant_category TEXT NOT NULL,
  amount NUMERIC(12,2) NOT NULL,
  country TEXT NOT NULL,
  device_id TEXT NOT NULL,
  is_fraud_pred INTEGER NOT NULL,
  fraud_score NUMERIC(6,4) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_transactions_time ON transactions(event_time);
CREATE INDEX IF NOT EXISTS idx_transactions_user ON transactions(user_id);