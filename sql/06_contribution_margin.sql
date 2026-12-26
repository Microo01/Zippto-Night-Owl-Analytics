
-- 06. Contribution Margin Analysis

CREATE OR REPLACE TEMP TABLE order_contribution AS
SELECT
    o.order_id,
    o.customer_id,
    a.experiment_group,
    o.store_id,
    o.order_date,
    o.order_hour,
    o.is_night,
    o.gmv,
    o.discount,
    o.refund_gmv,
    o.delivery_fee,

    0.22 * (o.gmv - o.discount + COALESCE(o.refund_gmv, 0))
        AS goods_margin_after_refunds,

    o.delivery_fee
        AS delivery_fee_revenue,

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
    ON o.store_id = s.store_id;


-- 1. Order-level contribution before fixed night-store cost

CREATE OR REPLACE TEMP TABLE order_contribution_base AS
SELECT *,
    goods_margin_after_refunds
    + delivery_fee_revenue
    - packaging_cost
    - rider_cost AS contribution_before_night_cost
FROM order_contribution;


-- 2. Experiment-group night order shares

CREATE OR REPLACE TEMP TABLE group_night_shares AS
SELECT
    experiment_group,
    COUNT(*) FILTER (WHERE night_enabled_order = 1) AS night_orders,
    SUM(night_enabled_order) * 1.0
        / SUM(SUM(night_enabled_order)) OVER () AS night_order_share
FROM order_contribution_base
GROUP BY experiment_group;


-- 3. Total fixed night-store cost

CREATE OR REPLACE TEMP TABLE fixed_night_cost AS
SELECT
    COUNT(*) AS enabled_stores,
    56 AS nights,
    2300.0 AS cost_per_store_night,
    COUNT(*) * 56 * 2300.0 AS total_fixed_night_cost
FROM stores
WHERE night_enabled = TRUE;


-- 4. Customer-level contribution, including allocated fixed cost

CREATE OR REPLACE TEMP TABLE customer_contribution AS
WITH customer_base AS (
    SELECT
        customer_id,
        experiment_group,
        COUNT(*) AS orders,
        SUM(contribution_before_night_cost) AS contribution_before_night_cost
    FROM order_contribution_base
    GROUP BY customer_id, experiment_group
),
group_totals AS (
    SELECT
        experiment_group,
        SUM(contribution_before_night_cost) AS group_contribution_before_night
    FROM customer_base
    GROUP BY experiment_group
)
SELECT
    a.customer_id,
    a.experiment_group,
    COALESCE(c.orders, 0) AS orders,
    COALESCE(c.contribution_before_night_cost, 0)
        AS contribution_before_night_cost,
    COALESCE(g.group_contribution_before_night, 0)
        AS group_contribution_before_night
FROM experiment_assignment a
LEFT JOIN customer_base c
    ON a.customer_id = c.customer_id
    AND a.experiment_group = c.experiment_group
LEFT JOIN group_totals g
    ON a.experiment_group = g.experiment_group;


-- 5. Exact store-night cost allocation

WITH store_night_orders AS (
    SELECT
        store_id,
        order_date,
        experiment_group,
        COUNT(*) AS group_orders
    FROM order_contribution_base
    WHERE night_enabled_order = 1
    GROUP BY store_id, order_date, experiment_group
),

store_night_totals AS (
    SELECT
        store_id,
        order_date,
        SUM(group_orders) AS total_orders
    FROM store_night_orders
    GROUP BY store_id, order_date
),

allocated_cost AS (
    SELECT
        g.experiment_group,
        SUM(2300.0 * g.group_orders / t.total_orders)
            AS allocated_night_cost
    FROM store_night_orders g
    JOIN store_night_totals t
        ON g.store_id = t.store_id
        AND g.order_date = t.order_date
    GROUP BY g.experiment_group
),

group_totals AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_customers,
        SUM(orders) AS total_orders,
        SUM(contribution_before_night_cost)
            AS contribution_before_night_cost
    FROM customer_contribution
    GROUP BY experiment_group
),

night_summary AS (
    SELECT
        experiment_group,
        COUNT(*) FILTER (
            WHERE night_enabled_order = 1
        ) AS night_orders
    FROM order_contribution_base
    GROUP BY experiment_group
)

SELECT
    g.experiment_group,
    g.assigned_customers,
    g.total_orders,

    ROUND(g.contribution_before_night_cost, 2)
        AS contribution_before_night_cost,

    ROUND(a.allocated_night_cost, 2)
        AS allocated_night_cost,

    ROUND(
        g.contribution_before_night_cost - a.allocated_night_cost,
        2
    ) AS contribution_after_night_cost,

    ROUND(
        (g.contribution_before_night_cost - a.allocated_night_cost)
        / g.assigned_customers,
        2
    ) AS contribution_per_customer,

    ROUND(
        (g.contribution_before_night_cost - a.allocated_night_cost)
        / g.total_orders,
        2
    ) AS contribution_per_order,

    n.night_orders,

    ROUND(
        100.0 * n.night_orders /
        SUM(n.night_orders) OVER (),
        2
    ) AS night_order_share_pct

FROM group_totals g
JOIN allocated_cost a
    ON g.experiment_group = a.experiment_group
JOIN night_summary n
    ON g.experiment_group = n.experiment_group
ORDER BY g.experiment_group;
