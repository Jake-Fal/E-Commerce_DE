"""
Base producer class for Kafka event producers
Abstract class with common Kafka connection and sending logic
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
import json
import logging
from kafka import KafkaProducer
from kafka.errors import KafkaError
from producer.config import KafkaConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class BaseProducer(ABC):
    """Abstract base class for Kafka producers"""

    def __init__(self, topic: str):
        """
        Initialize Kafka producer

        Args:
            topic: Kafka topic name
        """
        self.topic = topic
        self.logger = logging.getLogger(self.__class__.__name__)
        self.producer = None
        self._message_count = 0
        self._error_count = 0

    def connect(self) -> bool:
        """
        Establish connection to Kafka broker

        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=KafkaConfig.BOOTSTRAP_SERVERS,
                client_id=f'{KafkaConfig.CLIENT_ID}-{self.topic}',
                acks=KafkaConfig.ACKS,
                retries=KafkaConfig.RETRIES,
                compression_type=KafkaConfig.COMPRESSION_TYPE,
                max_in_flight_requests_per_connection=KafkaConfig.MAX_IN_FLIGHT_REQUESTS_PER_CONNECTION,
                linger_ms=KafkaConfig.LINGER_MS,
                batch_size=KafkaConfig.BATCH_SIZE,
                value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
                key_serializer=lambda k: str(k).encode('utf-8') if k else None
            )
            self.logger.info(f"Connected to Kafka broker at {KafkaConfig.BOOTSTRAP_SERVERS}")
            self.logger.info(f"Publishing to topic: {self.topic}")
            return True

        except KafkaError as e:
            self.logger.error(f"Failed to connect to Kafka: {e}")
            return False

    def send_event(self, event: Dict[str, Any], key: str = None) -> bool:
        """
        Send event to Kafka topic

        Args:
            event: Event data as dictionary
            key: Optional partition key

        Returns:
            True if send successful, False otherwise
        """
        if not self.producer:
            self.logger.error("Producer not connected. Call connect() first.")
            return False

        try:
            # Send message
            future = self.producer.send(
                self.topic,
                value=event,
                key=key
            )

            # Wait for send to complete (with timeout)
            record_metadata = future.get(timeout=10)

            self._message_count += 1

            if self._message_count % 100 == 0:
                self.logger.info(
                    f"Sent {self._message_count} messages to {self.topic} "
                    f"(partition: {record_metadata.partition}, offset: {record_metadata.offset})"
                )

            return True

        except KafkaError as e:
            self._error_count += 1
            self.logger.error(f"Failed to send message: {e}")
            return False

        except Exception as e:
            self._error_count += 1
            self.logger.error(f"Unexpected error: {e}")
            return False

    def flush(self):
        """Flush pending messages"""
        if self.producer:
            self.producer.flush()
            self.logger.info("Flushed all pending messages")

    def close(self):
        """Close Kafka producer connection"""
        if self.producer:
            self.producer.flush()
            self.producer.close()
            self.logger.info(
                f"Closed producer. Total messages sent: {self._message_count}, "
                f"Errors: {self._error_count}"
            )

    def get_stats(self) -> Dict[str, int]:
        """Get producer statistics"""
        return {
            'messages_sent': self._message_count,
            'errors': self._error_count
        }

    @abstractmethod
    def generate_event(self) -> Dict[str, Any]:
        """
        Generate a single event
        Must be implemented by subclasses

        Returns:
            Event data as dictionary
        """
        pass

    def produce_event(self, key: str = None) -> bool:
        """
        Generate and send a single event

        Args:
            key: Optional partition key

        Returns:
            True if successful, False otherwise
        """
        event = self.generate_event()
        return self.send_event(event, key)

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
