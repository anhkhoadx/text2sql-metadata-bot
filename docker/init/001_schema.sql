CREATE TABLE IF NOT EXISTS campaigns (
  id BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
  id BIGSERIAL PRIMARY KEY,
  email TEXT NOT NULL,
  country TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS email_events (
  id BIGSERIAL PRIMARY KEY,
  campaign_id BIGINT NOT NULL REFERENCES campaigns(id),
  user_id BIGINT NOT NULL REFERENCES users(id),
  event_type TEXT NOT NULL CHECK (event_type IN ('send','open','click')),
  event_time TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS fct_campaign_daily (
  campaign_id BIGINT NOT NULL REFERENCES campaigns(id),
  day DATE NOT NULL,
  sends BIGINT NOT NULL,
  opens BIGINT NOT NULL,
  clicks BIGINT NOT NULL,
  PRIMARY KEY (campaign_id, day)
);

CREATE INDEX IF NOT EXISTS idx_email_events_time ON email_events(event_time);
CREATE INDEX IF NOT EXISTS idx_email_events_campaign ON email_events(campaign_id);
