"""
Orchestration script to run all event producers
Runs 4 producers in separate threads with coordinated event generation
"""

import threading
import time
import logging
import signal
import sys
from datetime import datetime
from producers.user_event_producer import UserEventProducer
from producers.order_event_producer import OrderEventProducer
from producers.payment_event_producer import PaymentEventProducer
from producers.refund_event_producer import RefundEventProducer
from config import ProducerConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Global flag for graceful shutdown
shutdown_flag = threading.Event()


def signal_handler(sig, frame):
    """Handle interrupt signal for graceful shutdown"""
    logger.info("Received shutdown signal. Stopping producers...")
    shutdown_flag.set()


def run_producer(producer_class, name: str, events_per_minute: int):
    """
    Run a single producer in a loop

    Args:
        producer_class: Producer class to instantiate
        name: Producer name for logging
        events_per_minute: Target events per minute
    """
    logger.info(f"Starting {name}...")

    producer = producer_class()

    try:
        # Connect to Kafka
        if not producer.connect():
            logger.error(f"{name} failed to connect to Kafka")
            return

        # Calculate sleep time between events
        sleep_time = 60.0 / events_per_minute if events_per_minute > 0 else 1.0

        event_count = 0
        start_time = datetime.now()

        # Produce events until shutdown
        while not shutdown_flag.is_set():
            try:
                # Generate and send event
                producer.produce_event()
                event_count += 1

                # Log progress every 100 events
                if event_count % 100 == 0:
                    elapsed = (datetime.now() - start_time).total_seconds()
                    rate = event_count / elapsed * 60 if elapsed > 0 else 0
                    logger.info(
                        f"{name}: {event_count} events sent "
                        f"(rate: {rate:.1f} events/min)"
                    )

                # Sleep to maintain target rate
                time.sleep(sleep_time)

            except Exception as e:
                logger.error(f"{name} error: {e}")
                time.sleep(1)

    except Exception as e:
        logger.error(f"{name} fatal error: {e}")

    finally:
        # Get final stats
        stats = producer.get_stats()
        elapsed = (datetime.now() - start_time).total_seconds()
        rate = stats['messages_sent'] / elapsed * 60 if elapsed > 0 else 0

        logger.info(
            f"{name} stopped. "
            f"Total: {stats['messages_sent']} events, "
            f"Errors: {stats['errors']}, "
            f"Rate: {rate:.1f} events/min"
        )

        producer.close()


def main():
    """Main orchestration function"""
    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    logger.info("=" * 70)
    logger.info("E-Commerce Event Producers")
    logger.info("=" * 70)
    logger.info(f"Target rate: {ProducerConfig.EVENTS_PER_MINUTE} total events/minute")
    logger.info(f"Number of users: {ProducerConfig.NUM_USERS}")
    logger.info(f"Number of products: {ProducerConfig.NUM_PRODUCTS}")
    logger.info("=" * 70)

    # Calculate events per minute for each producer based on weights
    total_rate = ProducerConfig.EVENTS_PER_MINUTE

    user_events_rate = int(total_rate * ProducerConfig.USER_EVENT_WEIGHT)
    order_events_rate = int(total_rate * ProducerConfig.ORDER_EVENT_WEIGHT)
    payment_events_rate = int(total_rate * ProducerConfig.PAYMENT_EVENT_WEIGHT)
    refund_events_rate = int(total_rate * ProducerConfig.REFUND_EVENT_WEIGHT)

    logger.info(f"Event distribution:")
    logger.info(f"  User events: {user_events_rate} events/min ({ProducerConfig.USER_EVENT_WEIGHT*100:.0f}%)")
    logger.info(f"  Order events: {order_events_rate} events/min ({ProducerConfig.ORDER_EVENT_WEIGHT*100:.0f}%)")
    logger.info(f"  Payment events: {payment_events_rate} events/min ({ProducerConfig.PAYMENT_EVENT_WEIGHT*100:.0f}%)")
    logger.info(f"  Refund events: {refund_events_rate} events/min ({ProducerConfig.REFUND_EVENT_WEIGHT*100:.0f}%)")
    logger.info("=" * 70)

    # Create producer threads
    threads = [
        threading.Thread(
            target=run_producer,
            args=(UserEventProducer, "UserEventProducer", user_events_rate),
            name="UserEventProducer"
        ),
        threading.Thread(
            target=run_producer,
            args=(OrderEventProducer, "OrderEventProducer", order_events_rate),
            name="OrderEventProducer"
        ),
        threading.Thread(
            target=run_producer,
            args=(PaymentEventProducer, "PaymentEventProducer", payment_events_rate),
            name="PaymentEventProducer"
        ),
        threading.Thread(
            target=run_producer,
            args=(RefundEventProducer, "RefundEventProducer", refund_events_rate),
            name="RefundEventProducer"
        )
    ]

    # Start all threads
    logger.info("Starting all producers...")
    for thread in threads:
        thread.daemon = True
        thread.start()

    logger.info("All producers started. Press Ctrl+C to stop.")
    logger.info("=" * 70)

    # Wait for shutdown signal
    try:
        while not shutdown_flag.is_set():
            time.sleep(1)
    except KeyboardInterrupt:
        pass

    # Wait for all threads to complete
    logger.info("Waiting for producers to stop...")
    for thread in threads:
        thread.join(timeout=10)

    logger.info("All producers stopped. Goodbye!")


if __name__ == "__main__":
    main()
