WITH activity AS (
 SELECT DISTINCT e.player_id, CAST(julianday(date(e.event_time))-julianday(date(p.registered_at)) AS INTEGER) AS day
 FROM events e JOIN players p USING(player_id)
 WHERE e.event_type='session_start' AND date(e.event_time)<=date(:as_of) AND e.event_time>=p.registered_at
), player_metrics AS (
 SELECT p.player_id, date(p.registered_at) cohort,
 MAX(CASE WHEN a.day=1 THEN 1 ELSE 0 END) d1,
 MAX(CASE WHEN a.day=7 THEN 1 ELSE 0 END) d7,
 MAX(CASE WHEN a.day=30 THEN 1 ELSE 0 END) d30,
 MAX(CASE WHEN a.day BETWEEN 7 AND 30 THEN 1 ELSE 0 END) rolling7
 FROM players p LEFT JOIN activity a USING(player_id) WHERE date(p.registered_at)<=date(:as_of) GROUP BY p.player_id
), finance AS (
 SELECT p.player_id, COALESCE(SUM(t.amount_cents),0) revenue,
 MAX(CASE WHEN t.kind='purchase' THEN 1 ELSE 0 END) payer
 FROM players p LEFT JOIN transactions t ON t.player_id=p.player_id AND t.occurred_at>=p.registered_at
 AND date(t.occurred_at)<=date(:as_of) AND date(t.occurred_at)<=date(p.registered_at,'+30 days')
 WHERE date(p.registered_at)<=date(:as_of) GROUP BY p.player_id
)
SELECT m.cohort, COUNT(*) cohort_size,
 CASE WHEN date(m.cohort,'+1 day')<=date(:as_of) THEN ROUND(1.0*SUM(d1)/COUNT(*),4) END AS d1_retention,
 CASE WHEN date(m.cohort,'+7 days')<=date(:as_of) THEN ROUND(1.0*SUM(d7)/COUNT(*),4) END AS d7_retention,
 CASE WHEN date(m.cohort,'+30 days')<=date(:as_of) THEN ROUND(1.0*SUM(d30)/COUNT(*),4) END AS d30_retention,
 CASE WHEN date(m.cohort,'+30 days')<=date(:as_of) THEN ROUND(1.0*SUM(rolling7)/COUNT(*),4) END AS rolling_d7_to_d30,
 CASE WHEN date(m.cohort,'+30 days')<=date(:as_of) THEN ROUND(1.0*SUM(f.payer)/COUNT(*),4) END AS payer_conversion,
 CASE WHEN date(m.cohort,'+30 days')<=date(:as_of) THEN ROUND(1.0*SUM(f.revenue)/COUNT(*)/100,2) END AS arpu_usd_observed_ltv,
 CASE WHEN date(m.cohort,'+30 days')<=date(:as_of) THEN ROUND(1.0*SUM(f.revenue)/NULLIF(SUM(f.payer),0)/100,2) END AS arppu_usd
FROM player_metrics m JOIN finance f USING(player_id) GROUP BY m.cohort ORDER BY m.cohort;
