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
    GROUP BY
        a.customer_id,
        a.experiment_group
)

SELECT
    experiment_group,
    COUNT(*) AS assigned_customers,

    AVG(previous_orders) AS avg_previous_orders,
    STDDEV_SAMP(previous_orders) AS sd_previous_orders,

    AVG(previous_gmv) AS avg_previous_gmv,
    STDDEV_SAMP(previous_gmv) AS sd_previous_gmv,

    AVG(previous_discount) AS avg_previous_discount,
    STDDEV_SAMP(previous_discount) AS sd_previous_discount,

    AVG(previous_delivery_fees) AS avg_previous_delivery_fees,
    STDDEV_SAMP(previous_delivery_fees) AS sd_previous_delivery_fees,

    SUM(CASE WHEN previous_orders > 0 THEN 1 ELSE 0 END) AS active_customers

FROM customer_baseline
GROUP BY experiment_group
ORDER BY experiment_group;