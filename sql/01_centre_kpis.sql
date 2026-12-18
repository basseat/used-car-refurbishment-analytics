-- Throughput, lead time and capacity use per production centre
WITH car_lead AS (
    SELECT c.car_id, c.centre_id,
           date_diff('minute', c.arrived_at, c.ready_at) / 1440.0 AS days_in_production
    FROM cars c
)
SELECT ce.centre_id,
       ce.country,
       COUNT(*)                                            AS cars_refurbished,
       ROUND(COUNT(*) / 26.0, 1)                           AS cars_per_week,
       ce.weekly_capacity,
       ROUND(COUNT(*) / 26.0 / ce.weekly_capacity, 3)      AS capacity_utilisation,
       ROUND(AVG(days_in_production), 2)                   AS avg_days,
       ROUND(MEDIAN(days_in_production), 2)                AS median_days,
       ROUND(QUANTILE_CONT(days_in_production, 0.9), 2)    AS p90_days
FROM car_lead cl
JOIN centres ce USING (centre_id)
GROUP BY ce.centre_id, ce.country, ce.weekly_capacity
ORDER BY avg_days DESC;
