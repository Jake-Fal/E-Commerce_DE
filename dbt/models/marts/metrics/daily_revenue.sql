{{
    config(
        materialized='table',
        schema='metrics'
    )
}}

WITH daily_orders AS (
    SELECT
        order_date,
        COUNT(DISTINCT order_id) AS order_count,
        COUNT(DISTINCT user_id) AS unique_customers,
        SUM(order_amount) AS gross_revenue,
        SUM(total_paid) AS total_payments_received,
        SUM(total_refunded) AS total_refunds,
        SUM(net_amount) AS net_revenue,
        AVG(order_amount) AS avg_order_value,
        COUNT(DISTINCT CASE WHEN has_refund THEN order_id END) AS orders_with_refunds,
        COUNT(DISTINCT CASE WHEN is_completed THEN order_id END) AS completed_orders
    FROM {{ ref('fact_orders') }}
    GROUP BY order_date
),

daily_payments AS (
    SELECT
        payment_date,
        COUNT(DISTINCT payment_id) AS payment_count,
        COUNT(DISTINCT CASE WHEN is_successful THEN payment_id END) AS successful_payments,
        SUM(CASE WHEN is_successful THEN amount ELSE 0 END) AS successful_payment_amount
    FROM {{ ref('fact_payments') }}
    GROUP BY payment_date
),

date_range AS (
    SELECT DISTINCT date_day
    FROM {{ ref('dim_date') }}
    WHERE date_day >= (SELECT MIN(order_date) FROM {{ ref('fact_orders') }})
        AND date_day <= CURRENT_DATE()
)

SELECT
    d.date_day AS revenue_date,

    -- Order metrics
    COALESCE(o.order_count, 0) AS order_count,
    COALESCE(o.unique_customers, 0) AS unique_customers,
    COALESCE(o.gross_revenue, 0) AS gross_revenue,
    COALESCE(o.net_revenue, 0) AS net_revenue,
    COALESCE(o.total_refunds, 0) AS total_refunds,
    COALESCE(o.avg_order_value, 0) AS avg_order_value,
    COALESCE(o.orders_with_refunds, 0) AS orders_with_refunds,
    COALESCE(o.completed_orders, 0) AS completed_orders,

    -- Payment metrics
    COALESCE(p.payment_count, 0) AS payment_count,
    COALESCE(p.successful_payments, 0) AS successful_payment_count,
    COALESCE(p.successful_payment_amount, 0) AS successful_payment_amount,

    -- Derived metrics
    CASE
        WHEN COALESCE(o.order_count, 0) > 0
        THEN COALESCE(o.gross_revenue, 0)::FLOAT / o.order_count
        ELSE 0
    END AS revenue_per_order,

    CASE
        WHEN COALESCE(o.order_count, 0) > 0
        THEN COALESCE(o.orders_with_refunds, 0)::FLOAT / o.order_count
        ELSE 0
    END AS refund_rate,

    CASE
        WHEN COALESCE(p.payment_count, 0) > 0
        THEN COALESCE(p.successful_payments, 0)::FLOAT / p.payment_count
        ELSE 0
    END AS payment_success_rate,

    -- Rolling averages (7-day)
    AVG(o.gross_revenue) OVER (
        ORDER BY d.date_day
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS revenue_7d_avg,

    AVG(o.order_count) OVER (
        ORDER BY d.date_day
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS orders_7d_avg,

    -- Running totals
    SUM(COALESCE(o.gross_revenue, 0)) OVER (
        ORDER BY d.date_day
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_revenue,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM date_range d
LEFT JOIN daily_orders o ON d.date_day = o.order_date
LEFT JOIN daily_payments p ON d.date_day = p.payment_date
ORDER BY d.date_day
