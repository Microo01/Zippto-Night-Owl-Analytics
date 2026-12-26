-- ==========================================
-- 03 DELIVERY PERFORMANCE ANALYSIS
-- ZIPTTO NIGHT OWL
-- ==========================================

-- 1. Overall delivery performance

SELECT
    COUNT(*) AS total_orders,
    ROUND(AVG(delivered_minutes), 2) AS avg_delivery_minutes,
    ROUND(AVG(promised_minutes), 2) AS avg_promised_minutes,
    ROUND(AVG(delivered_minutes - promised_minutes), 2)
        AS avg_delay_minutes
FROM clean_orders;


-- 2. On-time vs delayed deliveries

SELECT
    CASE
        WHEN delivered_minutes <= promised_minutes
        THEN 'On Time'
        ELSE 'Delayed'
    END AS delivery_status,

    COUNT(*) AS total_orders,

    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage

FROM clean_orders
GROUP BY delivery_status;


-- 3. City-wise delivery performance

SELECT
    city,
    COUNT(*) AS total_orders,
    ROUND(AVG(delivered_minutes), 2) AS avg_delivery_minutes,
    ROUND(AVG(promised_minutes), 2) AS avg_promised_minutes,
    ROUND(
        AVG(delivered_minutes - promised_minutes), 2
    ) AS avg_delay_minutes

FROM clean_orders
GROUP BY city
ORDER BY avg_delivery_minutes DESC;


-- 4. Night vs Day delivery performance

SELECT
    CASE
        WHEN is_night THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS total_orders,

    ROUND(AVG(delivered_minutes), 2) AS avg_delivery_minutes,

    ROUND(AVG(promised_minutes), 2) AS avg_promised_minutes,

    ROUND(
        AVG(delivered_minutes - promised_minutes), 2
    ) AS avg_delay_minutes

FROM clean_orders
GROUP BY period;


-- 5. Hour-wise delivery performance

SELECT
    order_hour,
    COUNT(*) AS total_orders,
    ROUND(AVG(delivered_minutes), 2) AS avg_delivery_minutes,
    ROUND(
        AVG(delivered_minutes - promised_minutes), 2
    ) AS avg_delay_minutes

FROM clean_orders
GROUP BY order_hour
ORDER BY order_hour;

-- 6. Delay distribution

SELECT
    COUNT(*) AS total_orders,

    SUM(CASE
        WHEN delivered_minutes > promised_minutes
        THEN 1 ELSE 0
    END) AS delayed_orders,

    SUM(CASE
        WHEN delivered_minutes <= promised_minutes
        THEN 1 ELSE 0
    END) AS on_time_orders,

    ROUND(AVG(
        delivered_minutes - promised_minutes
    ), 2) AS avg_delay_minutes,

    ROUND(AVG(
        CASE
            WHEN delivered_minutes > promised_minutes
            THEN delivered_minutes - promised_minutes
        END
    ), 2) AS avg_delay_among_delayed

FROM clean_orders;

-- END OF DELIVERY PERFORMANCE ANALYSIS