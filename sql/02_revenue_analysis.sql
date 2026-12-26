
-- MISSION 11: REVENUE ANALYSIS

SELECT
    city,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(discount), 2) AS total_discount,
    ROUND(SUM(gmv - discount), 2) AS net_revenue,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM clean_orders
GROUP BY city
ORDER BY net_revenue DESC;


-- NIGHT VS DAY REVENUE

SELECT
    CASE
        WHEN is_night THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(discount), 2) AS total_discount,
    ROUND(SUM(gmv - discount), 2) AS net_revenue,
    ROUND(AVG(gmv), 2) AS average_order_value

FROM clean_orders
GROUP BY is_night
ORDER BY is_night DESC;
