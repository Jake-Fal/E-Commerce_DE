{{
    config(
        materialized='table',
        schema='core'
    )
}}

WITH daily_user_events AS (
    SELECT
        user_id,
        event_date,
        COUNT(*) AS total_events,
        COUNT(DISTINCT CASE WHEN event_type = 'view' THEN event_id END) AS view_count,
        COUNT(DISTINCT CASE WHEN event_type = 'add_to_cart' THEN event_id END) AS add_to_cart_count,
        COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN event_id END) AS purchase_count,
        COUNT(DISTINCT product_id) AS unique_products_viewed,
        COUNT(DISTINCT session_id) AS session_count,
        MIN(event_timestamp) AS first_event_at,
        MAX(event_timestamp) AS last_event_at
    FROM {{ ref('stg_user_events') }}
    GROUP BY user_id, event_date
),

daily_orders AS (
    SELECT
        user_id,
        order_date,
        COUNT(DISTINCT order_id) AS orders_placed,
        SUM(total_amount) AS total_order_value
    FROM {{ ref('stg_orders') }}
    WHERE status != 'cancelled'
    GROUP BY user_id, order_date
)

SELECT
    -- IDs
    e.user_id,
    e.event_date,

    -- Event metrics
    e.total_events,
    e.view_count,
    e.add_to_cart_count,
    e.purchase_count,
    e.unique_products_viewed,
    e.session_count,
    e.first_event_at,
    e.last_event_at,

    -- Order metrics
    COALESCE(o.orders_placed, 0) AS orders_placed,
    COALESCE(o.total_order_value, 0) AS total_order_value,

    -- Derived metrics
    CASE WHEN e.view_count > 0 THEN e.add_to_cart_count::FLOAT / e.view_count ELSE 0 END AS view_to_cart_conversion,
    CASE WHEN e.add_to_cart_count > 0 THEN e.purchase_count::FLOAT / e.add_to_cart_count ELSE 0 END AS cart_to_purchase_conversion,
    CASE WHEN e.view_count > 0 THEN e.purchase_count::FLOAT / e.view_count ELSE 0 END AS view_to_purchase_conversion,

    DATEDIFF(second, e.first_event_at, e.last_event_at) AS session_duration_seconds,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM daily_user_events e
LEFT JOIN daily_orders o ON e.user_id = o.user_id AND e.event_date = o.order_date
