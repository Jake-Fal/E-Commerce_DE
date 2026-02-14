# dbt Models Documentation

## Overview

This dbt project contains **14 models** organized into 3 layers:
- **Staging**: Clean and standardize raw data (4 models)
- **Core**: Business entities - dimensions and facts (7 models)
- **Metrics**: Aggregated business metrics (3 models)

## Model Descriptions

### Staging Layer

#### `stg_user_events`
Cleaned user activity events.

**Key Transformations:**
- Filter out null timestamps and user_ids
- Add `event_date` derived field
- Standardize column names

**Grain:** One row per user event

**Key Columns:**
- `event_id` (PK)
- `user_id`
- `product_id`
- `event_type` (view, add_to_cart, purchase)
- `event_timestamp`
- `session_id`

---

#### `stg_orders`
Cleaned order transaction events.

**Key Transformations:**
- Filter out null timestamps and order_ids
- Add `order_date` derived field

**Grain:** One row per order

**Key Columns:**
- `order_id` (PK)
- `user_id`
- `total_amount`
- `status` (pending, confirmed, cancelled)
- `order_timestamp`

---

#### `stg_payments`
Cleaned payment transaction events.

**Key Transformations:**
- Filter null timestamps and payment_ids
- Add `is_successful` boolean flag
- Add `payment_date` derived field

**Grain:** One row per payment attempt

**Key Columns:**
- `payment_id` (PK)
- `order_id` (FK)
- `amount`
- `status` (success, failed, pending)
- `payment_method`
- `is_successful`

---

#### `stg_refunds`
Cleaned refund transaction events.

**Key Transformations:**
- Filter null timestamps and refund_ids
- Add `refund_date` derived field

**Grain:** One row per refund

**Key Columns:**
- `refund_id` (PK)
- `order_id` (FK)
- `amount`
- `reason`
- `refund_timestamp`

---

### Core Layer - Dimensions

#### `dim_users`
User dimension with activity and purchase metrics.

**Business Logic:**
- Aggregate lifetime metrics per user
- Calculate customer status flags
- Track days since first activity

**Grain:** One row per user

**Key Metrics:**
- `total_orders`: Count of orders placed
- `lifetime_value`: Total spend
- `total_events`: All user activities
- `has_purchased`: Boolean flag
- `is_repeat_customer`: Boolean flag
- `days_since_first_activity`: Customer age

**Use Cases:**
- Customer segmentation
- Cohort analysis
- Customer lifetime value analysis

---

#### `dim_products`
Product dimension with engagement and conversion metrics.

**Business Logic:**
- Aggregate product-level metrics
- Calculate funnel conversion rates
- Track unique user engagement

**Grain:** One row per product

**Key Metrics:**
- `total_views`: Product page views
- `total_add_to_cart`: Cart additions
- `total_purchases`: Purchase count
- `view_to_cart_rate`: Conversion %
- `view_to_purchase_rate`: Conversion %
- `cart_to_purchase_rate`: Conversion %

**Use Cases:**
- Product performance analysis
- Identify high/low converting products
- Optimize product pages

---

#### `dim_date`
Calendar dimension for time-based analysis.

**Business Logic:**
- Generate date spine from min event date to +30 days
- Add calendar attributes and flags
- Support time-based grouping

**Grain:** One row per date

**Key Columns:**
- `date_day` (PK)
- `year`, `quarter`, `month`, `day`
- `day_name`, `month_name`
- `is_weekend`, `is_weekday`, `is_today`
- `week_start_date`, `month_start_date`

**Use Cases:**
- Time series analysis
- Date filtering and grouping
- Calendar calculations

---

### Core Layer - Facts

#### `fact_orders`
Order fact table with payment and refund context.

**Business Logic:**
- Join orders with payment and refund aggregates
- Calculate net amounts after refunds
- Add order completion flags

**Grain:** One row per order

**Key Metrics:**
- `order_amount`: Gross order value
- `total_paid`: Amount paid
- `total_refunded`: Amount refunded
- `net_amount`: Order value - refunds
- `is_paid_in_full`: Boolean flag
- `is_completed`: Confirmed + paid in full
- `has_refund`: Boolean flag

**Use Cases:**
- Revenue analysis
- Refund rate tracking
- Order fulfillment metrics

---

#### `fact_payments`
Payment fact table with order context.

**Business Logic:**
- Join payments with order details
- Add payment classification flags

**Grain:** One row per payment attempt

**Key Metrics:**
- `amount`: Payment amount
- `is_successful`: Payment succeeded
- `is_full_payment`: Covers full order
- `is_partial_payment`: Partial payment flag

**Use Cases:**
- Payment success rate analysis
- Payment method performance
- Failed payment investigation

---

#### `fact_refunds`
Refund fact table with order context.

**Business Logic:**
- Join refunds with order details
- Calculate time to refund
- Add refund classification

**Grain:** One row per refund

**Key Metrics:**
- `refund_amount`: Amount refunded
- `days_from_order_to_refund`: Processing time
- `is_full_refund`: Complete refund flag
- `is_partial_refund`: Partial refund flag
- `refund_percentage`: % of order refunded

**Use Cases:**
- Refund rate tracking
- Refund reason analysis
- Time to refund metrics

---

#### `fact_user_activity`
Daily user activity aggregations.

**Business Logic:**
- Aggregate user events by day
- Calculate conversion metrics
- Join with order data

**Grain:** One row per user per day

**Key Metrics:**
- `view_count`, `add_to_cart_count`, `purchase_count`
- `unique_products_viewed`
- `session_count`
- `orders_placed`, `total_order_value`
- `view_to_cart_conversion`
- `cart_to_purchase_conversion`
- `session_duration_seconds`

**Use Cases:**
- Daily active user tracking
- User behavior analysis
- Session quality metrics

---

### Metrics Layer

#### `daily_revenue`
Daily revenue metrics and aggregations.

**Business Logic:**
- Aggregate orders and payments by day
- Calculate rolling averages (7-day)
- Track cumulative revenue
- Include payment success metrics

**Grain:** One row per date

**Key Metrics:**
- `gross_revenue`: Total before refunds
- `net_revenue`: After refunds
- `avg_order_value`: AOV
- `refund_rate`: % of orders with refunds
- `payment_success_rate`: % successful payments
- `revenue_7d_avg`: 7-day moving average
- `cumulative_revenue`: Running total

**Use Cases:**
- Daily revenue reporting
- Trend analysis
- Revenue forecasting
- Executive dashboards

---

#### `conversion_metrics`
Daily conversion funnel metrics.

**Business Logic:**
- Aggregate user behavior by day
- Calculate user-level and event-level conversions
- Track 7-day rolling averages

**Grain:** One row per date

**Key Metrics:**
- `users_with_views`, `users_with_cart_adds`, `users_with_purchases`
- `total_views`, `total_cart_adds`, `total_purchases`
- `user_view_to_cart_rate`: User-level conversion
- `user_cart_to_purchase_rate`: User-level conversion
- `event_view_to_cart_rate`: Event-level conversion
- `conversion_rate_7d_avg`: 7-day trend

**Use Cases:**
- Funnel optimization
- Conversion rate tracking
- A/B test measurement
- UX improvement prioritization

---

#### `top_products`
Product performance rankings and categorization.

**Business Logic:**
- Join product dimensions with revenue
- Calculate per-product and per-buyer metrics
- Rank products by multiple dimensions
- Categorize performance (Top 10%, 25%, 50%, Bottom 50%)

**Grain:** One row per product

**Key Metrics:**
- `total_revenue`, `total_net_revenue`
- `revenue_per_purchase`, `revenue_per_buyer`
- `revenue_rank`, `purchase_rank`, `conversion_rank`
- `revenue_percentile`, `conversion_percentile`
- `revenue_category`, `conversion_category`

**Use Cases:**
- Product merchandising
- Inventory optimization
- Marketing budget allocation
- Product page optimization

---

## Model Dependencies

```
raw_user_events → stg_user_events → dim_users
                                  → dim_products
                                  → fact_user_activity → conversion_metrics
                                                       → top_products

raw_order_events → stg_orders → fact_orders → daily_revenue
                             → dim_users

raw_payment_events → stg_payments → fact_payments → daily_revenue
                                  → fact_orders

raw_refund_events → stg_refunds → fact_refunds → daily_revenue
                                → fact_orders

[Generated] → dim_date → fact_user_activity
                      → daily_revenue
                      → conversion_metrics
```

## Testing Strategy

### Staging Models
- **Unique**: Primary keys (event_id, order_id, payment_id, refund_id)
- **Not Null**: Primary keys and timestamps
- **Accepted Values**: Status and type fields

### Core Dimensions
- **Unique**: Primary keys (user_id, product_id, date_day)
- **Not Null**: Primary keys

### Core Facts
- **Unique**: Primary keys
- **Not Null**: Primary keys and foreign keys
- **Relationships**: Foreign key constraints to dimensions
- **Accepted Values**: Status enumerations

### Metrics
- **Unique**: Date fields
- **Relationships**: date fields to dim_date

## Performance Considerations

### Current Materialization
- **Staging**: Views (fast development, low storage)
- **Core**: Tables (fast queries, higher storage)
- **Metrics**: Tables (daily aggregates, medium storage)

### Recommended Optimizations

For production with large data volumes:

1. **Make facts incremental:**
```sql
{{
    config(
        materialized='incremental',
        unique_key='order_id'
    )
}}
```

2. **Add clustering:**
```sql
{{
    config(
        cluster_by=['order_date', 'user_id']
    )
}}
```

3. **Partition large tables:**
```sql
{{
    config(
        partition_by={
            'field': 'order_date',
            'data_type': 'date'
        }
    )
}}
```

## Query Examples

### Daily Revenue Trend
```sql
SELECT
    revenue_date,
    gross_revenue,
    net_revenue,
    refund_rate,
    revenue_7d_avg
FROM metrics.daily_revenue
WHERE revenue_date >= DATEADD(day, -30, CURRENT_DATE())
ORDER BY revenue_date DESC;
```

### Top Products This Month
```sql
SELECT
    product_id,
    total_revenue,
    total_purchases,
    view_to_purchase_rate,
    revenue_category
FROM metrics.top_products
WHERE revenue_rank <= 20
ORDER BY revenue_rank;
```

### User Segmentation
```sql
SELECT
    CASE
        WHEN total_orders = 0 THEN 'Never Purchased'
        WHEN total_orders = 1 THEN 'One-Time Buyer'
        ELSE 'Repeat Customer'
    END AS customer_segment,
    COUNT(*) AS user_count,
    AVG(lifetime_value) AS avg_ltv,
    AVG(total_events) AS avg_engagement
FROM core.dim_users
GROUP BY 1
ORDER BY avg_ltv DESC;
```

### Conversion Funnel
```sql
SELECT
    metric_date,
    users_with_views AS top_of_funnel,
    users_with_cart_adds AS middle_funnel,
    users_with_purchases AS bottom_funnel,
    user_view_to_cart_rate * 100 AS view_to_cart_pct,
    user_cart_to_purchase_rate * 100 AS cart_to_purchase_pct,
    user_view_to_purchase_rate * 100 AS overall_conversion_pct
FROM metrics.conversion_metrics
WHERE metric_date >= DATEADD(day, -7, CURRENT_DATE())
ORDER BY metric_date DESC;
```
