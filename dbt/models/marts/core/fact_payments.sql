{{
    config(
        materialized='table',
        schema='core'
    )
}}

WITH payments AS (
    SELECT * FROM {{ ref('stg_payments') }}
),

orders AS (
    SELECT
        order_id,
        user_id,
        total_amount AS order_amount
    FROM {{ ref('stg_orders') }}
)

SELECT
    -- IDs
    p.payment_id,
    p.order_id,
    o.user_id,
    p.payment_date,

    -- Payment attributes
    p.amount,
    p.status,
    p.payment_method,
    p.payment_timestamp,
    p.is_successful,

    -- Order context
    o.order_amount,

    -- Derived metrics
    CASE
        WHEN p.amount >= o.order_amount THEN TRUE
        ELSE FALSE
    END AS is_full_payment,

    CASE
        WHEN p.amount < o.order_amount THEN TRUE
        ELSE FALSE
    END AS is_partial_payment,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM payments p
LEFT JOIN orders o ON p.order_id = o.order_id
