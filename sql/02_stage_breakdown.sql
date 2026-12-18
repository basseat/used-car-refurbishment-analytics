-- Where the time goes: waiting vs working, per centre and stage
WITH ordered AS (
    SELECT e.*, c.centre_id, c.arrived_at,
           LAG(e.ended_at) OVER (PARTITION BY e.car_id ORDER BY e.started_at) AS prev_end
    FROM stage_events e
    JOIN cars c USING (car_id)
),
timed AS (
    SELECT centre_id, stage, car_id,
           date_diff('minute', COALESCE(prev_end, arrived_at), started_at) / 1440.0 AS wait_days,
           date_diff('minute', started_at, ended_at) / 1440.0                       AS work_days,
           labour_hours
    FROM ordered
)
SELECT centre_id, stage,
       COUNT(DISTINCT car_id)                                        AS cars_through_stage,
       ROUND(SUM(wait_days + work_days) / (SELECT COUNT(*) FROM cars c WHERE c.centre_id = t.centre_id), 2)
                                                                      AS days_per_car,
       ROUND(AVG(wait_days), 2)                                      AS avg_wait_days,
       ROUND(AVG(labour_hours), 2)                                   AS avg_labour_hours
FROM timed t
GROUP BY centre_id, stage
ORDER BY centre_id, days_per_car DESC;
