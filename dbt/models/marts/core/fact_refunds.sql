{{
    config(
        materialized='table',
        schema='core'
    )
}}

WITH refunds AS (
    SELECT * FROM {{ ref('stg_refunds') }}
),

orders AS (
    SELECT
        order_id,
        user_id,
        total_amount AS order_amount,
        order_timestamp
    FROM {{ ref('stg_orders') }}
)

SELECT
    -- IDs
    r.refund_id,
    r.order_id,
    o.user_id,
    r.refund_date,

    -- Refund attributes
    r.amount AS refund_amount,
    r.reason,
    r.refund_timestamp,

    -- Order context
    o.order_amount,
    o.order_timestamp,

    -- Derived metrics
    DATEDIFF(day, o.order_timestamp, r.refund_timestamp) AS days_from_order_to_refund,

    CASE
        WHEN r.amount >= o.order_amount THEN TRUE
        ELSE FALSE
    END AS is_full_refund,

    CASE
        WHEN r.amount < o.order_amount THEN TRUE
        ELSE FALSE
    END AS is_partial_refund,

    (r.amount::FLOAT / NULLIF(o.order_amount, 0)) AS refund_percentage,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM refunds r
LEFT JOIN orders o ON r.order_id = o.order_id
