"""
PySpark schema registry
Defines StructType schemas for all event types
Mirrors the Pydantic schemas from producer/schemas.py
"""

from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
    DecimalType,
    TimestampType,
    LongType,
    ArrayType
)


class SchemaRegistry:
    """Central registry for all PySpark schemas"""

    @staticmethod
    def get_user_event_schema() -> StructType:
        """
        Schema for user activity events

        Returns:
            StructType for user events
        """
        return StructType([
            StructField("event_id", StringType(), False),
            StructField("user_id", IntegerType(), False),
            StructField("session_id", StringType(), False),
            StructField("event_type", StringType(), False),
            StructField("product_id", IntegerType(), True),
            StructField("product_name", StringType(), True),
            StructField("product_category", StringType(), True),
            StructField("product_price", DecimalType(10, 2), True),
            StructField("page_url", StringType(), True),
            StructField("device_type", StringType(), False),
            StructField("timestamp", TimestampType(), False),
            StructField("ingestion_timestamp", TimestampType(), False)
        ])

    @staticmethod
    def get_order_item_schema() -> StructType:
        """
        Schema for order line items

        Returns:
            StructType for order items
        """
        return StructType([
            StructField("product_id", IntegerType(), False),
            StructField("quantity", IntegerType(), False),
            StructField("unit_price", DecimalType(10, 2), False)
        ])

    @staticmethod
    def get_order_event_schema() -> StructType:
        """
        Schema for order events

        Returns:
            StructType for order events
        """
        return StructType([
            StructField("order_id", StringType(), False),
            StructField("user_id", IntegerType(), False),
            StructField("order_status", StringType(), False),
            StructField("total_amount", DecimalType(10, 2), False),
            StructField("discount_amount", DecimalType(10, 2), False),
            StructField("tax_amount", DecimalType(10, 2), False),
            StructField("shipping_state", StringType(), False),
            StructField("order_items", ArrayType(SchemaRegistry.get_order_item_schema()), False),
            StructField("timestamp", TimestampType(), False),
            StructField("ingestion_timestamp", TimestampType(), False)
        ])

    @staticmethod
    def get_payment_event_schema() -> StructType:
        """
        Schema for payment events

        Returns:
            StructType for payment events
        """
        return StructType([
            StructField("payment_id", StringType(), False),
            StructField("order_id", StringType(), False),
            StructField("user_id", IntegerType(), False),
            StructField("payment_method", StringType(), False),
            StructField("payment_status", StringType(), False),
            StructField("amount", DecimalType(10, 2), False),
            StructField("currency", StringType(), False),
            StructField("transaction_id", StringType(), True),
            StructField("failure_reason", StringType(), True),
            StructField("timestamp", TimestampType(), False),
            StructField("ingestion_timestamp", TimestampType(), False)
        ])

    @staticmethod
    def get_refund_event_schema() -> StructType:
        """
        Schema for refund events

        Returns:
            StructType for refund events
        """
        return StructType([
            StructField("refund_id", StringType(), False),
            StructField("order_id", StringType(), False),
            StructField("payment_id", StringType(), False),
            StructField("user_id", IntegerType(), False),
            StructField("refund_amount", DecimalType(10, 2), False),
            StructField("refund_reason", StringType(), False),
            StructField("refund_status", StringType(), False),
            StructField("timestamp", TimestampType(), False),
            StructField("ingestion_timestamp", TimestampType(), False)
        ])


# Convenience functions for easy access
def get_schema(event_type: str) -> StructType:
    """
    Get schema by event type name

    Args:
        event_type: Type of event ('user', 'order', 'payment', 'refund')

    Returns:
        StructType for the event

    Raises:
        ValueError: If event_type is not recognized
    """
    schema_map = {
        'user': SchemaRegistry.get_user_event_schema,
        'order': SchemaRegistry.get_order_event_schema,
        'payment': SchemaRegistry.get_payment_event_schema,
        'refund': SchemaRegistry.get_refund_event_schema
    }

    if event_type not in schema_map:
        raise ValueError(f"Unknown event type: {event_type}")

    return schema_map[event_type]()


if __name__ == "__main__":
    """Test the schema registry"""
    print("User Event Schema:")
    print(SchemaRegistry.get_user_event_schema().simpleString())
    print()

    print("Order Event Schema:")
    print(SchemaRegistry.get_order_event_schema().simpleString())
    print()

    print("Payment Event Schema:")
    print(SchemaRegistry.get_payment_event_schema().simpleString())
    print()

    print("Refund Event Schema:")
    print(SchemaRegistry.get_refund_event_schema().simpleString())
