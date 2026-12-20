-- X1 (extension): compliance by distance bucket, all clusters and excluding the weakest cluster
SELECT CASE WHEN distance_km < 1.0 THEN 'under 1.0 km'
            WHEN distance_km <= 1.5 THEN '1.0 to 1.5 km'
            ELSE 'over 1.5 km' END AS distance_bucket,
       COUNT(*) AS orders,
       SUM(delivery_minutes > 10) AS late_orders,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM orders_clean WHERE status = 'delivered'
GROUP BY distance_bucket
ORDER BY MIN(distance_km);

SELECT CASE WHEN distance_km < 1.0 THEN 'under 1.0 km'
            WHEN distance_km <= 1.5 THEN '1.0 to 1.5 km'
            ELSE 'over 1.5 km' END AS distance_bucket,
       COUNT(*) AS orders,
       SUM(delivery_minutes > 10) AS late_orders,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered' AND cluster <> 'Whitefield'
GROUP BY distance_bucket
ORDER BY MIN(distance_km);
