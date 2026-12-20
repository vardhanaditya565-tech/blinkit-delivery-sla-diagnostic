-- B1: orders, late orders and compliance by day-part (delivered orders only)
WITH labelled AS (
    SELECT *,
           CASE
               WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 7 AND 10 THEN 'Morning 07-10'
               WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 11 AND 14 THEN 'Midday 11-14'
               WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 15 AND 18 THEN 'Afternoon 15-18'
               WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 THEN 'Evening 19-21'
               ELSE 'Night 22-23'
           END AS day_part
    FROM orders_clean WHERE status = 'delivered'
)
SELECT day_part,
       COUNT(*) AS orders,
       SUM(delivery_minutes > 10) AS late_orders,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM labelled
GROUP BY day_part
ORDER BY MIN(CAST(STRFTIME('%H', order_ts) AS INTEGER));
