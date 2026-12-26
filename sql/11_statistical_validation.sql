
-- Export full-precision customer-level experiment changes

SELECT
    a.customer_id,
    a.experiment_group,

    COUNT(*) FILTER (
        WHERE o.order_date < a.assigned_at
    ) AS previous_orders,

    COUNT(*) FILTER (
        WHERE o.order_date >= a.assigned_at
    ) AS experiment_orders,

    COALESCE(
        SUM(o.gmv - o.discount) FILTER (
            WHERE o.order_date < a.assigned_at
        ), 0
    ) AS previous_net_gmv,

    COALESCE(
        SUM(o.gmv - o.discount) FILTER (
            WHERE o.order_date >= a.assigned_at
        ), 0
    ) AS experiment_net_gmv

FROM experiment_assignment a
LEFT JOIN clean_orders o
    ON a.customer_id = o.customer_id

GROUP BY
    a.customer_id,
    a.experiment_group,
    a.assigned_at

ORDER BY a.customer_id;
