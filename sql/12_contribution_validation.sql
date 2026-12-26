
-- 12. Customer-level contribution validation
-- Rebuild order contribution and exact store-night allocation.

WITH order_contribution AS (
    SELECT
        o.order_id,
        o.customer_id,
        a.experiment_group,
        o.store_id,
        o.order_date,
        o.order_hour,

        0.22 * (
            o.gmv - o.discount + COALESCE(o.refund_gmv, 0)
        ) AS goods_margin_after_refunds,

        o.delivery_fee AS delivery_fee_revenue,
        7.0 AS packaging_cost,
        r.rider_cost_per_order AS rider_cost,

        CASE
            WHEN o.is_night AND s.night_enabled THEN 1
            ELSE 0
        END AS night_enabled_order

    FROM clean_orders o

    JOIN experiment_assignment a
        ON o.customer_id = a.customer_id
        AND o.order_date >= a.assigned_at

    LEFT JOIN cost_rider_by_hour r
        ON o.order_hour = r.hour

    LEFT JOIN stores s
        ON o.store_id = s.store_id
),

-- Contribution before fixed night-store cost
order_contribution_base AS (
    SELECT *,
        goods_margin_after_refunds
        + delivery_fee_revenue
        - packaging_cost
        - rider_cost AS contribution_before_night_cost
    FROM order_contribution
),

-- Count night orders for each store and date
store_night_totals AS (
    SELECT
        store_id,
        order_date,
        COUNT(*) AS total_orders
    FROM order_contribution_base
    WHERE night_enabled_order = 1
    GROUP BY store_id, order_date
),

-- Allocate each store-night's ₹2,300 cost
order_level_contribution AS (
    SELECT
        o.customer_id,
        o.experiment_group,

        o.contribution_before_night_cost

        - CASE
            WHEN o.night_enabled_order = 1
            THEN 2300.0 / t.total_orders
            ELSE 0
          END AS final_order_contribution

    FROM order_contribution_base o

    LEFT JOIN store_night_totals t
        ON o.store_id = t.store_id
        AND o.order_date = t.order_date
),

-- Sum contribution for each customer
customer_contribution AS (
    SELECT
        customer_id,
        experiment_group,
        SUM(final_order_contribution) AS contribution
    FROM order_level_contribution
    GROUP BY customer_id, experiment_group
)

-- Keep all 42,000 assigned customers, including zero-order customers
SELECT
    a.customer_id,
    a.experiment_group,
    COALESCE(c.contribution, 0) AS contribution

FROM experiment_assignment a

LEFT JOIN customer_contribution c
    ON a.customer_id = c.customer_id
    AND a.experiment_group = c.experiment_group

ORDER BY a.customer_id;
