{{
    config(
        materialized='table',
        schema='core'
    )
}}

WITH orders AS (
    SELECT * FROM {{ ref('stg_orders') }}
),

payments AS (
    SELECT
        order_id,
        SUM(CASE WHEN is_successful THEN amount ELSE 0 END) AS total_paid,
        COUNT(DISTINCT payment_id) AS payment_count,
        MAX(CASE WHEN is_successful THEN payment_timestamp END) AS successful_payment_at
    FROM {{ ref('stg_payments') }}
    GROUP BY order_id
),

refunds AS (
    SELECT
        order_id,
        SUM(amount) AS total_refunded,
        COUNT(DISTINCT refund_id) AS refund_count,
        MAX(refund_timestamp) AS last_refund_at
    FROM {{ ref('stg_refunds') }}
    GROUP BY order_id
)

SELECT
    -- IDs
    o.order_id,
    o.user_id,
    o.order_date,

    -- Order attributes
    o.total_amount AS order_amount,
    o.status AS order_status,
    o.order_timestamp,

    -- Payment info
    COALESCE(p.total_paid, 0) AS total_paid,
    COALESCE(p.payment_count, 0) AS payment_count,
    p.successful_payment_at,

    -- Refund info
    COALESCE(r.total_refunded, 0) AS total_refunded,
    COALESCE(r.refund_count, 0) AS refund_count,
    r.last_refund_at,

    -- Derived metrics
    o.total_amount - COALESCE(r.total_refunded, 0) AS net_amount,

    CASE
        WHEN r.refund_count > 0 THEN TRUE
        ELSE FALSE
    END AS has_refund,

    CASE
        WHEN p.total_paid >= o.total_amount THEN TRUE
        ELSE FALSE
    END AS is_paid_in_full,

    CASE
        WHEN o.status = 'confirmed' AND p.total_paid >= o.total_amount THEN TRUE
        ELSE FALSE
    END AS is_completed,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM orders o
LEFT JOIN payments p ON o.order_id = p.order_id
LEFT JOIN refunds r ON o.order_id = r.order_id
