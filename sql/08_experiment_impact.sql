
WITH customer_periods AS (
    SELECT
        a.customer_id,
        a.experiment_group,

        COUNT(*) FILTER (
            WHERE o.order_date < a.assigned_at
        ) AS previous_orders,

        COALESCE(SUM(o.gmv - o.discount) FILTER (
            WHERE o.order_date < a.assigned_at
        ), 0) AS previous_net_gmv,

        COUNT(*) FILTER (
            WHERE o.order_date >= a.assigned_at
        ) AS experiment_orders,

        COALESCE(SUM(o.gmv - o.discount) FILTER (
            WHERE o.order_date >= a.assigned_at
        ), 0) AS experiment_net_gmv,

        COALESCE(SUM(o.delivery_fee) FILTER (
            WHERE o.order_date >= a.assigned_at
        ), 0) AS experiment_delivery_fees

    FROM experiment_assignment a
    LEFT JOIN clean_orders o
        ON a.customer_id = o.customer_id
    GROUP BY
        a.customer_id,
        a.experiment_group,
        a.assigned_at
)

SELECT
    experiment_group,
    COUNT(*) AS assigned_customers,

    ROUND(AVG(previous_orders), 3) AS avg_previous_orders,
    ROUND(AVG(experiment_orders), 3) AS avg_experiment_orders,

    ROUND(AVG(experiment_orders - previous_orders), 3)
        AS avg_order_change,

    ROUND(AVG(previous_net_gmv), 2) AS avg_previous_net_gmv,
    ROUND(AVG(experiment_net_gmv), 2) AS avg_experiment_net_gmv,

    ROUND(AVG(experiment_net_gmv - previous_net_gmv), 2)
        AS avg_net_gmv_change,

    ROUND(AVG(experiment_delivery_fees), 2)
        AS avg_experiment_delivery_fees

FROM customer_periods
GROUP BY experiment_group
ORDER BY experiment_group;
