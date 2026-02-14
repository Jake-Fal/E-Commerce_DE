{{
    config(
        materialized='table',
        schema='core'
    )
}}

WITH user_first_activity AS (
    SELECT
        user_id,
        MIN(event_timestamp) AS first_activity_at,
        MIN(event_date) AS first_activity_date
    FROM {{ ref('stg_user_events') }}
    GROUP BY user_id
),

user_order_stats AS (
    SELECT
        user_id,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(total_amount) AS lifetime_value,
        MIN(order_timestamp) AS first_order_at,
        MAX(order_timestamp) AS last_order_at
    FROM {{ ref('stg_orders') }}
    WHERE status != 'cancelled'
    GROUP BY user_id
),

user_activity_stats AS (
    SELECT
        user_id,
        COUNT(*) AS total_events,
        COUNT(DISTINCT CASE WHEN event_type = 'view' THEN event_id END) AS total_views,
        COUNT(DISTINCT CASE WHEN event_type = 'add_to_cart' THEN event_id END) AS total_add_to_cart,
        COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN event_id END) AS total_purchases,
        MAX(event_timestamp) AS last_activity_at
    FROM {{ ref('stg_user_events') }}
    GROUP BY user_id
)

SELECT
    ufa.user_id,

    -- First activity
    ufa.first_activity_at,
    ufa.first_activity_date,

    -- Activity stats
    COALESCE(uas.total_events, 0) AS total_events,
    COALESCE(uas.total_views, 0) AS total_views,
    COALESCE(uas.total_add_to_cart, 0) AS total_add_to_cart,
    COALESCE(uas.total_purchases, 0) AS total_purchases,
    uas.last_activity_at,

    -- Order stats
    COALESCE(uos.total_orders, 0) AS total_orders,
    COALESCE(uos.lifetime_value, 0) AS lifetime_value,
    uos.first_order_at,
    uos.last_order_at,

    -- Derived metrics
    CASE
        WHEN uos.total_orders > 0 THEN TRUE
        ELSE FALSE
    END AS has_purchased,

    CASE
        WHEN uos.total_orders > 1 THEN TRUE
        ELSE FALSE
    END AS is_repeat_customer,

    DATEDIFF(day, ufa.first_activity_date, CURRENT_DATE()) AS days_since_first_activity,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM user_first_activity ufa
LEFT JOIN user_activity_stats uas ON ufa.user_id = uas.user_id
LEFT JOIN user_order_stats uos ON ufa.user_id = uos.user_id
