"""
User event producer
Generates user activity events (page views, product views, add to cart, etc.)
"""

from typing import Dict, Any
import random
import uuid
from producer.producers.base_producer import BaseProducer
from producer.schemas import UserEventSchema, EventType, DeviceType
from producer.config import KafkaConfig, ProducerConfig
from producer.generators.user_simulator import get_user_simulator
from producer.generators.product_catalog import get_product_catalog


class UserEventProducer(BaseProducer):
    """Producer for user activity events"""

    def __init__(self):
        """Initialize user event producer"""
        super().__init__(topic=KafkaConfig.TOPIC_USER_EVENTS)
        self.simulator = get_user_simulator(ProducerConfig.NUM_USERS)
        self.catalog = get_product_catalog()
        self.active_sessions = {}

    def generate_event(self) -> Dict[str, Any]:
        """
        Generate a single user event

        Returns:
            User event as dictionary
        """
        # Get random user and session
        user_id = self.simulator.get_random_user_id()

        # Create or reuse session (70% chance to reuse existing session)
        if self.active_sessions and random.random() < 0.70:
            session_id = random.choice(list(self.active_sessions.keys()))
        else:
            session_id = str(uuid.uuid4())
            self.active_sessions[session_id] = user_id

            # Clean up old sessions (keep max 100 active sessions)
            if len(self.active_sessions) > 100:
                old_session = list(self.active_sessions.keys())[0]
                del self.active_sessions[old_session]

        # Determine event type based on user journey
        event_type = self._determine_event_type(session_id)

        # Get random product for product-related events
        product = None
        if event_type in [EventType.PRODUCT_VIEW, EventType.ADD_TO_CART, EventType.REMOVE_FROM_CART]:
            product = self.catalog.get_random_product()

        # Determine device type
        device_type = random.choices(
            [DeviceType.MOBILE, DeviceType.TABLET, DeviceType.DESKTOP],
            weights=[0.50, 0.15, 0.35],  # 50% mobile, 15% tablet, 35% desktop
            k=1
        )[0]

        # Generate page URL
        page_url = self._generate_page_url(event_type, product)

        # Create event schema
        event = UserEventSchema(
            user_id=user_id,
            session_id=session_id,
            event_type=event_type,
            product_id=product['product_id'] if product else None,
            product_name=product['product_name'] if product else None,
            product_category=product['product_category'] if product else None,
            product_price=product['base_price'] if product else None,
            page_url=page_url,
            device_type=device_type
        )

        return event.dict()

    def _determine_event_type(self, session_id: str) -> EventType:
        """
        Determine next event type based on user journey

        Args:
            session_id: User session ID

        Returns:
            Event type
        """
        # Event type distribution
        event_weights = {
            EventType.PAGE_VIEW: 0.30,
            EventType.PRODUCT_VIEW: 0.40,
            EventType.ADD_TO_CART: 0.15,
            EventType.REMOVE_FROM_CART: 0.05,
            EventType.CHECKOUT_START: 0.10
        }

        return random.choices(
            list(event_weights.keys()),
            weights=list(event_weights.values()),
            k=1
        )[0]

    def _generate_page_url(self, event_type: EventType, product: Dict = None) -> str:
        """
        Generate realistic page URL based on event type

        Args:
            event_type: Type of event
            product: Product information (if applicable)

        Returns:
            Page URL string
        """
        base_url = "https://ecommerce-demo.com"

        if event_type == EventType.PAGE_VIEW:
            pages = ['/home', '/categories', '/deals', '/about', '/contact']
            return f"{base_url}{random.choice(pages)}"

        elif event_type == EventType.PRODUCT_VIEW and product:
            category = product['product_category'].lower().replace(' & ', '-').replace(' ', '-')
            return f"{base_url}/products/{category}/{product['product_id']}"

        elif event_type in [EventType.ADD_TO_CART, EventType.REMOVE_FROM_CART] and product:
            return f"{base_url}/cart"

        elif event_type == EventType.CHECKOUT_START:
            return f"{base_url}/checkout"

        return f"{base_url}/home"


if __name__ == "__main__":
    """Test the user event producer"""
    import time

    producer = UserEventProducer()

    try:
        producer.connect()

        print("Generating 10 sample user events...\n")

        for i in range(10):
            event = producer.generate_event()
            print(f"Event {i+1}:")
            print(f"  User: {event['user_id']}, Session: {event['session_id'][:8]}...")
            print(f"  Type: {event['event_type']}")
            if event.get('product_name'):
                print(f"  Product: {event['product_name']} (${event['product_price']})")
            print(f"  Device: {event['device_type']}")
            print()

            producer.send_event(event, key=str(event['user_id']))
            time.sleep(0.5)

        print(f"\nStats: {producer.get_stats()}")

    finally:
        producer.close()
