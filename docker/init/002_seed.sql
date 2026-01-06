INSERT INTO campaigns (name, created_at)
SELECT
  'Campaign ' || gs::text,
  NOW() - (random() * interval '120 days')
FROM generate_series(1, 20) gs
ON CONFLICT DO NOTHING;

INSERT INTO users (email, country, created_at)
SELECT
  'user' || gs::text || '@example.com',
  (ARRAY['VN','TH','SG','MY','PH','ID','JP','KR','US','UK'])[1 + (random()*9)::int],
  NOW() - (random() * interval '200 days')
FROM generate_series(1, 500) gs
ON CONFLICT DO NOTHING;

DO $$
DECLARE
  d DATE;
  c BIGINT;
  sends INT;
  opens INT;
  clicks INT;
BEGIN
  FOR d IN SELECT (CURRENT_DATE - offs)::date FROM generate_series(0, 89) offs LOOP
    FOR c IN SELECT id FROM campaigns LOOP
      sends := (50 + (random()*250)::int);
      opens := (sends * (0.10 + random()*0.40))::int;
      clicks := (opens * (0.05 + random()*0.30))::int;

      INSERT INTO email_events (campaign_id, user_id, event_type, event_time)
      SELECT c, (SELECT id FROM users ORDER BY random() LIMIT 1), 'send',
             (d::timestamptz + (random()*interval '1 day'))
      FROM generate_series(1, sends);

      INSERT INTO email_events (campaign_id, user_id, event_type, event_time)
      SELECT c, (SELECT id FROM users ORDER BY random() LIMIT 1), 'open',
             (d::timestamptz + (random()*interval '1 day'))
      FROM generate_series(1, opens);

      INSERT INTO email_events (campaign_id, user_id, event_type, event_time)
      SELECT c, (SELECT id FROM users ORDER BY random() LIMIT 1), 'click',
             (d::timestamptz + (random()*interval '1 day'))
      FROM generate_series(1, clicks);
    END LOOP;
  END LOOP;
END $$;

TRUNCATE TABLE fct_campaign_daily;

INSERT INTO fct_campaign_daily (campaign_id, day, sends, opens, clicks)
SELECT
  campaign_id,
  DATE_TRUNC('day', event_time)::date AS day,
  COUNT(*) FILTER (WHERE event_type='send') AS sends,
  COUNT(*) FILTER (WHERE event_type='open') AS opens,
  COUNT(*) FILTER (WHERE event_type='click') AS clicks
FROM email_events
GROUP BY 1,2;
