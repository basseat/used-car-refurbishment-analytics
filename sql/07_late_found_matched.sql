-- Late-found damage effect, controlled for damage severity.
-- Late-found cars tend to be more damaged, so a raw comparison overstates the cost.
-- Compare within damage bands, then weight by where late-found cars sit.
WITH car_cost AS (
    SELECT c.car_id, c.late_found_damage, c.purchase_price_eur,
           LEAST(FLOOR(c.damage_score / 2), 3)                   AS damage_band,
           date_diff('minute', c.arrived_at, c.ready_at) / 1440.0 AS days_in_production,
           SUM(e.labour_hours)                                   AS labour_hours,
           SUM(e.labour_hours) * ce.labour_rate_eur_h            AS labour_cost,
           SUM(e.parts_cost_eur)                                 AS parts_cost,
           MAX(CASE WHEN e.stage = 'rework' THEN 1 ELSE 0 END)   AS reworked
    FROM cars c
    JOIN stage_events e USING (car_id)
    JOIN centres ce USING (centre_id)
    GROUP BY c.car_id, c.late_found_damage, c.purchase_price_eur, c.damage_score,
             c.arrived_at, c.ready_at, ce.labour_rate_eur_h
),
bands AS (
    SELECT damage_band,
           SUM(CASE WHEN late_found_damage THEN 1 ELSE 0 END)                         AS late_cars,
           AVG(CASE WHEN late_found_damage THEN days_in_production END)
         - AVG(CASE WHEN NOT late_found_damage THEN days_in_production END)           AS extra_days,
           AVG(CASE WHEN late_found_damage THEN labour_hours END)
         - AVG(CASE WHEN NOT late_found_damage THEN labour_hours END)                 AS extra_labour_hours,
           AVG(CASE WHEN late_found_damage THEN labour_cost END)
         - AVG(CASE WHEN NOT late_found_damage THEN labour_cost END)                  AS extra_labour_cost,
           AVG(CASE WHEN late_found_damage THEN parts_cost END)
         - AVG(CASE WHEN NOT late_found_damage THEN parts_cost END)                   AS extra_parts_cost,
           AVG(CASE WHEN late_found_damage THEN reworked END)
         - AVG(CASE WHEN NOT late_found_damage THEN reworked END)                     AS extra_rework_rate
    FROM car_cost
    GROUP BY damage_band
)
SELECT 'weighted' AS damage_band,
       SUM(late_cars)                                              AS late_cars,
       SUM(extra_days * late_cars) / SUM(late_cars)               AS extra_days,
       SUM(extra_labour_hours * late_cars) / SUM(late_cars)       AS extra_labour_hours,
       SUM(extra_labour_cost * late_cars) / SUM(late_cars)        AS extra_labour_cost,
       SUM(extra_parts_cost * late_cars) / SUM(late_cars)         AS extra_parts_cost,
       SUM(extra_rework_rate * late_cars) / SUM(late_cars)        AS extra_rework_rate
FROM bands
UNION ALL
SELECT CAST(damage_band AS VARCHAR), late_cars, extra_days, extra_labour_hours, extra_labour_cost,
       extra_parts_cost, extra_rework_rate
FROM bands;
