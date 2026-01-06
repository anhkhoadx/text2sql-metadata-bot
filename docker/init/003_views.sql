-- Create semantic "dim_*" views to match the catalog.
-- The physical tables are `campaigns` and `users`.

CREATE OR REPLACE VIEW dim_campaign AS
SELECT
  id AS campaign_id,
  name,
  created_at
FROM campaigns;

CREATE OR REPLACE VIEW dim_user AS
SELECT
  id AS user_id,
  email,
  country,
  created_at
FROM users;
