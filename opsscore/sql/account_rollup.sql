-- One row per customer with what the health score needs:
-- delivery project, open tickets by priority, and account-level NPS.
SELECT
  a.account_id,
  a.account_name,
  a.region,
  a.segment,
  a.arr_eur,
  a.cs_owner,
  a.contract_signed,
  p.project_id,
  p.phase,
  p.project_manager,
  (SELECT COUNT(*) FROM tickets t
     WHERE t.account_id = a.account_id AND t.status <> 'Resolved' AND t.priority = 'P1') AS open_p1,
  (SELECT COUNT(*) FROM tickets t
     WHERE t.account_id = a.account_id AND t.status <> 'Resolved' AND t.priority = 'P2') AS open_p2,
  (SELECT COUNT(*) FROM nps_responses r WHERE r.account_id = a.account_id) AS nps_responses,
  (SELECT CAST(ROUND(100.0 * (SUM(r.score >= 9) - SUM(r.score <= 6)) / COUNT(*)) AS INTEGER)
     FROM nps_responses r WHERE r.account_id = a.account_id) AS account_nps
FROM accounts a
LEFT JOIN projects p ON p.account_id = a.account_id
ORDER BY a.account_id;
