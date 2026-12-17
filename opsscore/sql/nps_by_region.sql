-- NPS by region for one survey wave.
-- NPS = % promoters (9-10) minus % detractors (0-6). Passives (7-8) count
-- in the total but in neither group. Response rate = responses / invites.
WITH responses AS (
  SELECT a.region, r.score
  FROM nps_responses r
  JOIN accounts a ON a.account_id = r.account_id
  WHERE r.survey = :survey
),
invites AS (
  SELECT a.region, SUM(i.invited) AS invited
  FROM nps_invites i
  JOIN accounts a ON a.account_id = i.account_id
  WHERE i.survey = :survey
  GROUP BY a.region
),
by_region AS (
  SELECT
    region,
    COUNT(*) AS responses,
    SUM(score >= 9) AS promoters,
    SUM(score BETWEEN 7 AND 8) AS passives,
    SUM(score <= 6) AS detractors
  FROM responses
  GROUP BY region
)
SELECT
  b.region,
  b.responses,
  b.promoters,
  b.passives,
  b.detractors,
  CAST(ROUND(100.0 * (b.promoters - b.detractors) / b.responses) AS INTEGER) AS nps,
  i.invited,
  CAST(ROUND(100.0 * b.responses / i.invited) AS INTEGER) AS response_rate_pct
FROM by_region b
LEFT JOIN invites i ON i.region = b.region
ORDER BY nps ASC;
