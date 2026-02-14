{{
    config(
        materialized='view',
        schema='staging'
    )
}}

WITH source AS (
    SELECT *
    FROM {{ source('raw', 'raw_refund_events') }}
),

renamed AS (
    SELECT
        -- IDs
        refund_id,
        order_id,

        -- Refund attributes
        amount,
        reason,
        refund_timestamp,

        -- Metadata
        ingested_at,

        -- Derived fields
        DATE(refund_timestamp) AS refund_date

    FROM source
    WHERE refund_timestamp IS NOT NULL
        AND refund_id IS NOT NULL
)

SELECT * FROM renamed
