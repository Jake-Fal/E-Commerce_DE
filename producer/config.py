"""
Configuration for Kafka producers
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class KafkaConfig:
    """Kafka connection and topic configuration"""

    BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')

    # Topic names
    TOPIC_USER_EVENTS = os.getenv('KAFKA_TOPIC_USER_EVENTS', 'user_events')
    TOPIC_ORDER_EVENTS = os.getenv('KAFKA_TOPIC_ORDER_EVENTS', 'order_events')
    TOPIC_PAYMENT_EVENTS = os.getenv('KAFKA_TOPIC_PAYMENT_EVENTS', 'payment_events')
    TOPIC_REFUND_EVENTS = os.getenv('KAFKA_TOPIC_REFUND_EVENTS', 'refund_events')

    # Producer configuration
    CLIENT_ID = 'ecommerce-producer'
    ACKS = 'all'  # Wait for all replicas
    RETRIES = 3
    COMPRESSION_TYPE = 'gzip'
    MAX_IN_FLIGHT_REQUESTS_PER_CONNECTION = 5
    LINGER_MS = 10  # Batch messages for 10ms
    BATCH_SIZE = 16384  # 16KB batch size


class ProducerConfig:
    """Event generation configuration"""

    # Rate limiting
    EVENTS_PER_MINUTE = int(os.getenv('PRODUCER_EVENTS_PER_MINUTE', 100))

    # Data generation parameters
    NUM_USERS = int(os.getenv('PRODUCER_NUM_USERS', 1000))
    NUM_PRODUCTS = int(os.getenv('PRODUCER_NUM_PRODUCTS', 100))

    # Event distribution (probabilities)
    USER_EVENT_WEIGHT = 0.60  # 60% user events
    ORDER_EVENT_WEIGHT = 0.25  # 25% order events
    PAYMENT_EVENT_WEIGHT = 0.13  # 13% payment events
    REFUND_EVENT_WEIGHT = 0.02  # 2% refund events

    # Conversion rates
    CART_TO_CHECKOUT_RATE = 0.50  # 50% of carts lead to checkout
    CHECKOUT_TO_ORDER_RATE = 0.80  # 80% of checkouts lead to orders
    ORDER_TO_PAYMENT_RATE = 0.95  # 95% of orders trigger payment
    PAYMENT_SUCCESS_RATE = 0.90  # 90% of payments succeed
    ORDER_TO_REFUND_RATE = 0.05  # 5% of orders get refunded

    # Order configuration
    MIN_ORDER_ITEMS = 1
    MAX_ORDER_ITEMS = 5
    MIN_ITEM_QUANTITY = 1
    MAX_ITEM_QUANTITY = 3

    # Discount configuration
    DISCOUNT_PROBABILITY = 0.30  # 30% of orders have discounts
    MIN_DISCOUNT_PERCENTAGE = 5
    MAX_DISCOUNT_PERCENTAGE = 25
    TAX_RATE = 0.08  # 8% tax
