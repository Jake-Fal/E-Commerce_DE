"""
Order event producer
Generates order events with multiple line items
"""

from typing import Dict, Any
import random
import uuid
from producer.producers.base_producer import BaseProducer
from producer.schemas import OrderEventSchema, OrderItem, OrderStatus
from producer.config import KafkaConfig, ProducerConfig
from producer.generators.user_simulator import get_user_simulator
from producer.generators.product_catalog import get_product_catalog


class OrderEventProducer(BaseProducer):
    """Producer for order events"""

    def __init__(self):
        """Initialize order event producer"""
        super().__init__(topic=KafkaConfig.TOPIC_ORDER_EVENTS)
        self.simulator = get_user_simulator(ProducerConfig.NUM_USERS)
        self.catalog = get_product_catalog()

        # US states for shipping
        self.us_states = [
            'CA', 'NY', 'TX', 'FL', 'IL', 'PA', 'OH', 'GA', 'NC', 'MI',
            'NJ', 'VA', 'WA', 'AZ', 'MA', 'TN', 'IN', 'MO', 'MD', 'WI',
            'CO', 'MN', 'SC', 'AL', 'LA', 'KY', 'OR', 'OK', 'CT', 'UT'
        ]

    def generate_event(self) -> Dict[str, Any]:
        """
        Generate a single order event

        Returns:
            Order event as dictionary
        """
        # Get random user
        user_id = self.simulator.get_random_user_id()

        # Generate order status (weighted distribution)
        order_status = random.choices(
            [
                OrderStatus.CREATED,
                OrderStatus.CONFIRMED,
                OrderStatus.SHIPPED,
                OrderStatus.DELIVERED,
                OrderStatus.CANCELLED
            ],
            weights=[0.10, 0.20, 0.25, 0.40, 0.05],  # Most orders are delivered
            k=1
        )[0]

        # Generate order items (1-5 items)
        num_items = random.randint(
            ProducerConfig.MIN_ORDER_ITEMS,
            ProducerConfig.MAX_ORDER_ITEMS
        )
        products = self.catalog.get_random_products(num_items)

        order_items = []
        subtotal = 0

        for product in products:
            quantity = random.randint(
                ProducerConfig.MIN_ITEM_QUANTITY,
                ProducerConfig.MAX_ITEM_QUANTITY
            )

            item = OrderItem(
                product_id=product['product_id'],
                quantity=quantity,
                unit_price=float(product['base_price'])
            )

            order_items.append(item)
            subtotal += float(product['base_price']) * quantity

        # Apply discount (30% chance)
        discount_amount = 0
        if random.random() < ProducerConfig.DISCOUNT_PROBABILITY:
            discount_percentage = random.uniform(
                ProducerConfig.MIN_DISCOUNT_PERCENTAGE,
                ProducerConfig.MAX_DISCOUNT_PERCENTAGE
            )
            discount_amount = subtotal * (discount_percentage / 100)

        # Calculate tax
        tax_amount = (subtotal - discount_amount) * ProducerConfig.TAX_RATE

        # Calculate total
        total_amount = subtotal - discount_amount + tax_amount

        # Create order event
        order = OrderEventSchema(
            order_id=str(uuid.uuid4()),
            user_id=user_id,
            order_status=order_status,
            total_amount=round(total_amount, 2),
            discount_amount=round(discount_amount, 2),
            tax_amount=round(tax_amount, 2),
            shipping_state=random.choice(self.us_states),
            order_items=order_items
        )

        return order.dict()


if __name__ == "__main__":
    """Test the order event producer"""
    import time
    import json

    producer = OrderEventProducer()

    try:
        producer.connect()

        print("Generating 5 sample order events...\n")

        for i in range(5):
            event = producer.generate_event()
            print(f"Order {i+1}:")
            print(f"  Order ID: {event['order_id'][:8]}...")
            print(f"  User: {event['user_id']}")
            print(f"  Status: {event['order_status']}")
            print(f"  Items: {len(event['order_items'])}")
            print(f"  Total: ${event['total_amount']:.2f}")
            if event['discount_amount'] > 0:
                print(f"  Discount: -${event['discount_amount']:.2f}")
            print(f"  Tax: ${event['tax_amount']:.2f}")
            print(f"  Shipping to: {event['shipping_state']}")
            print()

            producer.send_event(event, key=str(event['user_id']))
            time.sleep(1)

        print(f"\nStats: {producer.get_stats()}")

    finally:
        producer.close()
