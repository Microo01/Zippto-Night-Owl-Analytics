
-- ==========================================
-- 05. EXPERIMENT ANALYSIS
-- Zippto Night Owl Round 2
-- Control vs Free Delivery
-- ==========================================

-- 1. Experiment group distribution

SELECT
    experiment_group,
    COUNT(DISTINCT customer_id) AS assigned_customers
FROM experiment_assignment
GROUP BY experiment_group
ORDER BY experiment_group;


-- 2. Build customer-level experiment outcomes

CREATE OR REPLACE TEMP TABLE experiment_customer_outcomes AS

SELECT
    a.customer_id,
    a.experiment_group,

    COUNT(o.order_id) AS total_orders,

    COALESCE(SUM(o.gmv), 0) AS total_gmv,

    AVG(o.gmv) AS avg_order_value,

    AVG(o.delivered_minutes) AS avg_delivery_minutes,

    SUM(
        CASE
            WHEN o.order_id IS NOT NULL
             AND o.delivered_minutes <= o.promised_minutes
            THEN 1 ELSE 0
        END
    ) AS on_time_orders

FROM experiment_assignment a

LEFT JOIN clean_orders o
    ON a.customer_id = o.customer_id
    AND o.order_date >= a.assigned_at

GROUP BY
    a.customer_id,
    a.experiment_group;


-- 3. Main experiment performance

SELECT
    experiment_group,

    COUNT(*) AS assigned_customers,

    SUM(
        CASE WHEN total_orders > 0
        THEN 1 ELSE 0 END
    ) AS customers_with_orders,

    ROUND(
        SUM(CASE WHEN total_orders > 0 THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    ) AS customer_conversion_pct,

    SUM(total_orders) AS total_orders,

    ROUND(
        SUM(total_orders) * 1.0 / COUNT(*), 2
    ) AS orders_per_assigned_customer,

    ROUND(SUM(total_gmv), 2) AS total_gmv,

    ROUND(
        SUM(total_gmv) / COUNT(*), 2
    ) AS gmv_per_assigned_customer,

    ROUND(
        SUM(total_gmv) / NULLIF(SUM(total_orders), 0), 2
    ) AS avg_order_value,

    ROUND(
        AVG(avg_delivery_minutes), 2
    ) AS avg_customer_delivery_minutes

FROM experiment_customer_outcomes
GROUP BY experiment_group
ORDER BY experiment_group;


-- 4. Repeat customer behaviour

SELECT
    experiment_group,

    COUNT(*) AS assigned_customers,

    SUM(
        CASE WHEN total_orders >= 2
        THEN 1 ELSE 0 END
    ) AS repeat_customers,

    ROUND(
        SUM(CASE WHEN total_orders >= 2 THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    ) AS repeat_customer_pct,

    ROUND(AVG(total_orders), 2) AS avg_orders_per_customer

FROM experiment_customer_outcomes
GROUP BY experiment_group
ORDER BY experiment_group;


-- 5. On-time delivery performance

SELECT
    a.experiment_group,

    COUNT(o.order_id) AS delivered_orders,

    SUM(
        CASE
            WHEN o.delivered_minutes <= o.promised_minutes
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,

    ROUND(
        SUM(
            CASE
                WHEN o.delivered_minutes <= o.promised_minutes
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(o.order_id), 0),
        2
    ) AS on_time_delivery_pct

FROM experiment_assignment a

LEFT JOIN clean_orders o
    ON a.customer_id = o.customer_id
    AND o.order_date >= a.assigned_at

GROUP BY a.experiment_group
ORDER BY a.experiment_group;



-- 6. Statistical significance inputs

SELECT
    experiment_group,
    COUNT(*) AS customers,

    ROUND(AVG(total_orders), 4) AS avg_orders,
    ROUND(STDDEV_SAMP(total_orders), 4) AS sd_orders,

    ROUND(AVG(total_gmv), 4) AS avg_gmv,
    ROUND(STDDEV_SAMP(total_gmv), 4) AS sd_gmv,

    ROUND(
        AVG(CASE WHEN total_orders > 0 THEN 1.0 ELSE 0.0 END),
        4
    ) AS conversion_rate,

    ROUND(
        STDDEV_SAMP(
            CASE WHEN total_orders > 0 THEN 1.0 ELSE 0.0 END
        ),
        4
    ) AS sd_conversion

FROM experiment_customer_outcomes
GROUP BY experiment_group
ORDER BY experiment_group;

-- 7. Delivery fee verification by experiment group

SELECT
    a.experiment_group,

    COUNT(o.order_id) AS total_orders,

    ROUND(SUM(o.delivery_fee), 2) AS total_delivery_fees,

    ROUND(AVG(o.delivery_fee), 2) AS avg_delivery_fee,

    COUNT(*) FILTER (
        WHERE o.delivery_fee = 0
    ) AS zero_fee_orders,

    COUNT(*) FILTER (
        WHERE o.delivery_fee > 0
    ) AS paid_delivery_orders

FROM experiment_assignment a

JOIN clean_orders o
    ON a.customer_id = o.customer_id
    AND o.order_date >= a.assigned_at

GROUP BY a.experiment_group
ORDER BY a.experiment_group;