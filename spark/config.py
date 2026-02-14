"""
Configuration for Spark streaming jobs
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class SnowflakeConfig:
    """Snowflake connection configuration"""

    ACCOUNT = os.getenv('SNOWFLAKE_ACCOUNT')
    USER = os.getenv('SNOWFLAKE_USER')
    PASSWORD = os.getenv('SNOWFLAKE_PASSWORD')
    WAREHOUSE = os.getenv('SNOWFLAKE_WAREHOUSE', 'COMPUTE_WH')
    DATABASE = os.getenv('SNOWFLAKE_DATABASE', 'ECOMMERCE_ANALYTICS')
    SCHEMA = os.getenv('SNOWFLAKE_SCHEMA', 'RAW')
    ROLE = os.getenv('SNOWFLAKE_ROLE', 'ECOMMERCE_ROLE')

    @classmethod
    def get_url(cls) -> str:
        """Get Snowflake URL"""
        return f"{cls.ACCOUNT}.snowflakecomputing.com"

    @classmethod
    def get_options(cls) -> dict:
        """Get Snowflake connection options for Spark"""
        return {
            'sfURL': cls.get_url(),
            'sfUser': cls.USER,
            'sfPassword': cls.PASSWORD,
            'sfDatabase': cls.DATABASE,
            'sfSchema': cls.SCHEMA,
            'sfWarehouse': cls.WAREHOUSE,
            'sfRole': cls.ROLE
        }


class KafkaConfig:
    """Kafka connection configuration"""

    BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')

    # Topic names
    TOPIC_USER_EVENTS = os.getenv('KAFKA_TOPIC_USER_EVENTS', 'user_events')
    TOPIC_ORDER_EVENTS = os.getenv('KAFKA_TOPIC_ORDER_EVENTS', 'order_events')
    TOPIC_PAYMENT_EVENTS = os.getenv('KAFKA_TOPIC_PAYMENT_EVENTS', 'payment_events')
    TOPIC_REFUND_EVENTS = os.getenv('KAFKA_TOPIC_REFUND_EVENTS', 'refund_events')


class SparkConfig:
    """Spark streaming configuration"""

    APP_NAME = os.getenv('SPARK_APP_NAME', 'ecommerce-streaming')
    CHECKPOINT_BASE_DIR = os.getenv('SPARK_CHECKPOINT_BASE_DIR', '/tmp/spark-checkpoints')

    # Streaming configuration
    TRIGGER_INTERVAL = '30 seconds'  # Process micro-batches every 30 seconds
    MAX_OFFSETS_PER_TRIGGER = 10000  # Max records per micro-batch

    # Snowflake write configuration
    SNOWFLAKE_WRITE_MODE = 'append'

    @classmethod
    def get_checkpoint_location(cls, job_name: str, topic: str) -> str:
        """Get checkpoint location for a specific job"""
        return f"{cls.CHECKPOINT_BASE_DIR}/{job_name}/{topic}"
