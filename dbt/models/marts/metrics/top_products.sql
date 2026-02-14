{{
    config(
        materialized='table',
        schema='metrics'
    )
}}

WITH product_revenue AS (
    SELECT
        ue.product_id,
        SUM(o.order_amount) AS total_revenue,
        SUM(o.net_amount) AS total_net_revenue,
        COUNT(DISTINCT o.order_id) AS order_count,
        COUNT(DISTINCT o.user_id) AS unique_buyers
    FROM {{ ref('stg_user_events') }} ue
    INNER JOIN {{ ref('fact_orders') }} o
        ON ue.user_id = o.user_id
        AND ue.event_date = o.order_date
        AND ue.event_type = 'purchase'
    WHERE ue.product_id IS NOT NULL
    GROUP BY ue.product_id
),

product_metrics AS (
    SELECT
        p.product_id,

        -- View metrics
        p.total_views,
        p.unique_viewers,

        -- Cart metrics
        p.total_add_to_cart,
        p.unique_cart_adds,

        -- Purchase metrics
        p.total_purchases,
        p.unique_purchasers,

        -- Conversion rates from dim_products
        p.view_to_cart_rate,
        p.view_to_purchase_rate,
        p.cart_to_purchase_rate,

        -- Revenue metrics
        COALESCE(pr.total_revenue, 0) AS total_revenue,
        COALESCE(pr.total_net_revenue, 0) AS total_net_revenue,
        COALESCE(pr.order_count, 0) AS order_count,
        COALESCE(pr.unique_buyers, 0) AS unique_buyers,

        -- Derived metrics
        CASE
            WHEN p.total_purchases > 0
            THEN COALESCE(pr.total_revenue, 0)::FLOAT / p.total_purchases
            ELSE 0
        END AS revenue_per_purchase,

        CASE
            WHEN COALESCE(pr.unique_buyers, 0) > 0
            THEN COALESCE(pr.total_revenue, 0)::FLOAT / pr.unique_buyers
            ELSE 0
        END AS revenue_per_buyer

    FROM {{ ref('dim_products') }} p
    LEFT JOIN product_revenue pr ON p.product_id = pr.product_id
),

ranked_products AS (
    SELECT
        *,
        ROW_NUMBER() OVER (ORDER BY total_revenue DESC) AS revenue_rank,
        ROW_NUMBER() OVER (ORDER BY total_purchases DESC) AS purchase_rank,
        ROW_NUMBER() OVER (ORDER BY total_views DESC) AS view_rank,
        ROW_NUMBER() OVER (ORDER BY view_to_purchase_rate DESC) AS conversion_rank,

        -- Percentile rankings
        PERCENT_RANK() OVER (ORDER BY total_revenue) AS revenue_percentile,
        PERCENT_RANK() OVER (ORDER BY total_purchases) AS purchase_percentile,
        PERCENT_RANK() OVER (ORDER BY view_to_purchase_rate) AS conversion_percentile

    FROM product_metrics
)

SELECT
    product_id,

    -- View metrics
    total_views,
    unique_viewers,
    view_rank,

    -- Cart metrics
    total_add_to_cart,
    unique_cart_adds,

    -- Purchase metrics
    total_purchases,
    unique_purchasers,
    purchase_rank,

    -- Revenue metrics
    total_revenue,
    total_net_revenue,
    revenue_rank,
    order_count,
    unique_buyers,
    revenue_per_purchase,
    revenue_per_buyer,

    -- Conversion rates
    view_to_cart_rate,
    view_to_purchase_rate,
    cart_to_purchase_rate,
    conversion_rank,

    -- Percentiles
    ROUND(revenue_percentile * 100, 2) AS revenue_percentile,
    ROUND(purchase_percentile * 100, 2) AS purchase_percentile,
    ROUND(conversion_percentile * 100, 2) AS conversion_percentile,

    -- Performance categories
    CASE
        WHEN revenue_percentile >= 0.9 THEN 'Top 10%'
        WHEN revenue_percentile >= 0.75 THEN 'Top 25%'
        WHEN revenue_percentile >= 0.5 THEN 'Top 50%'
        ELSE 'Bottom 50%'
    END AS revenue_category,

    CASE
        WHEN conversion_percentile >= 0.9 THEN 'Top 10%'
        WHEN conversion_percentile >= 0.75 THEN 'Top 25%'
        WHEN conversion_percentile >= 0.5 THEN 'Top 50%'
        ELSE 'Bottom 50%'
    END AS conversion_category,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM ranked_products
ORDER BY revenue_rank
