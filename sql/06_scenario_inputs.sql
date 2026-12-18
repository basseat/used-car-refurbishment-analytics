-- Baseline inputs for the scenario model (per car, network-wide)
WITH car_cost AS (
    SELECT c.car_id, c.centre_id, c.late_found_damage, c.purchase_price_eur, c.list_price_eur,
           date_diff('minute', c.arrived_at, c.ready_at) / 1440.0 AS days_in_production,
           SUM(e.labour_hours)                                   AS labour_hours,
           SUM(e.labour_hours) * ce.labour_rate_eur_h            AS labour_cost,
           SUM(e.parts_cost_eur)                                 AS parts_cost,
           SUM(CASE WHEN e.stage = 'rework' THEN e.labour_hours * ce.labour_rate_eur_h ELSE 0 END)
         + SUM(CASE WHEN e.stage = 'quality_control' AND e.attempt = 2 THEN e.labour_hours * ce.labour_rate_eur_h ELSE 0 END)
                                                                 AS rework_cost,
           MAX(CASE WHEN e.stage = 'rework' THEN 1 ELSE 0 END)   AS reworked
    FROM cars c
    JOIN stage_events e USING (car_id)
    JOIN centres ce USING (centre_id)
    GROUP BY c.car_id, c.centre_id, c.late_found_damage, c.purchase_price_eur, c.list_price_eur,
             c.arrived_at, c.ready_at, ce.labour_rate_eur_h
)
SELECT 'all' AS grp, COUNT(*) AS cars, AVG(days_in_production) AS avg_days, AVG(labour_hours) AS avg_labour_hours,
       AVG(labour_cost) AS avg_labour_cost, AVG(parts_cost) AS avg_parts_cost, AVG(purchase_price_eur) AS avg_purchase,
       AVG(purchase_price_eur * 0.0008) AS holding_cost_per_day, AVG(reworked) AS rework_rate,
       SUM(rework_cost) / NULLIF(SUM(reworked), 0) AS cost_per_rework,
       AVG(list_price_eur - purchase_price_eur - labour_cost - parts_cost - days_in_production * purchase_price_eur * 0.0008) AS margin_per_car
FROM car_cost
UNION ALL
SELECT CASE WHEN late_found_damage THEN 'late_found' ELSE 'found_at_inspection' END,
       COUNT(*), AVG(days_in_production), AVG(labour_hours), AVG(labour_cost), AVG(parts_cost), AVG(purchase_price_eur),
       AVG(purchase_price_eur * 0.0008), AVG(reworked), SUM(rework_cost) / NULLIF(SUM(reworked), 0),
       AVG(list_price_eur - purchase_price_eur - labour_cost - parts_cost - days_in_production * purchase_price_eur * 0.0008)
FROM car_cost
GROUP BY late_found_damage
UNION ALL
SELECT 'centre_' || centre_id, COUNT(*), AVG(days_in_production), AVG(labour_hours), AVG(labour_cost), AVG(parts_cost),
       AVG(purchase_price_eur), AVG(purchase_price_eur * 0.0008), AVG(reworked),
       SUM(rework_cost) / NULLIF(SUM(reworked), 0),
       AVG(list_price_eur - purchase_price_eur - labour_cost - parts_cost - days_in_production * purchase_price_eur * 0.0008)
FROM car_cost
GROUP BY centre_id;
