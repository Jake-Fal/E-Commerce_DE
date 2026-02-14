"""
Reusable Snowflake writer for Spark Structured Streaming
Handles checkpointing and exactly-once semantics
"""

from pyspark.sql import DataFrame
from pyspark.sql.streaming import StreamingQuery
from spark.config import SnowflakeConfig, SparkConfig


class SnowflakeWriter:
    """Utility class for writing Spark streams to Snowflake"""

    @staticmethod
    def write_stream(
        df: DataFrame,
        table_name: str,
        checkpoint_location: str,
        trigger_interval: str = SparkConfig.TRIGGER_INTERVAL,
        output_mode: str = SparkConfig.SNOWFLAKE_WRITE_MODE
    ) -> StreamingQuery:
        """
        Write a DataFrame stream to Snowflake table

        Args:
            df: DataFrame to write
            table_name: Snowflake table name (schema.table or just table)
            checkpoint_location: Path for checkpoint data
            trigger_interval: Trigger interval for micro-batches
            output_mode: Output mode ('append', 'complete', 'update')

        Returns:
            StreamingQuery object
        """
        # Get Snowflake connection options
        snowflake_options = SnowflakeConfig.get_options()

        # Add table name
        if '.' in table_name:
            # Full qualified name provided
            snowflake_options['dbtable'] = table_name
        else:
            # Use default schema
            snowflake_options['dbtable'] = f"{SnowflakeConfig.SCHEMA}.{table_name}"

        # Write stream
        query = (
            df.writeStream
            .format("snowflake")
            .options(**snowflake_options)
            .option("checkpointLocation", checkpoint_location)
            .outputMode(output_mode)
            .trigger(processingTime=trigger_interval)
            .start()
        )

        return query

    @staticmethod
    def write_batch(
        df: DataFrame,
        table_name: str,
        mode: str = 'append'
    ):
        """
        Write a DataFrame batch to Snowflake table

        Args:
            df: DataFrame to write
            table_name: Snowflake table name
            mode: Write mode ('append', 'overwrite', 'error', 'ignore')
        """
        # Get Snowflake connection options
        snowflake_options = SnowflakeConfig.get_options()

        # Add table name
        if '.' in table_name:
            snowflake_options['dbtable'] = table_name
        else:
            snowflake_options['dbtable'] = f"{SnowflakeConfig.SCHEMA}.{table_name}"

        # Write batch
        df.write \
            .format("snowflake") \
            .options(**snowflake_options) \
            .mode(mode) \
            .save()


def create_streaming_query(
    df: DataFrame,
    job_name: str,
    topic: str,
    table_name: str
) -> StreamingQuery:
    """
    Create a streaming query with standard configuration

    Args:
        df: DataFrame to write
        job_name: Job name for logging
        topic: Kafka topic name
        table_name: Snowflake table name

    Returns:
        StreamingQuery object
    """
    checkpoint_location = SparkConfig.get_checkpoint_location(job_name, topic)

    print(f"Starting streaming query: {job_name}")
    print(f"  Topic: {topic}")
    print(f"  Table: {table_name}")
    print(f"  Checkpoint: {checkpoint_location}")
    print(f"  Trigger: {SparkConfig.TRIGGER_INTERVAL}")
    print()

    return SnowflakeWriter.write_stream(
        df=df,
        table_name=table_name,
        checkpoint_location=checkpoint_location
    )


if __name__ == "__main__":
    """Test Snowflake connection configuration"""
    from spark.config import SnowflakeConfig

    print("Snowflake Configuration:")
    print(f"  URL: {SnowflakeConfig.get_url()}")
    print(f"  User: {SnowflakeConfig.USER}")
    print(f"  Database: {SnowflakeConfig.DATABASE}")
    print(f"  Schema: {SnowflakeConfig.SCHEMA}")
    print(f"  Warehouse: {SnowflakeConfig.WAREHOUSE}")
    print(f"  Role: {SnowflakeConfig.ROLE}")
    print()

    print("Connection Options:")
    for key, value in SnowflakeConfig.get_options().items():
        if key != 'sfPassword':
            print(f"  {key}: {value}")
        else:
            print(f"  {key}: ****")
