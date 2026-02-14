-- ===================================
-- E-Commerce Analytics Platform
-- Raw Event Tables DDL
-- ===================================

USE DATABASE ECOMMERCE_ANALYTICS;
USE SCHEMA RAW;

-- ===================================
-- Raw User Events Table
-- ===================================
CREATE TABLE IF NOT EXISTS raw_user_events (
    event_id VARCHAR(36) NOT NULL,
    user_id INTEGER NOT NULL,
    session_id VARCHAR(36) NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    product_id INTEGER,
    product_name VARCHAR(500),
    product_category VARCHAR(100),
    product_price DECIMAL(10,2),
    page_url VARCHAR(1000),
    device_type VARCHAR(20),
    timestamp TIMESTAMP_NTZ NOT NULL,
    ingestion_timestamp TIMESTAMP_NTZ NOT NULL,
    kafka_offset BIGINT,
    kafka_partition INTEGER,
    _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
COMMENT = 'Raw user activity events from Kafka stream';

-- ===================================
-- Raw Order Events Table
-- ===================================
CREATE TABLE IF NOT EXISTS raw_order_events (
    order_id VARCHAR(36) NOT NULL,
    user_id INTEGER NOT NULL,
    order_status VARCHAR(50) NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    discount_amount DECIMAL(10,2),
    tax_amount DECIMAL(10,2),
    shipping_state VARCHAR(100),
    order_items VARIANT,  -- JSON array of order items
    timestamp TIMESTAMP_NTZ NOT NULL,
    ingestion_timestamp TIMESTAMP_NTZ NOT NULL,
    kafka_offset BIGINT,
    kafka_partition INTEGER,
    _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
COMMENT = 'Raw order events from Kafka stream';

-- ===================================
-- Raw Payment Events Table
-- ===================================
CREATE TABLE IF NOT EXISTS raw_payment_events (
    payment_id VARCHAR(36) NOT NULL,
    order_id VARCHAR(36) NOT NULL,
    user_id INTEGER NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    payment_status VARCHAR(50) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    transaction_id VARCHAR(100),
    failure_reason VARCHAR(500),
    timestamp TIMESTAMP_NTZ NOT NULL,
    ingestion_timestamp TIMESTAMP_NTZ NOT NULL,
    kafka_offset BIGINT,
    kafka_partition INTEGER,
    _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
COMMENT = 'Raw payment events from Kafka stream';

-- ===================================
-- Raw Refund Events Table
-- ===================================
CREATE TABLE IF NOT EXISTS raw_refund_events (
    refund_id VARCHAR(36) NOT NULL,
    order_id VARCHAR(36) NOT NULL,
    payment_id VARCHAR(36) NOT NULL,
    user_id INTEGER NOT NULL,
    refund_amount DECIMAL(10,2) NOT NULL,
    refund_reason VARCHAR(100),
    refund_status VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP_NTZ NOT NULL,
    ingestion_timestamp TIMESTAMP_NTZ NOT NULL,
    kafka_offset BIGINT,
    kafka_partition INTEGER,
    _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
COMMENT = 'Raw refund events from Kafka stream';

-- ===================================
-- Verification
-- ===================================
SHOW TABLES IN SCHEMA ECOMMERCE_ANALYTICS.RAW;

SELECT 'Raw tables created successfully!' AS status;
