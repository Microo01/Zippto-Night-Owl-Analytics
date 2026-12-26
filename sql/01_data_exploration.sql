
-- ZIPPTO NIGHT OWL
-- MISSION 10: DATA EXPLORATION

WITH launch_orders AS (
    SELECT *
    FROM clean_orders
    WHERE order_date >= DATE '2026-09-28'
)

SELECT
    'Total cleaned delivered orders' AS metric,
    COUNT(*)::DOUBLE AS result
FROM clean_orders

UNION ALL

SELECT
    'Orders since launch',
    COUNT(*)::DOUBLE
FROM launch_orders

UNION ALL

SELECT
    'Night orders since launch',
    COUNT(*)::DOUBLE
FROM launch_orders
WHERE is_night = TRUE

UNION ALL

SELECT
    'Day orders since launch',
    COUNT(*)::DOUBLE
FROM launch_orders
WHERE is_night = FALSE

UNION ALL

SELECT
    'Unique cities',
    COUNT(DISTINCT city)::DOUBLE
FROM clean_orders

UNION ALL

SELECT
    'Night order share percentage',
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_night)
        / NULLIF(COUNT(*), 0), 2
    )
FROM launch_orders;
