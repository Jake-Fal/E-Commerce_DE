"""
Spark Structured Streaming job for payment events
Reads from Kafka payment_events topic and writes to Snowflake raw_payment_events table
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, current_timestamp
from spark.config import KafkaConfig, SparkConfig
from spark.common.schema_registry import SchemaRegistry
from spark.common.snowflake_writer import create_streaming_query


def main():
    """Main function to run payment events streaming job"""

    # Create Spark session
    spark = SparkSession.builder \
        .appName(f"{SparkConfig.APP_NAME}-payment-events") \
        .config("spark.jars.packages", "net.snowflake:spark-snowflake_2.12:2.12.0-spark_3.5,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
        .config("spark.sql.streaming.checkpointLocation", SparkConfig.get_checkpoint_location("payment_events_job", KafkaConfig.TOPIC_PAYMENT_EVENTS)) \
        .getOrCreate()

    # Set log level
    spark.sparkContext.setLogLevel("WARN")

    print("=" * 70)
    print("Payment Events Streaming Job")
    print("=" * 70)
    print(f"Kafka Topic: {KafkaConfig.TOPIC_PAYMENT_EVENTS}")
    print(f"Kafka Bootstrap Servers: {KafkaConfig.BOOTSTRAP_SERVERS}")
    print(f"Target Table: RAW.raw_payment_events")
    print("=" * 70)
    print()

    # Read from Kafka
    kafka_df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", KafkaConfig.BOOTSTRAP_SERVERS) \
        .option("subscribe", KafkaConfig.TOPIC_PAYMENT_EVENTS) \
        .option("startingOffsets", "earliest") \
        .option("maxOffsetsPerTrigger", SparkConfig.MAX_OFFSETS_PER_TRIGGER) \
        .option("failOnDataLoss", "false") \
        .load()

    # Get schema
    payment_event_schema = SchemaRegistry.get_payment_event_schema()

    # Parse JSON and transform
    parsed_df = kafka_df.select(
        from_json(col("value").cast("string"), payment_event_schema).alias("data"),
        col("offset").alias("kafka_offset"),
        col("partition").alias("kafka_partition")
    ).select(
        col("data.payment_id"),
        col("data.order_id"),
        col("data.user_id"),
        col("data.payment_method"),
        col("data.payment_status"),
        col("data.amount"),
        col("data.currency"),
        col("data.transaction_id"),
        col("data.failure_reason"),
        col("data.timestamp"),
        col("data.ingestion_timestamp"),
        col("kafka_offset"),
        col("kafka_partition"),
        current_timestamp().alias("_loaded_at")
    )

    # Write to Snowflake
    query = create_streaming_query(
        df=parsed_df,
        job_name="payment_events_job",
        topic=KafkaConfig.TOPIC_PAYMENT_EVENTS,
        table_name="RAW.raw_payment_events"
    )

    # Wait for termination
    try:
        query.awaitTermination()
    except KeyboardInterrupt:
        print("\nStopping payment events streaming job...")
        query.stop()
        spark.stop()
        print("Job stopped successfully.")


if __name__ == "__main__":
    main()
