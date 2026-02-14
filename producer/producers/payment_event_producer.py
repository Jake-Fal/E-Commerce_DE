"""
Payment event producer
Generates payment events with 90% success rate
"""

from typing import Dict, Any
import random
import uuid
from producer.producers.base_producer import BaseProducer
from producer.schemas import PaymentEventSchema, PaymentMethod, PaymentStatus
from producer.config import KafkaConfig, ProducerConfig
from producer.generators.user_simulator import get_user_simulator


class PaymentEventProducer(BaseProducer):
    """Producer for payment events"""

    def __init__(self):
        """Initialize payment event producer"""
        super().__init__(topic=KafkaConfig.TOPIC_PAYMENT_EVENTS)
        self.simulator = get_user_simulator(ProducerConfig.NUM_USERS)

        # Payment failure reasons
        self.failure_reasons = [
            'Insufficient funds',
            'Card declined by issuer',
            'Invalid card number',
            'Card expired',
            'Payment gateway timeout',
            'Security check failed',
            'Daily limit exceeded',
            'Suspected fraud',
            'Invalid CVV code',
            'Payment processor unavailable'
        ]

    def generate_event(self) -> Dict[str, Any]:
        """
        Generate a single payment event

        Returns:
            Payment event as dictionary
        """
        # Get random user
        user_id = self.simulator.get_random_user_id()

        # Generate order ID (this would typically come from order event)
        order_id = str(uuid.uuid4())

        # Generate payment method (weighted distribution)
        payment_method = random.choices(
            [
                PaymentMethod.CREDIT_CARD,
                PaymentMethod.DEBIT_CARD,
                PaymentMethod.PAYPAL,
                PaymentMethod.APPLE_PAY,
                PaymentMethod.GOOGLE_PAY
            ],
            weights=[0.45, 0.25, 0.15, 0.10, 0.05],
            k=1
        )[0]

        # Determine payment status (90% success rate)
        is_success = random.random() < ProducerConfig.PAYMENT_SUCCESS_RATE

        payment_status = PaymentStatus.COMPLETED if is_success else PaymentStatus.FAILED

        # Generate payment amount (realistic order totals)
        amount = round(random.uniform(15.00, 500.00), 2)

        # Generate transaction ID for successful payments
        transaction_id = f"TXN-{uuid.uuid4().hex[:16].upper()}" if is_success else None

        # Generate failure reason for failed payments
        failure_reason = None if is_success else random.choice(self.failure_reasons)

        # Create payment event
        payment = PaymentEventSchema(
            payment_id=str(uuid.uuid4()),
            order_id=order_id,
            user_id=user_id,
            payment_method=payment_method,
            payment_status=payment_status,
            amount=amount,
            currency='USD',
            transaction_id=transaction_id,
            failure_reason=failure_reason
        )

        return payment.dict()


if __name__ == "__main__":
    """Test the payment event producer"""
    import time

    producer = PaymentEventProducer()

    try:
        producer.connect()

        print("Generating 10 sample payment events...\n")

        success_count = 0
        failure_count = 0

        for i in range(10):
            event = producer.generate_event()
            print(f"Payment {i+1}:")
            print(f"  Payment ID: {event['payment_id'][:8]}...")
            print(f"  User: {event['user_id']}")
            print(f"  Method: {event['payment_method']}")
            print(f"  Amount: ${event['amount']:.2f}")
            print(f"  Status: {event['payment_status']}")

            if event['payment_status'] == 'completed':
                print(f"  Transaction ID: {event['transaction_id']}")
                success_count += 1
            else:
                print(f"  Failure Reason: {event['failure_reason']}")
                failure_count += 1

            print()

            producer.send_event(event, key=str(event['user_id']))
            time.sleep(0.5)

        print(f"\nPayment Results:")
        print(f"  Successful: {success_count}")
        print(f"  Failed: {failure_count}")
        print(f"  Success Rate: {success_count/10*100:.1f}%")
        print(f"\nProducer Stats: {producer.get_stats()}")

    finally:
        producer.close()
