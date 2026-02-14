{{
    config(
        materialized='view',
        schema='staging'
    )
}}

WITH source AS (
    SELECT *
    FROM {{ source('raw', 'raw_order_events') }}
),

renamed AS (
    SELECT
        -- IDs
        order_id,
        user_id,

        -- Order attributes
        total_amount,
        status,
        order_timestamp,

        -- Metadata
        ingested_at,

        -- Derived fields
        DATE(order_timestamp) AS order_date

    FROM source
    WHERE order_timestamp IS NOT NULL
        AND order_id IS NOT NULL
)

SELECT * FROM renamed
