-- Quality: rework rate per centre and how much of it follows late-found damage
WITH flags AS (
    SELECT c.car_id, c.centre_id, c.late_found_damage,
           MAX(CASE WHEN e.stage = 'rework' THEN 1 ELSE 0 END) AS reworked
    FROM cars c JOIN stage_events e USING (car_id)
    GROUP BY c.car_id, c.centre_id, c.late_found_damage
)
SELECT centre_id,
       ROUND(AVG(reworked), 3)                                            AS rework_rate,
       ROUND(AVG(late_found_damage::INT), 3)                              AS late_found_rate,
       ROUND(SUM(CASE WHEN reworked = 1 AND late_found_damage THEN 1 ELSE 0 END) * 1.0
             / NULLIF(SUM(reworked), 0), 3)                               AS rework_share_from_late_found
FROM flags
GROUP BY centre_id
ORDER BY rework_rate DESC;
