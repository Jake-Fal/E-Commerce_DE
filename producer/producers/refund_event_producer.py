"""
Refund event producer
Generates refund events (5% of successful orders)
"""

from typing import Dict, Any
import random
import uuid
from producer.producers.base_producer import BaseProducer
from producer.schemas import RefundEventSchema, RefundReason, RefundStatus
from producer.config import KafkaConfig, ProducerConfig
from producer.generators.user_simulator import get_user_simulator


class RefundEventProducer(BaseProducer):
    """Producer for refund events"""

    def __init__(self):
        """Initialize refund event producer"""
        super().__init__(topic=KafkaConfig.TOPIC_REFUND_EVENTS)
        self.simulator = get_user_simulator(ProducerConfig.NUM_USERS)

    def generate_event(self) -> Dict[str, Any]:
        """
        Generate a single refund event

        Returns:
            Refund event as dictionary
        """
        # Get random user
        user_id = self.simulator.get_random_user_id()

        # Generate order and payment IDs (these would typically come from previous events)
        order_id = str(uuid.uuid4())
        payment_id = str(uuid.uuid4())

        # Generate refund reason (weighted distribution)
        refund_reason = random.choices(
            [
                RefundReason.CUSTOMER_REQUEST,
                RefundReason.DAMAGED_PRODUCT,
                RefundReason.WRONG_ITEM,
                RefundReason.CANCELLED_ORDER,
                RefundReason.FRAUD
            ],
            weights=[0.40, 0.25, 0.15, 0.15, 0.05],
            k=1
        )[0]

        # Generate refund status (weighted distribution)
        # Most refunds are completed, few are rejected
        refund_status = random.choices(
            [
                RefundStatus.PENDING,
                RefundStatus.COMPLETED,
                RefundStatus.REJECTED
            ],
            weights=[0.10, 0.85, 0.05],
            k=1
        )[0]

        # Generate refund amount (could be partial or full refund)
        base_amount = round(random.uniform(15.00, 500.00), 2)

        # 20% chance of partial refund
        if random.random() < 0.20:
            refund_amount = round(base_amount * random.uniform(0.30, 0.80), 2)
        else:
            refund_amount = base_amount

        # Create refund event
        refund = RefundEventSchema(
            refund_id=str(uuid.uuid4()),
            order_id=order_id,
            payment_id=payment_id,
            user_id=user_id,
            refund_amount=refund_amount,
            refund_reason=refund_reason,
            refund_status=refund_status
        )

        return refund.dict()


if __name__ == "__main__":
    """Test the refund event producer"""
    import time

    producer = RefundEventProducer()

    try:
        producer.connect()

        print("Generating 10 sample refund events...\n")

        status_counts = {
            'pending': 0,
            'completed': 0,
            'rejected': 0
        }

        for i in range(10):
            event = producer.generate_event()
            print(f"Refund {i+1}:")
            print(f"  Refund ID: {event['refund_id'][:8]}...")
            print(f"  User: {event['user_id']}")
            print(f"  Amount: ${event['refund_amount']:.2f}")
            print(f"  Reason: {event['refund_reason']}")
            print(f"  Status: {event['refund_status']}")
            print()

            status_counts[event['refund_status']] += 1

            producer.send_event(event, key=str(event['user_id']))
            time.sleep(0.5)

        print(f"\nRefund Status Distribution:")
        for status, count in status_counts.items():
            print(f"  {status.capitalize()}: {count}")

        print(f"\nProducer Stats: {producer.get_stats()}")

    finally:
        producer.close()
