
WITH customer_changes AS (
    SELECT
        a.customer_id,
        a.experiment_group,

        COUNT(*) FILTER (
            WHERE o.order_date < a.assigned_at
        ) AS previous_orders,

        COUNT(*) FILTER (
            WHERE o.order_date >= a.assigned_at
        ) AS experiment_orders,

        COALESCE(SUM(o.gmv - o.discount) FILTER (
            WHERE o.order_date < a.assigned_at
        ), 0) AS previous_net_gmv,

        COALESCE(SUM(o.gmv - o.discount) FILTER (
            WHERE o.order_date >= a.assigned_at
        ), 0) AS experiment_net_gmv

    FROM experiment_assignment a
    LEFT JOIN clean_orders o
        ON a.customer_id = o.customer_id
    GROUP BY a.customer_id, a.experiment_group, a.assigned_at
),

changes AS (
    SELECT
        experiment_group,
        experiment_orders - previous_orders AS order_change,
        experiment_net_gmv - previous_net_gmv AS gmv_change
    FROM customer_changes
)

SELECT
    experiment_group,
    COUNT(*) AS customers,

    ROUND(AVG(order_change), 4) AS avg_order_change,
    ROUND(STDDEV_SAMP(order_change), 4) AS sd_order_change,

    ROUND(AVG(gmv_change), 2) AS avg_gmv_change,
    ROUND(STDDEV_SAMP(gmv_change), 2) AS sd_gmv_change

FROM changes
GROUP BY experiment_group
ORDER BY experiment_group;
