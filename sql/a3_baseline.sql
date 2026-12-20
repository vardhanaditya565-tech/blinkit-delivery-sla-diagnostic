-- A3: overall, by-city and by-week SLA compliance (on time = delivery_minutes <= 10, delivered orders only)
SELECT COUNT(*) AS delivered_orders,
       SUM(delivery_minutes <= 10) AS on_time_orders,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM orders_clean WHERE status = 'delivered';

SELECT city,
       COUNT(*) AS delivered_orders,
       SUM(delivery_minutes <= 10) AS on_time_orders,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM orders_clean WHERE status = 'delivered'
GROUP BY city ORDER BY city;

SELECT CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week,
       COUNT(*) AS delivered_orders,
       SUM(delivery_minutes <= 10) AS on_time_orders,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM orders_clean WHERE status = 'delivered'
GROUP BY week ORDER BY week;
