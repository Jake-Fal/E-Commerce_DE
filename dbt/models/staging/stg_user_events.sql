{{
    config(
        materialized='view',
        schema='staging'
    )
}}

WITH source AS (
    SELECT *
    FROM {{ source('raw', 'raw_user_events') }}
),

renamed AS (
    SELECT
        -- IDs
        event_id,
        user_id,
        product_id,
        session_id,

        -- Event attributes
        event_type,
        event_timestamp,

        -- Metadata
        ingested_at,

        -- Derived fields
        DATE(event_timestamp) AS event_date

    FROM source
    WHERE event_timestamp IS NOT NULL
        AND user_id IS NOT NULL
)

SELECT * FROM renamed
