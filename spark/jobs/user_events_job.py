"""
Spark Structured Streaming job for user events
Reads from Kafka user_events topic and writes to Snowflake raw_user_events table
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, current_timestamp
from spark.config import KafkaConfig, SparkConfig
from spark.common.schema_registry import SchemaRegistry
from spark.common.snowflake_writer import create_streaming_query


def main():
    """Main function to run user events streaming job"""

    # Create Spark session
    spark = SparkSession.builder \
        .appName(f"{SparkConfig.APP_NAME}-user-events") \
        .config("spark.jars.packages", "net.snowflake:spark-snowflake_2.12:2.12.0-spark_3.5,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
        .config("spark.sql.streaming.checkpointLocation", SparkConfig.get_checkpoint_location("user_events_job", KafkaConfig.TOPIC_USER_EVENTS)) \
        .getOrCreate()

    # Set log level
    spark.sparkContext.setLogLevel("WARN")

    print("=" * 70)
    print("User Events Streaming Job")
    print("=" * 70)
    print(f"Kafka Topic: {KafkaConfig.TOPIC_USER_EVENTS}")
    print(f"Kafka Bootstrap Servers: {KafkaConfig.BOOTSTRAP_SERVERS}")
    print(f"Target Table: RAW.raw_user_events")
    print("=" * 70)
    print()

    # Read from Kafka
    kafka_df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", KafkaConfig.BOOTSTRAP_SERVERS) \
        .option("subscribe", KafkaConfig.TOPIC_USER_EVENTS) \
        .option("startingOffsets", "earliest") \
        .option("maxOffsetsPerTrigger", SparkConfig.MAX_OFFSETS_PER_TRIGGER) \
        .option("failOnDataLoss", "false") \
        .load()

    # Get schema
    user_event_schema = SchemaRegistry.get_user_event_schema()

    # Parse JSON and transform
    parsed_df = kafka_df.select(
        from_json(col("value").cast("string"), user_event_schema).alias("data"),
        col("offset").alias("kafka_offset"),
        col("partition").alias("kafka_partition")
    ).select(
        col("data.event_id"),
        col("data.user_id"),
        col("data.session_id"),
        col("data.event_type"),
        col("data.product_id"),
        col("data.product_name"),
        col("data.product_category"),
        col("data.product_price"),
        col("data.page_url"),
        col("data.device_type"),
        col("data.timestamp"),
        col("data.ingestion_timestamp"),
        col("kafka_offset"),
        col("kafka_partition"),
        current_timestamp().alias("_loaded_at")
    )

    # Write to Snowflake
    query = create_streaming_query(
        df=parsed_df,
        job_name="user_events_job",
        topic=KafkaConfig.TOPIC_USER_EVENTS,
        table_name="RAW.raw_user_events"
    )

    # Wait for termination
    try:
        query.awaitTermination()
    except KeyboardInterrupt:
        print("\nStopping user events streaming job...")
        query.stop()
        spark.stop()
        print("Job stopped successfully.")


if __name__ == "__main__":
    main()
