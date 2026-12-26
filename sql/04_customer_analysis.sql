
-- ==========================================
-- 04. CUSTOMER ANALYSIS
-- Zippto Night Owl Round 2
-- ==========================================

-- 1. Overall customer overview

SELECT
    COUNT(DISTINCT customer_id) AS total_customers,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 1.0 / COUNT(DISTINCT customer_id), 2
    ) AS orders_per_customer
FROM clean_orders;


-- 2. Customer order frequency

SELECT
    customer_id,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS avg_order_value
FROM clean_orders
GROUP BY customer_id
ORDER BY total_orders DESC
LIMIT 10;


-- 3. Customer segmentation by order frequency

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS order_count
    FROM clean_orders
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN order_count = 1 THEN 'One-time'
        WHEN order_count BETWEEN 2 AND 5 THEN 'Occasional'
        ELSE 'Frequent'
    END AS customer_segment,
    COUNT(*) AS customers,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    ) AS percentage
FROM customer_orders
GROUP BY customer_segment
ORDER BY customers DESC;


-- 4. City-wise customer distribution

SELECT
    city,
    COUNT(DISTINCT customer_id) AS unique_customers,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS avg_order_value
FROM clean_orders
GROUP BY city
ORDER BY total_orders DESC;


-- 5. Night vs Day customer behaviour

SELECT
    CASE
        WHEN is_night = 1 THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(DISTINCT customer_id) AS unique_customers,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS avg_order_value
FROM clean_orders
GROUP BY period
ORDER BY period;
