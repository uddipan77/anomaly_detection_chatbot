-- infra/postgres/init.sql
CREATE TABLE IF NOT EXISTS network_traffic (
  id BIGSERIAL PRIMARY KEY,
  ts TIMESTAMPTZ NOT NULL,

  -- Raw features (we store them as JSONB so schema changes don't break us)
  features JSONB NOT NULL,

  -- Optional label if present in dataset (0/1), can be null for "serving data"
  label INTEGER,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Fast range queries on time
CREATE INDEX IF NOT EXISTS idx_network_traffic_ts ON network_traffic (ts);

-- Useful for feature searching later (optional)
CREATE INDEX IF NOT EXISTS idx_network_traffic_features_gin ON network_traffic USING GIN (features);
