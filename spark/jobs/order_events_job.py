"""
Spark Structured Streaming job for order events
Reads from Kafka order_events topic and writes to Snowflake raw_order_events table
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, current_timestamp, to_json
from spark.config import KafkaConfig, SparkConfig
from spark.common.schema_registry import SchemaRegistry
from spark.common.snowflake_writer import create_streaming_query


def main():
    """Main function to run order events streaming job"""

    # Create Spark session
    spark = SparkSession.builder \
        .appName(f"{SparkConfig.APP_NAME}-order-events") \
        .config("spark.jars.packages", "net.snowflake:spark-snowflake_2.12:2.12.0-spark_3.5,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
        .config("spark.sql.streaming.checkpointLocation", SparkConfig.get_checkpoint_location("order_events_job", KafkaConfig.TOPIC_ORDER_EVENTS)) \
        .getOrCreate()

    # Set log level
    spark.sparkContext.setLogLevel("WARN")

    print("=" * 70)
    print("Order Events Streaming Job")
    print("=" * 70)
    print(f"Kafka Topic: {KafkaConfig.TOPIC_ORDER_EVENTS}")
    print(f"Kafka Bootstrap Servers: {KafkaConfig.BOOTSTRAP_SERVERS}")
    print(f"Target Table: RAW.raw_order_events")
    print("=" * 70)
    print()

    # Read from Kafka
    kafka_df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", KafkaConfig.BOOTSTRAP_SERVERS) \
        .option("subscribe", KafkaConfig.TOPIC_ORDER_EVENTS) \
        .option("startingOffsets", "earliest") \
        .option("maxOffsetsPerTrigger", SparkConfig.MAX_OFFSETS_PER_TRIGGER) \
        .option("failOnDataLoss", "false") \
        .load()

    # Get schema
    order_event_schema = SchemaRegistry.get_order_event_schema()

    # Parse JSON and transform
    # Convert order_items array to JSON string for Snowflake VARIANT type
    parsed_df = kafka_df.select(
        from_json(col("value").cast("string"), order_event_schema).alias("data"),
        col("offset").alias("kafka_offset"),
        col("partition").alias("kafka_partition")
    ).select(
        col("data.order_id"),
        col("data.user_id"),
        col("data.order_status"),
        col("data.total_amount"),
        col("data.discount_amount"),
        col("data.tax_amount"),
        col("data.shipping_state"),
        to_json(col("data.order_items")).alias("order_items"),  # Convert to JSON string for VARIANT
        col("data.timestamp"),
        col("data.ingestion_timestamp"),
        col("kafka_offset"),
        col("kafka_partition"),
        current_timestamp().alias("_loaded_at")
    )

    # Write to Snowflake
    query = create_streaming_query(
        df=parsed_df,
        job_name="order_events_job",
        topic=KafkaConfig.TOPIC_ORDER_EVENTS,
        table_name="RAW.raw_order_events"
    )

    # Wait for termination
    try:
        query.awaitTermination()
    except KeyboardInterrupt:
        print("\nStopping order events streaming job...")
        query.stop()
        spark.stop()
        print("Job stopped successfully.")


if __name__ == "__main__":
    main()
