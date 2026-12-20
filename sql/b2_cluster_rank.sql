-- B2: rank clusters within each city from worst to best late rate (delivered orders only)
WITH cluster_stats AS (
    SELECT city, cluster,
           COUNT(*) AS orders,
           SUM(delivery_minutes > 10) AS late_orders,
           1.0 * SUM(delivery_minutes > 10) / COUNT(*) AS late_rate,
           ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
    FROM orders_clean WHERE status = 'delivered'
    GROUP BY city, cluster
)
SELECT city, cluster, orders, late_orders, compliance_pct,
       DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate DESC) AS rank_worst_first
FROM cluster_stats
ORDER BY city, rank_worst_first;
