# E-Commerce Real-Time Analytics Platform - Setup Guide

**Current Status**: 70% Complete - Analytics layer fully functional

## ⚠️ Important Notes Before Starting

### What Works Out of the Box
✅ **dbt Analytics** - All 14 models ready to deploy
✅ **Kafka Infrastructure** - Running on port 9094
✅ **Documentation** - Complete setup guides

### Known Issues
⚠️ **Kafka Producers** - Library compatibility issue (kafka-python vs Kafka 7.5.0)
⚠️ **Spark Containers** - Docker image not available (use local Spark instead)
⚠️ **Snowflake** - Requires your credentials

See [CURRENT_STATUS.md](CURRENT_STATUS.md) for detailed status.

## Overview

This project implements a modern data engineering pipeline with:
- **Event Streaming**: Kafka for real-time event ingestion (✅ Running)
- **Stream Processing**: Spark Structured Streaming (⚠️ Needs local install)
- **Data Warehouse**: Snowflake for analytics storage (⚠️ Needs credentials)
- **Analytics Engineering**: dbt for data modeling (✅ 100% Complete)
- **Visualization**: Streamlit dashboard (⏳ Planned)

## Architecture

```
Event Producers (Python)
    ↓
Kafka Topics (4 topics)
    ↓
Spark Streaming Jobs (4 jobs)
    ↓
Snowflake (RAW schema)
    ↓
dbt Models (Staging → Core → Metrics)
    ↓
Streamlit Dashboard
```

## Prerequisites

1. **Docker Desktop** - For running Kafka infrastructure
2. **Python 3.9+** - For producers, Spark, and dbt
3. **Snowflake Account** - For data warehouse (or use DuckDB/PostgreSQL locally)

## Quick Start Paths

### Path A: dbt Only (Recommended - Works Immediately)

**Best for**: Portfolio, resume, demonstrating analytics engineering skills
**Time**: 30 minutes
**Prerequisites**: Snowflake account only

This path lets you use the completed dbt project without fixing the streaming components.

```bash
# 1. Add Snowflake credentials
cp .env.example .env
# Edit .env with your credentials

# 2. Create raw tables and load sample data in Snowflake
# (See "Snowflake Setup" section below)

# 3. Run dbt
cd dbt
dbt debug  # Test connection
dbt run    # Build all 14 models
dbt test   # Run 40+ tests
dbt docs generate && dbt docs serve  # View documentation
```

**Result**: Working analytics layer with all models, tests, and documentation.

---

### Path B: Full Pipeline (Requires Fixes)

**Best for**: Learning full-stack data engineering
**Time**: 4-6 hours
**Prerequisites**: Snowflake, local Spark, fix Kafka producers

This path involves fixing known issues to get the full pipeline working.

See "Troubleshooting" section for fixing Kafka producers and Spark.

---

## Detailed Setup Instructions

### 1. Environment Setup

Copy the example environment file and add your credentials:

```bash
cp .env.example .env
```

Edit `.env` and add your Snowflake credentials:

```env
SNOWFLAKE_ACCOUNT=your_account.region
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=ECOMMERCE_ANALYTICS
SNOWFLAKE_SCHEMA=RAW
SNOWFLAKE_ROLE=your_role
```

### 2. Start Kafka Infrastructure

**Current Status**: ✅ Working

```bash
cd infra
docker-compose up -d zookeeper kafka kafka-ui
```

Verify services are running:
```bash
docker ps | grep kafka
# Should show: zookeeper, kafka, kafka-ui
```

Access points:
- **Kafka UI**: http://localhost:8090 (✅ Working)
- **Kafka Bootstrap Server**: localhost:9094 (✅ Working)

**Note**: The Kafka broker is running successfully. The issue is with the Python producer client library, not the Kafka infrastructure itself.

### 3. Install Python Dependencies

**For Producers:**
```bash
cd producer
pip install -r requirements.txt
```

**For dbt:**
```bash
cd dbt
pip install -r requirements.txt
```

**For Spark Jobs:**
```bash
cd spark
pip install -r requirements.txt
# Also ensure Spark is installed or use docker-compose for Spark
```

### 4. Setup Snowflake

Create the database and schemas in Snowflake:

```sql
-- Create database
CREATE DATABASE IF NOT EXISTS ECOMMERCE_ANALYTICS;

-- Create schemas
CREATE SCHEMA IF NOT EXISTS ECOMMERCE_ANALYTICS.RAW;
CREATE SCHEMA IF NOT EXISTS ECOMMERCE_ANALYTICS.STAGING;
CREATE SCHEMA IF NOT EXISTS ECOMMERCE_ANALYTICS.CORE;
CREATE SCHEMA IF NOT EXISTS ECOMMERCE_ANALYTICS.METRICS;

-- Create raw tables (will be populated by Spark streaming)
CREATE TABLE IF NOT EXISTS ECOMMERCE_ANALYTICS.RAW.RAW_USER_EVENTS (
    event_id VARCHAR,
    user_id VARCHAR,
    event_type VARCHAR,
    product_id VARCHAR,
    event_timestamp TIMESTAMP,
    session_id VARCHAR,
    ingested_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ECOMMERCE_ANALYTICS.RAW.RAW_ORDER_EVENTS (
    order_id VARCHAR,
    user_id VARCHAR,
    total_amount NUMBER,
    status VARCHAR,
    order_timestamp TIMESTAMP,
    ingested_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ECOMMERCE_ANALYTICS.RAW.RAW_PAYMENT_EVENTS (
    payment_id VARCHAR,
    order_id VARCHAR,
    amount NUMBER,
    status VARCHAR,
    payment_method VARCHAR,
    payment_timestamp TIMESTAMP,
    ingested_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ECOMMERCE_ANALYTICS.RAW.RAW_REFUND_EVENTS (
    refund_id VARCHAR,
    order_id VARCHAR,
    amount NUMBER,
    reason VARCHAR,
    refund_timestamp TIMESTAMP,
    ingested_at TIMESTAMP
);
```

### 5. Configure dbt

Copy the profiles file to your dbt directory:

```bash
mkdir -p ~/.dbt
cp dbt/profiles.yml ~/.dbt/profiles.yml
```

Or set the environment variable:

```bash
export DBT_PROFILES_DIR=$(pwd)/dbt
```

Test the connection:

```bash
cd dbt
dbt debug
```

## Running the Pipeline

### Step 1: Generate Events

Start the event producers to generate sample e-commerce events:

```bash
cd producer
PYTHONPATH=$(pwd)/.. python run_all_producers.py
```

This will generate:
- User events (views, add to cart, purchases): 60/min
- Order events: 25/min
- Payment events: 13/min
- Refund events: 2/min

### Step 2: Process Events with Spark

Run the Spark streaming jobs to read from Kafka and write to Snowflake:

```bash
cd spark

# Run each job in a separate terminal or use & to background
spark-submit jobs/user_events_job.py &
spark-submit jobs/order_events_job.py &
spark-submit jobs/payment_events_job.py &
spark-submit jobs/refund_events_job.py &
```

Monitor Spark UI at http://localhost:8080

### Step 3: Run dbt Models

Transform raw data into analytics-ready tables:

```bash
cd dbt

# Run all models
dbt run

# Run tests
dbt test

# Generate documentation
dbt docs generate
dbt docs serve
```

View dbt docs at http://localhost:8080

### Step 4: View Metrics

Query the metrics tables in Snowflake:

```sql
-- Daily revenue metrics
SELECT * FROM ECOMMERCE_ANALYTICS.METRICS.DAILY_REVENUE
ORDER BY revenue_date DESC
LIMIT 30;

-- Conversion funnel
SELECT * FROM ECOMMERCE_ANALYTICS.METRICS.CONVERSION_METRICS
ORDER BY metric_date DESC
LIMIT 30;

-- Top products by revenue
SELECT * FROM ECOMMERCE_ANALYTICS.METRICS.TOP_PRODUCTS
WHERE revenue_rank <= 20
ORDER BY revenue_rank;
```

## Project Structure

```
E-Commerce_DE/
├── producer/               # Kafka event producers
│   ├── generators/         # Fake data generators
│   ├── producers/          # Event-specific producers
│   ├── schemas.py          # Pydantic event schemas
│   ├── config.py           # Producer configuration
│   └── run_all_producers.py
│
├── spark/                  # Spark streaming jobs
│   ├── common/             # Shared utilities
│   ├── jobs/               # Event-specific jobs
│   └── config.py           # Spark configuration
│
├── dbt/                    # dbt project
│   ├── models/
│   │   ├── sources.yml     # Source definitions
│   │   ├── staging/        # Staging models (4 models)
│   │   └── marts/
│   │       ├── core/       # Dimensions & facts (7 models)
│   │       └── metrics/    # Business metrics (3 models)
│   ├── dbt_project.yml
│   └── profiles.yml
│
├── infra/                  # Infrastructure
│   └── docker-compose.yml  # Kafka, Spark, etc.
│
├── dashboard/              # Streamlit dashboard
└── docs/                   # Documentation
```

## dbt Model Lineage

```
Sources (RAW schema)
    ↓
Staging Layer (STAGING schema)
├── stg_user_events
├── stg_orders
├── stg_payments
└── stg_refunds
    ↓
Core Layer (CORE schema)
├── Dimensions
│   ├── dim_users
│   ├── dim_products
│   └── dim_date
└── Facts
    ├── fact_orders
    ├── fact_payments
    ├── fact_refunds
    └── fact_user_activity
    ↓
Metrics Layer (METRICS schema)
├── daily_revenue
├── conversion_metrics
└── top_products
```

## Data Quality

All models include comprehensive tests:
- **Unique constraints**: Primary keys
- **Not null constraints**: Required fields
- **Referential integrity**: Foreign key relationships
- **Accepted values**: Status field enumerations

Run tests:
```bash
cd dbt
dbt test
```

## Monitoring

- **Kafka UI**: http://localhost:8090 - View topics, messages, consumer groups
- **Spark UI**: http://localhost:8080 - Monitor streaming jobs
- **dbt Docs**: Generated documentation of all models and tests

## Troubleshooting

### ⚠️ Known Issue #1: Kafka Producers Won't Connect

**Error**: `UnrecognizedBrokerVersion` when running producers

**Root Cause**: `kafka-python==2.0.2` library doesn't support Kafka 7.5.0 protocol

**Solution Options**:

**Option A: Use confluent-kafka library (Recommended)**
```bash
cd producer
pip uninstall kafka-python
pip install confluent-kafka==2.3.0
```

Then update `producer/producers/base_producer.py` to use confluent-kafka API:
```python
from confluent_kafka import Producer

# Replace KafkaProducer initialization
self.producer = Producer({
    'bootstrap.servers': self.config.bootstrap_servers,
    'client.id': 'ecommerce-producer'
})
```

**Option B: Downgrade Kafka broker**
```bash
cd infra
# Edit docker-compose.yml
# Change: confluentinc/cp-kafka:7.5.0
# To:     confluentinc/cp-kafka:5.5.0
docker-compose down
docker-compose up -d
```

**Option C: Bypass producers - Load data manually**
- Use Kafka UI to send test messages
- Or load sample CSV data directly to Snowflake
- Then run dbt models

---

### ⚠️ Known Issue #2: Spark Containers Won't Start

**Error**: `bitnami/spark:3.5.0: not found`

**Root Cause**: Docker image not available on Docker Hub

**Solution Options**:

**Option A: Use local Spark (Recommended)**
```bash
# Install Spark locally
# macOS:
brew install apache-spark

# Linux:
wget https://downloads.apache.org/spark/spark-3.5.0/spark-3.5.0-bin-hadoop3.tgz
tar -xzf spark-3.5.0-bin-hadoop3.tgz
export SPARK_HOME=$PWD/spark-3.5.0-bin-hadoop3

# Run jobs:
cd spark
spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0,net.snowflake:spark-snowflake_2.12:2.12.0 \
  jobs/user_events_job.py
```

**Option B: Use different Docker image**
```bash
# Edit infra/docker-compose.yml
# Change: bitnami/spark:3.5.0
# To:     apache/spark-py:3.4.0
docker-compose up -d spark-master spark-worker
```

**Option C: Skip Spark - Use Kafka Connect**
- Install Snowflake Sink Connector
- Direct Kafka → Snowflake ingestion
- Requires configuring Kafka Connect

---

### dbt Connection Issues

**Problem**: Cannot connect to Snowflake

**Solutions**:
```bash
# 1. Verify credentials
cat .env | grep SNOWFLAKE

# 2. Test connection
cd dbt
dbt debug

# 3. Check profiles location
echo $DBT_PROFILES_DIR
# Should be: /path/to/project/dbt

# 4. Verify Snowflake warehouse is running
# Login to Snowflake UI and check warehouse status
```

---

### No Data in Tables

**If raw tables are empty after running pipeline**:

1. **Check producers**:
   ```bash
   # Are producers running?
   ps aux | grep python.*producer

   # Check producer logs for errors
   ```

2. **Check Kafka topics**:
   - Visit http://localhost:8090
   - Navigate to Topics
   - Verify messages are being published

3. **Check Spark jobs**:
   ```bash
   # Are jobs running?
   ps aux | grep spark-submit

   # Check Spark UI: http://localhost:4040
   # Look for streaming query progress
   ```

4. **Check Snowflake**:
   ```sql
   -- Verify raw tables exist
   SHOW TABLES IN SCHEMA ECOMMERCE_ANALYTICS.RAW;

   -- Check row counts
   SELECT COUNT(*) FROM ECOMMERCE_ANALYTICS.RAW.RAW_USER_EVENTS;
   ```

---

### Kafka Infrastructure Issues

**Problem**: Kafka containers won't start

**Solutions**:
```bash
# Check for port conflicts
netstat -ano | findstr :9094

# View container logs
docker logs kafka

# Restart with fresh state
cd infra
docker-compose down -v
docker-compose up -d
```

---

### Quick Debug Commands

```bash
# Verify all Docker containers
docker ps

# Check dbt connection
cd dbt && dbt debug

# List Kafka topics
docker exec -it kafka kafka-topics --list --bootstrap-server localhost:9092

# View Kafka messages
docker exec -it kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic user_events \
  --from-beginning \
  --max-messages 10

# Check Snowflake from dbt
cd dbt && dbt run-operation list_schemas
```

## Performance Tuning

### Kafka
- Adjust `PRODUCER_EVENTS_PER_MINUTE` in `.env` to control event volume
- Default: 100 events/minute total

### Spark
- Increase worker memory/cores in `docker-compose.yml`
- Adjust batch intervals in job configurations

### dbt
- Use incremental models for large fact tables
- Partition large tables by date
- Consider switching materialization to incremental for daily models

## Next Steps

1. **Add Incremental Models**: Convert fact tables to incremental for better performance
2. **Add Data Freshness Tests**: Monitor data pipeline SLAs
3. **Create Streamlit Dashboard**: Visualize key metrics
4. **Add Alerting**: Set up notifications for test failures
5. **CI/CD**: Automate dbt runs with GitHub Actions

## Support

For issues or questions:
- Check logs in respective service directories
- Review error messages in dbt output
- Consult Kafka UI for message flow issues
