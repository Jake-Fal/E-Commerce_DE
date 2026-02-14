{{
    config(
        materialized='table',
        schema='metrics'
    )
}}

WITH daily_funnel AS (
    SELECT
        event_date,
        COUNT(DISTINCT CASE WHEN view_count > 0 THEN user_id END) AS users_with_views,
        COUNT(DISTINCT CASE WHEN add_to_cart_count > 0 THEN user_id END) AS users_with_cart_adds,
        COUNT(DISTINCT CASE WHEN purchase_count > 0 THEN user_id END) AS users_with_purchases,
        SUM(view_count) AS total_views,
        SUM(add_to_cart_count) AS total_cart_adds,
        SUM(purchase_count) AS total_purchases,
        SUM(orders_placed) AS total_orders,
        SUM(total_order_value) AS total_order_value
    FROM {{ ref('fact_user_activity') }}
    GROUP BY event_date
),

date_range AS (
    SELECT DISTINCT date_day
    FROM {{ ref('dim_date') }}
    WHERE date_day >= (SELECT MIN(event_date) FROM {{ ref('fact_user_activity') }})
        AND date_day <= CURRENT_DATE()
)

SELECT
    d.date_day AS metric_date,

    -- User funnel
    COALESCE(f.users_with_views, 0) AS users_with_views,
    COALESCE(f.users_with_cart_adds, 0) AS users_with_cart_adds,
    COALESCE(f.users_with_purchases, 0) AS users_with_purchases,

    -- Event counts
    COALESCE(f.total_views, 0) AS total_views,
    COALESCE(f.total_cart_adds, 0) AS total_cart_adds,
    COALESCE(f.total_purchases, 0) AS total_purchases,
    COALESCE(f.total_orders, 0) AS total_orders,
    COALESCE(f.total_order_value, 0) AS total_order_value,

    -- User-level conversion rates
    CASE
        WHEN COALESCE(f.users_with_views, 0) > 0
        THEN COALESCE(f.users_with_cart_adds, 0)::FLOAT / f.users_with_views
        ELSE 0
    END AS user_view_to_cart_rate,

    CASE
        WHEN COALESCE(f.users_with_cart_adds, 0) > 0
        THEN COALESCE(f.users_with_purchases, 0)::FLOAT / f.users_with_cart_adds
        ELSE 0
    END AS user_cart_to_purchase_rate,

    CASE
        WHEN COALESCE(f.users_with_views, 0) > 0
        THEN COALESCE(f.users_with_purchases, 0)::FLOAT / f.users_with_views
        ELSE 0
    END AS user_view_to_purchase_rate,

    -- Event-level conversion rates
    CASE
        WHEN COALESCE(f.total_views, 0) > 0
        THEN COALESCE(f.total_cart_adds, 0)::FLOAT / f.total_views
        ELSE 0
    END AS event_view_to_cart_rate,

    CASE
        WHEN COALESCE(f.total_cart_adds, 0) > 0
        THEN COALESCE(f.total_purchases, 0)::FLOAT / f.total_cart_adds
        ELSE 0
    END AS event_cart_to_purchase_rate,

    CASE
        WHEN COALESCE(f.total_views, 0) > 0
        THEN COALESCE(f.total_purchases, 0)::FLOAT / f.total_views
        ELSE 0
    END AS event_view_to_purchase_rate,

    -- Average order value
    CASE
        WHEN COALESCE(f.total_orders, 0) > 0
        THEN COALESCE(f.total_order_value, 0)::FLOAT / f.total_orders
        ELSE 0
    END AS avg_order_value,

    -- 7-day rolling averages
    AVG(f.users_with_purchases) OVER (
        ORDER BY d.date_day
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS purchasers_7d_avg,

    AVG(CASE
        WHEN COALESCE(f.users_with_views, 0) > 0
        THEN COALESCE(f.users_with_purchases, 0)::FLOAT / f.users_with_views
        ELSE 0
    END) OVER (
        ORDER BY d.date_day
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS conversion_rate_7d_avg,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM date_range d
LEFT JOIN daily_funnel f ON d.date_day = f.event_date
ORDER BY d.date_day
