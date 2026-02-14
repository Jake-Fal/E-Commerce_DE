#!/bin/bash

# Script to create Kafka topics for E-Commerce streaming platform
# Run this after starting docker-compose services

echo "Creating Kafka topics for E-Commerce Analytics Platform..."

# Wait for Kafka to be ready
echo "Waiting for Kafka to be ready..."
sleep 10

# Create user_events topic
docker exec kafka kafka-topics --create \
  --topic user_events \
  --bootstrap-server localhost:9092 \
  --partitions 3 \
  --replication-factor 1 \
  --config retention.ms=604800000

echo "✓ Created topic: user_events"

# Create order_events topic
docker exec kafka kafka-topics --create \
  --topic order_events \
  --bootstrap-server localhost:9092 \
  --partitions 3 \
  --replication-factor 1 \
  --config retention.ms=604800000

echo "✓ Created topic: order_events"

# Create payment_events topic
docker exec kafka kafka-topics --create \
  --topic payment_events \
  --bootstrap-server localhost:9092 \
  --partitions 3 \
  --replication-factor 1 \
  --config retention.ms=604800000

echo "✓ Created topic: payment_events"

# Create refund_events topic
docker exec kafka kafka-topics --create \
  --topic refund_events \
  --bootstrap-server localhost:9092 \
  --partitions 3 \
  --replication-factor 1 \
  --config retention.ms=604800000

echo "✓ Created topic: refund_events"

echo ""
echo "All topics created successfully!"
echo ""
echo "Listing all topics:"
docker exec kafka kafka-topics --list --bootstrap-server localhost:9092
