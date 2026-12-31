CREATE TABLE IF NOT EXISTS payments (
 id BIGSERIAL PRIMARY KEY,
 event_time TIMESTAMPTZ DEFAULT clock_timestamp(),
 payload JSONB NOT NULL,
 score DOUBLE PRECISION,
 is_fraud BOOLEAN,
 risk SMALLINT,
 reasons JSONB
);
CREATE OR REPLACE VIEW transactions AS SELECT id, event_time, payload->>'account_id' AS account_id,
 (payload->>'TransactionAmount')::float8 AS amount, payload->>'Location' AS location,
 score AS fraud_probability,is_fraud FROM payments;
CREATE TABLE IF NOT EXISTS vector_transactions (
 transaction_id TEXT PRIMARY KEY, account_id TEXT NOT NULL, event_time TIMESTAMPTZ NOT NULL,
 features REAL[] NOT NULL, score DOUBLE PRECISION NOT NULL, is_fraud BOOLEAN NOT NULL
);
CREATE TABLE IF NOT EXISTS alerts (
 id BIGSERIAL PRIMARY KEY, transaction_id TEXT REFERENCES vector_transactions,
 alert_type TEXT NOT NULL, created_at TIMESTAMPTZ DEFAULT now()
);
