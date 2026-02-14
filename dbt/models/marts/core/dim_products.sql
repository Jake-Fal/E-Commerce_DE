{{
    config(
        materialized='table',
        schema='core'
    )
}}

WITH product_views AS (
    SELECT
        product_id,
        COUNT(*) AS total_views,
        COUNT(DISTINCT user_id) AS unique_viewers
    FROM {{ ref('stg_user_events') }}
    WHERE event_type = 'view'
        AND product_id IS NOT NULL
    GROUP BY product_id
),

product_cart_adds AS (
    SELECT
        product_id,
        COUNT(*) AS total_add_to_cart,
        COUNT(DISTINCT user_id) AS unique_cart_adds
    FROM {{ ref('stg_user_events') }}
    WHERE event_type = 'add_to_cart'
        AND product_id IS NOT NULL
    GROUP BY product_id
),

product_purchases AS (
    SELECT
        product_id,
        COUNT(*) AS total_purchases,
        COUNT(DISTINCT user_id) AS unique_purchasers
    FROM {{ ref('stg_user_events') }}
    WHERE event_type = 'purchase'
        AND product_id IS NOT NULL
    GROUP BY product_id
),

all_products AS (
    SELECT DISTINCT product_id
    FROM {{ ref('stg_user_events') }}
    WHERE product_id IS NOT NULL
)

SELECT
    ap.product_id,

    -- View metrics
    COALESCE(pv.total_views, 0) AS total_views,
    COALESCE(pv.unique_viewers, 0) AS unique_viewers,

    -- Cart metrics
    COALESCE(pca.total_add_to_cart, 0) AS total_add_to_cart,
    COALESCE(pca.unique_cart_adds, 0) AS unique_cart_adds,

    -- Purchase metrics
    COALESCE(pp.total_purchases, 0) AS total_purchases,
    COALESCE(pp.unique_purchasers, 0) AS unique_purchasers,

    -- Conversion rates
    CASE
        WHEN COALESCE(pv.total_views, 0) > 0
        THEN COALESCE(pca.total_add_to_cart, 0)::FLOAT / pv.total_views
        ELSE 0
    END AS view_to_cart_rate,

    CASE
        WHEN COALESCE(pv.total_views, 0) > 0
        THEN COALESCE(pp.total_purchases, 0)::FLOAT / pv.total_views
        ELSE 0
    END AS view_to_purchase_rate,

    CASE
        WHEN COALESCE(pca.total_add_to_cart, 0) > 0
        THEN COALESCE(pp.total_purchases, 0)::FLOAT / pca.total_add_to_cart
        ELSE 0
    END AS cart_to_purchase_rate,

    CURRENT_TIMESTAMP() AS dbt_updated_at

FROM all_products ap
LEFT JOIN product_views pv ON ap.product_id = pv.product_id
LEFT JOIN product_cart_adds pca ON ap.product_id = pca.product_id
LEFT JOIN product_purchases pp ON ap.product_id = pp.product_id
