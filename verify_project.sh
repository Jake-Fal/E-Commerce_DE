#!/bin/bash

# E-Commerce Analytics Platform - Project Verification Script
# This script verifies that all components have been created correctly

echo "========================================"
echo "E-Commerce Analytics Platform"
echo "Project Verification"
echo "========================================"
echo ""

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

checks_passed=0
checks_total=0

check_file() {
    ((checks_total++))
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $2"
        ((checks_passed++))
    else
        echo -e "${RED}✗${NC} $2 (NOT FOUND: $1)"
    fi
}

check_dir() {
    ((checks_total++))
    if [ -d "$1" ]; then
        echo -e "${GREEN}✓${NC} $2"
        ((checks_passed++))
    else
        echo -e "${RED}✗${NC} $2 (NOT FOUND: $1)"
    fi
}

echo "1. dbt Models"
echo "-------------"
check_file "dbt/dbt_project.yml" "dbt project configuration"
check_file "dbt/profiles.yml" "dbt profiles"
check_file "dbt/models/sources.yml" "Source definitions"

echo ""
echo "Staging Models:"
check_file "dbt/models/staging/stg_user_events.sql" "  stg_user_events"
check_file "dbt/models/staging/stg_orders.sql" "  stg_orders"
check_file "dbt/models/staging/stg_payments.sql" "  stg_payments"
check_file "dbt/models/staging/stg_refunds.sql" "  stg_refunds"
check_file "dbt/models/staging/schema.yml" "  Staging schema tests"

echo ""
echo "Dimension Models:"
check_file "dbt/models/marts/core/dim_users.sql" "  dim_users"
check_file "dbt/models/marts/core/dim_products.sql" "  dim_products"
check_file "dbt/models/marts/core/dim_date.sql" "  dim_date"

echo ""
echo "Fact Models:"
check_file "dbt/models/marts/core/fact_orders.sql" "  fact_orders"
check_file "dbt/models/marts/core/fact_payments.sql" "  fact_payments"
check_file "dbt/models/marts/core/fact_refunds.sql" "  fact_refunds"
check_file "dbt/models/marts/core/fact_user_activity.sql" "  fact_user_activity"
check_file "dbt/models/marts/core/schema.yml" "  Core schema tests"

echo ""
echo "Metrics Models:"
check_file "dbt/models/marts/metrics/daily_revenue.sql" "  daily_revenue"
check_file "dbt/models/marts/metrics/conversion_metrics.sql" "  conversion_metrics"
check_file "dbt/models/marts/metrics/top_products.sql" "  top_products"
check_file "dbt/models/marts/metrics/schema.yml" "  Metrics schema tests"

echo ""
echo "2. Event Producers"
echo "-------------------"
check_file "producer/run_all_producers.py" "Producer orchestrator"
check_file "producer/schemas.py" "Event schemas"
check_file "producer/config.py" "Producer configuration"
check_file "producer/producers/user_event_producer.py" "User event producer"
check_file "producer/producers/order_event_producer.py" "Order event producer"
check_file "producer/producers/payment_event_producer.py" "Payment event producer"
check_file "producer/producers/refund_event_producer.py" "Refund event producer"
check_file "producer/requirements.txt" "Producer dependencies"

echo ""
echo "3. Spark Streaming Jobs"
echo "------------------------"
check_file "spark/config.py" "Spark configuration"
check_file "spark/jobs/user_events_job.py" "User events job"
check_file "spark/jobs/order_events_job.py" "Order events job"
check_file "spark/jobs/payment_events_job.py" "Payment events job"
check_file "spark/jobs/refund_events_job.py" "Refund events job"
check_file "spark/common/schema_registry.py" "Schema registry"
check_file "spark/common/snowflake_writer.py" "Snowflake writer"

echo ""
echo "4. Infrastructure"
echo "------------------"
check_file "infra/docker-compose.yml" "Docker Compose configuration"
check_file ".env" "Environment variables"
check_file ".gitignore" "Git ignore file"

echo ""
echo "5. Documentation"
echo "-----------------"
check_file "README.md" "Main README"
check_file "docs/SETUP.md" "Setup guide"
check_file "docs/DBT_MODELS.md" "dbt models documentation"
check_file "docs/PROJECT_SUMMARY.md" "Project summary"

echo ""
echo "========================================"
echo "Verification Summary"
echo "========================================"
echo ""
echo "Checks passed: $checks_passed / $checks_total"
echo ""

if [ $checks_passed -eq $checks_total ]; then
    echo -e "${GREEN}✓ All components verified successfully!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Add Snowflake credentials to .env"
    echo "2. Start Kafka: cd infra && docker-compose up -d"
    echo "3. Run dbt: cd dbt && dbt run && dbt test"
    echo ""
else
    echo -e "${YELLOW}⚠ Some components are missing${NC}"
    echo ""
    echo "Missing: $((checks_total - checks_passed)) files"
    echo ""
fi

echo "For detailed setup instructions, see docs/SETUP.md"
echo ""
