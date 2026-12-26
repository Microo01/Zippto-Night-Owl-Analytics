
-- ZIPTTO: NIGHT STORE COST ALLOCATION AUDIT

-- QUERY 1: Count all eligible night orders,
-- including customers outside the experiment.

WITH night_orders AS (
    SELECT
        o.order_id,
        o.store_id,
        o.order_date,
        o.customer_id
    FROM clean_orders o
    JOIN stores s
        ON o.store_id = s.store_id
    WHERE o.is_night = TRUE
      AND s.night_enabled = TRUE
      AND o.order_date >= (
          SELECT MIN(assigned_at)
          FROM experiment_assignment
      )
)
SELECT
    COUNT(*) AS all_night_orders,
    COUNT(DISTINCT customer_id) AS all_night_customers,
    COUNT(DISTINCT store_id || '_' || CAST(order_date AS VARCHAR))
        AS active_store_nights
FROM night_orders;


-- QUERY 2: Allocate each store-night cost using
-- ALL delivered night orders as the denominator.

WITH all_night_orders AS (
    SELECT
        o.order_id,
        o.store_id,
        o.order_date,
        o.customer_id
    FROM clean_orders o
    JOIN stores s
        ON o.store_id = s.store_id
    WHERE o.is_night = TRUE
      AND s.night_enabled = TRUE
      AND o.order_date >= (
          SELECT MIN(assigned_at)
          FROM experiment_assignment
      )
),

all_store_night_totals AS (
    SELECT
        store_id,
        order_date,
        COUNT(*) AS all_orders
    FROM all_night_orders
    GROUP BY store_id, order_date
),

experiment_store_night_orders AS (
    SELECT
        o.store_id,
        o.order_date,
        a.experiment_group,
        COUNT(*) AS experiment_orders
    FROM all_night_orders o
    JOIN experiment_assignment a
        ON o.customer_id = a.customer_id
       AND o.order_date >= a.assigned_at
    GROUP BY
        o.store_id,
        o.order_date,
        a.experiment_group
),

group_allocation AS (
    SELECT
        e.experiment_group,
        SUM(
            2300.0 * e.experiment_orders / t.all_orders
        ) AS allocated_cost
    FROM experiment_store_night_orders e
    JOIN all_store_night_totals t
        ON e.store_id = t.store_id
       AND e.order_date = t.order_date
    GROUP BY e.experiment_group
)

SELECT
    experiment_group,
    ROUND(allocated_cost, 2) AS corrected_allocated_cost
FROM group_allocation
ORDER BY experiment_group;


-- QUERY 3: Calculate how much cost belongs to
-- experiment customers versus non-experiment customers.

WITH all_night_orders AS (
    SELECT
        o.order_id,
        o.store_id,
        o.order_date,
        o.customer_id
    FROM clean_orders o
    JOIN stores s
        ON o.store_id = s.store_id
    WHERE o.is_night = TRUE
      AND s.night_enabled = TRUE
      AND o.order_date >= (
          SELECT MIN(assigned_at)
          FROM experiment_assignment
      )
),

store_night_totals AS (
    SELECT
        store_id,
        order_date,
        COUNT(*) AS all_orders
    FROM all_night_orders
    GROUP BY store_id, order_date
),

experiment_orders AS (
    SELECT
        o.store_id,
        o.order_date,
        COUNT(*) AS experiment_orders
    FROM all_night_orders o
    JOIN experiment_assignment a
        ON o.customer_id = a.customer_id
       AND o.order_date >= a.assigned_at
    GROUP BY o.store_id, o.order_date
),

allocation AS (
    SELECT
        SUM(
            2300.0 * e.experiment_orders / t.all_orders
        ) AS experiment_cost
    FROM experiment_orders e
    JOIN store_night_totals t
        ON e.store_id = t.store_id
       AND e.order_date = t.order_date
)

SELECT
    ROUND(experiment_cost, 2) AS experiment_allocated_cost,
    ROUND(2060800.0 - experiment_cost, 2)
        AS cost_not_allocated_to_experiment,
    2060800.0 AS total_assumed_fixed_night_cost
FROM allocation;
