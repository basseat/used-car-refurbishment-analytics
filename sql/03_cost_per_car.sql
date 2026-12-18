-- Refurbishment cost and margin per car, including the cost of capital tied up in each car
-- Holding cost assumption: 0.08% of purchase price per day (depreciation + financing)
WITH car_cost AS (
    SELECT c.car_id, c.centre_id, c.purchase_price_eur, c.list_price_eur,
           date_diff('minute', c.arrived_at, c.ready_at) / 1440.0 AS days_in_production,
           SUM(e.labour_hours) * ce.labour_rate_eur_h            AS labour_cost,
           SUM(e.parts_cost_eur)                                 AS parts_cost
    FROM cars c
    JOIN stage_events e USING (car_id)
    JOIN centres ce USING (centre_id)
    GROUP BY c.car_id, c.centre_id, c.purchase_price_eur, c.list_price_eur, c.arrived_at, c.ready_at, ce.labour_rate_eur_h
)
SELECT centre_id,
       ROUND(AVG(labour_cost), 0)                                          AS labour_cost_per_car,
       ROUND(AVG(parts_cost), 0)                                           AS parts_cost_per_car,
       ROUND(AVG(days_in_production * purchase_price_eur * 0.0008), 0)     AS holding_cost_per_car,
       ROUND(AVG(labour_cost + parts_cost + days_in_production * purchase_price_eur * 0.0008), 0)
                                                                            AS total_refurb_cost_per_car,
       ROUND(AVG(list_price_eur - purchase_price_eur - labour_cost - parts_cost
                 - days_in_production * purchase_price_eur * 0.0008), 0)   AS gross_margin_per_car
FROM car_cost
GROUP BY centre_id
ORDER BY total_refurb_cost_per_car DESC;
