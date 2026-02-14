{{
    config(
        materialized='table',
        schema='core'
    )
}}

WITH date_spine AS (
    -- Generate dates from earliest event to 30 days in the future
    SELECT
        DATEADD(day, ROW_NUMBER() OVER (ORDER BY NULL) - 1, MIN(event_date)) AS date_day
    FROM {{ ref('stg_user_events') }}
    CROSS JOIN TABLE(GENERATOR(ROWCOUNT => 730))  -- 2 years of dates
),

date_dimension AS (
    SELECT
        date_day,

        -- Date parts
        YEAR(date_day) AS year,
        QUARTER(date_day) AS quarter,
        MONTH(date_day) AS month,
        DAY(date_day) AS day,
        DAYOFWEEK(date_day) AS day_of_week,
        DAYOFYEAR(date_day) AS day_of_year,
        WEEKOFYEAR(date_day) AS week_of_year,

        -- Date names
        DAYNAME(date_day) AS day_name,
        MONTHNAME(date_day) AS month_name,
        TO_CHAR(date_day, 'YYYY-MM') AS year_month,
        TO_CHAR(date_day, 'YYYY-Q') AS year_quarter,

        -- Flags
        CASE WHEN DAYOFWEEK(date_day) IN (0, 6) THEN TRUE ELSE FALSE END AS is_weekend,
        CASE WHEN DAYOFWEEK(date_day) NOT IN (0, 6) THEN TRUE ELSE FALSE END AS is_weekday,
        CASE WHEN date_day = CURRENT_DATE() THEN TRUE ELSE FALSE END AS is_today,
        CASE WHEN date_day = CURRENT_DATE() - 1 THEN TRUE ELSE FALSE END AS is_yesterday,

        -- Relative dates
        DATE_TRUNC('week', date_day) AS week_start_date,
        DATE_TRUNC('month', date_day) AS month_start_date,
        DATE_TRUNC('quarter', date_day) AS quarter_start_date,
        DATE_TRUNC('year', date_day) AS year_start_date

    FROM date_spine
    WHERE date_day <= DATEADD(day, 30, CURRENT_DATE())
)

SELECT * FROM date_dimension
