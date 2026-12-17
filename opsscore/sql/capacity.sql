-- Team capacity for the next four weeks.
-- Available hours = weekly hours, minus the share of the 20 working days
-- that the person is on leave. Booked hours = sum of project assignments.
SELECT
  t.person,
  t.role,
  t.weekly_hours,
  t.pto_days_next_4_weeks,
  ROUND(t.weekly_hours * (1 - t.pto_days_next_4_weeks / 20.0), 1) AS available_hours,
  COALESCE(SUM(a.hours_per_week), 0) AS booked_hours,
  COUNT(a.project_id) AS projects,
  CAST(ROUND(100.0 * COALESCE(SUM(a.hours_per_week), 0)
       / NULLIF(t.weekly_hours * (1 - t.pto_days_next_4_weeks / 20.0), 0)) AS INTEGER) AS utilisation_pct
FROM team t
LEFT JOIN assignments a ON a.person = t.person
GROUP BY t.person
ORDER BY utilisation_pct DESC;
