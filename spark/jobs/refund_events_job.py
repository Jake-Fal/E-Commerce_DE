"""
Spark Structured Streaming job for refund events
Reads from Kafka refund_events topic and writes to Snowflake raw_refund_events table
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, current_timestamp
from spark.config import KafkaConfig, SparkConfig
from spark.common.schema_registry import SchemaRegistry
from spark.common.snowflake_writer import create_streaming_query


def main():
    """Main function to run refund events streaming job"""

    # Create Spark session
    spark = SparkSession.builder \
        .appName(f"{SparkConfig.APP_NAME}-refund-events") \
        .config("spark.jars.packages", "net.snowflake:spark-snowflake_2.12:2.12.0-spark_3.5,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
        .config("spark.sql.streaming.checkpointLocation", SparkConfig.get_checkpoint_location("refund_events_job", KafkaConfig.TOPIC_REFUND_EVENTS)) \
        .getOrCreate()

    # Set log level
    spark.sparkContext.setLogLevel("WARN")

    print("=" * 70)
    print("Refund Events Streaming Job")
    print("=" * 70)
    print(f"Kafka Topic: {KafkaConfig.TOPIC_REFUND_EVENTS}")
    print(f"Kafka Bootstrap Servers: {KafkaConfig.BOOTSTRAP_SERVERS}")
    print(f"Target Table: RAW.raw_refund_events")
    print("=" * 70)
    print()

    # Read from Kafka
    kafka_df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", KafkaConfig.BOOTSTRAP_SERVERS) \
        .option("subscribe", KafkaConfig.TOPIC_REFUND_EVENTS) \
        .option("startingOffsets", "earliest") \
        .option("maxOffsetsPerTrigger", SparkConfig.MAX_OFFSETS_PER_TRIGGER) \
        .option("failOnDataLoss", "false") \
        .load()

    # Get schema
    refund_event_schema = SchemaRegistry.get_refund_event_schema()

    # Parse JSON and transform
    parsed_df = kafka_df.select(
        from_json(col("value").cast("string"), refund_event_schema).alias("data"),
        col("offset").alias("kafka_offset"),
        col("partition").alias("kafka_partition")
    ).select(
        col("data.refund_id"),
        col("data.order_id"),
        col("data.payment_id"),
        col("data.user_id"),
        col("data.refund_amount"),
        col("data.refund_reason"),
        col("data.refund_status"),
        col("data.timestamp"),
        col("data.ingestion_timestamp"),
        col("kafka_offset"),
        col("kafka_partition"),
        current_timestamp().alias("_loaded_at")
    )

    # Write to Snowflake
    query = create_streaming_query(
        df=parsed_df,
        job_name="refund_events_job",
        topic=KafkaConfig.TOPIC_REFUND_EVENTS,
        table_name="RAW.raw_refund_events"
    )

    # Wait for termination
    try:
        query.awaitTermination()
    except KeyboardInterrupt:
        print("\nStopping refund events streaming job...")
        query.stop()
        spark.stop()
        print("Job stopped successfully.")


if __name__ == "__main__":
    main()
