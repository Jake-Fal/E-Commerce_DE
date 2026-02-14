{{
    config(
        materialized='view',
        schema='staging'
    )
}}

WITH source AS (
    SELECT *
    FROM {{ source('raw', 'raw_payment_events') }}
),

renamed AS (
    SELECT
        -- IDs
        payment_id,
        order_id,

        -- Payment attributes
        amount,
        status,
        payment_method,
        payment_timestamp,

        -- Metadata
        ingested_at,

        -- Derived fields
        DATE(payment_timestamp) AS payment_date,
        CASE
            WHEN status = 'success' THEN TRUE
            ELSE FALSE
        END AS is_successful

    FROM source
    WHERE payment_timestamp IS NOT NULL
        AND payment_id IS NOT NULL
)

SELECT * FROM renamed
