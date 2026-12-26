
-- ==========================================
-- 07. PRE-EXPERIMENT BASELINE ANALYSIS
-- ZIPTTO NIGHT OWL
-- ==========================================

-- 1. Compare customer activity before assignment

WITH customer_baseline AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        COUNT(o.order_id) AS previous_orders,
        COALESCE(SUM(o.gmv), 0) AS previous_gmv,
        COALESCE(SUM(o.discount), 0) AS previous_discount,
        COALESCE(SUM(o.delivery_fee), 0) AS previous_delivery_fees
    FROM experiment_assignment a
    LEFT JOIN clean_orders o
        ON a.customer_id = o.customer_id
        AND o.order_date < a.assigned_at
    GROUP BY 1, 2
)

SELECT
    experiment_group,
    COUNT(*) AS assigned_customers,

    SUM(CASE WHEN previous_orders > 0
        THEN 1 ELSE 0 END) AS previous_active_customers,

    ROUND(AVG(previous_orders), 3) AS avg_previous_orders,

    ROUND(AVG(previous_gmv), 2) AS avg_previous_gmv,

    ROUND(AVG(previous_discount), 2) AS avg_previous_discount,

    ROUND(AVG(previous_delivery_fees), 2)
        AS avg_previous_delivery_fees

FROM customer_baseline
GROUP BY experiment_group
ORDER BY experiment_group;


-- 2. Compare previous order frequency

WITH customer_baseline AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        COUNT(o.order_id) AS previous_orders
    FROM experiment_assignment a
    LEFT JOIN clean_orders o
        ON a.customer_id = o.customer_id
        AND o.order_date < a.assigned_at
    GROUP BY 1, 2
)

SELECT
    experiment_group,

    COUNT(*) FILTER (
        WHERE previous_orders = 0
    ) AS zero_previous_orders,

    COUNT(*) FILTER (
        WHERE previous_orders = 1
    ) AS one_previous_order,

    COUNT(*) FILTER (
        WHERE previous_orders BETWEEN 2 AND 5
    ) AS two_to_five_orders,

    COUNT(*) FILTER (
        WHERE previous_orders > 5
    ) AS more_than_five_orders

FROM customer_baseline
GROUP BY experiment_group
ORDER BY experiment_group;


-- 3. Pre-experiment night vs day behaviour

SELECT
    a.experiment_group,

    COUNT(o.order_id) AS previous_total_orders,

    COUNT(o.order_id) FILTER (
        WHERE o.is_night = TRUE
    ) AS previous_night_orders,

    COUNT(o.order_id) FILTER (
        WHERE o.is_night = FALSE
    ) AS previous_day_orders,

    ROUND(AVG(o.gmv), 2) AS previous_avg_order_value

FROM experiment_assignment a

LEFT JOIN clean_orders o
    ON a.customer_id = o.customer_id
    AND o.order_date < a.assigned_at

GROUP BY a.experiment_group
ORDER BY a.experiment_group;
