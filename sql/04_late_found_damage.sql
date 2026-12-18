-- What damage missed at inspection costs: late-found vs found-at-inspection cars
WITH car_cost AS (
    SELECT c.car_id, c.centre_id, c.late_found_damage, c.purchase_price_eur,
           date_diff('minute', c.arrived_at, c.ready_at) / 1440.0 AS days_in_production,
           SUM(e.labour_hours) * ce.labour_rate_eur_h            AS labour_cost,
           SUM(e.parts_cost_eur)                                 AS parts_cost,
           MAX(CASE WHEN e.stage = 'rework' THEN 1 ELSE 0 END)   AS reworked
    FROM cars c
    JOIN stage_events e USING (car_id)
    JOIN centres ce USING (centre_id)
    GROUP BY c.car_id, c.centre_id, c.late_found_damage, c.purchase_price_eur, c.arrived_at, c.ready_at, ce.labour_rate_eur_h
)
SELECT late_found_damage,
       COUNT(*)                                               AS cars,
       ROUND(COUNT(*) * 1.0 / SUM(COUNT(*)) OVER (), 3)       AS share_of_cars,
       ROUND(AVG(days_in_production), 2)                      AS avg_days,
       ROUND(AVG(reworked), 3)                                AS rework_rate,
       ROUND(AVG(labour_cost + parts_cost), 0)                AS direct_cost_per_car,
       ROUND(AVG(days_in_production * purchase_price_eur * 0.0008), 0) AS holding_cost_per_car
FROM car_cost
GROUP BY late_found_damage
ORDER BY late_found_damage;
