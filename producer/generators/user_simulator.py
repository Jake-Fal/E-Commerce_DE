"""
User behavior simulator
Generates coordinated user journeys (view → cart → checkout → order → payment → refund)
"""

from typing import List, Dict, Optional
from datetime import datetime, timedelta
import random
from producer.generators.product_catalog import get_product_catalog


class UserSession:
    """Represents a user session with coordinated event flow"""

    def __init__(self, user_id: int, session_id: str):
        self.user_id = user_id
        self.session_id = session_id
        self.viewed_products: List[Dict] = []
        self.cart_items: List[Dict] = []
        self.started_checkout: bool = False
        self.order_created: Optional[str] = None
        self.payment_attempted: bool = False

    def can_add_to_cart(self) -> bool:
        """Check if user can add items to cart"""
        return len(self.viewed_products) > 0

    def can_start_checkout(self) -> bool:
        """Check if user can start checkout"""
        return len(self.cart_items) > 0 and not self.started_checkout

    def can_create_order(self) -> bool:
        """Check if user can create an order"""
        return self.started_checkout and self.order_created is None

    def can_attempt_payment(self) -> bool:
        """Check if user can attempt payment"""
        return self.order_created is not None and not self.payment_attempted


class UserSimulator:
    """Simulates realistic user behavior patterns"""

    def __init__(self, num_users: int = 1000):
        self.num_users = num_users
        self.catalog = get_product_catalog()
        self.active_sessions: Dict[str, UserSession] = {}

    def get_random_user_id(self) -> int:
        """Get a random user ID"""
        return random.randint(1, self.num_users)

    def get_or_create_session(self, session_id: str, user_id: int) -> UserSession:
        """Get existing session or create new one"""
        if session_id not in self.active_sessions:
            self.active_sessions[session_id] = UserSession(user_id, session_id)
        return self.active_sessions[session_id]

    def simulate_browsing_session(self, user_id: int, session_id: str) -> List[Dict]:
        """Simulate a browsing session with multiple page views"""
        events = []
        session = self.get_or_create_session(session_id, user_id)

        # User views 2-5 products
        num_views = random.randint(2, 5)
        products = self.catalog.get_random_products(num_views)

        for product in products:
            session.viewed_products.append(product)
            events.append({
                'type': 'user_event',
                'event_type': 'product_view',
                'user_id': user_id,
                'session_id': session_id,
                'product': product
            })

        return events

    def simulate_add_to_cart(self, user_id: int, session_id: str) -> Optional[Dict]:
        """Simulate adding product to cart"""
        session = self.get_or_create_session(session_id, user_id)

        if not session.can_add_to_cart():
            return None

        # Pick from viewed products
        if session.viewed_products:
            product = random.choice(session.viewed_products)
            quantity = random.randint(1, 3)

            cart_item = {
                'product': product,
                'quantity': quantity
            }
            session.cart_items.append(cart_item)

            return {
                'type': 'user_event',
                'event_type': 'add_to_cart',
                'user_id': user_id,
                'session_id': session_id,
                'product': product
            }

        return None

    def simulate_checkout_start(self, user_id: int, session_id: str) -> Optional[Dict]:
        """Simulate starting checkout process"""
        session = self.get_or_create_session(session_id, user_id)

        if not session.can_start_checkout():
            return None

        session.started_checkout = True

        return {
            'type': 'user_event',
            'event_type': 'checkout_start',
            'user_id': user_id,
            'session_id': session_id,
            'cart_items': session.cart_items
        }

    def simulate_order_creation(self, user_id: int, session_id: str, order_id: str) -> Optional[Dict]:
        """Simulate order creation"""
        session = self.get_or_create_session(session_id, user_id)

        if not session.can_create_order():
            return None

        session.order_created = order_id

        # Calculate order totals
        subtotal = sum(
            float(item['product']['base_price']) * item['quantity']
            for item in session.cart_items
        )

        # Apply discount (30% chance)
        discount_amount = 0
        if random.random() < 0.30:
            discount_percentage = random.uniform(5, 25)
            discount_amount = subtotal * (discount_percentage / 100)

        # Calculate tax
        tax_amount = (subtotal - discount_amount) * 0.08

        total_amount = subtotal - discount_amount + tax_amount

        # Random US state
        states = ['CA', 'NY', 'TX', 'FL', 'IL', 'PA', 'OH', 'GA', 'NC', 'MI']

        return {
            'type': 'order_event',
            'order_id': order_id,
            'user_id': user_id,
            'order_status': 'created',
            'total_amount': round(total_amount, 2),
            'discount_amount': round(discount_amount, 2),
            'tax_amount': round(tax_amount, 2),
            'shipping_state': random.choice(states),
            'order_items': [
                {
                    'product_id': item['product']['product_id'],
                    'quantity': item['quantity'],
                    'unit_price': float(item['product']['base_price'])
                }
                for item in session.cart_items
            ]
        }

    def simulate_payment_attempt(
        self,
        user_id: int,
        session_id: str,
        order_id: str,
        payment_id: str,
        total_amount: float
    ) -> Optional[Dict]:
        """Simulate payment attempt (90% success rate)"""
        session = self.get_or_create_session(session_id, user_id)

        if not session.can_attempt_payment():
            return None

        session.payment_attempted = True

        # 90% success rate
        is_success = random.random() < 0.90

        payment_methods = ['credit_card', 'debit_card', 'paypal', 'apple_pay', 'google_pay']
        failure_reasons = [
            'Insufficient funds',
            'Card declined',
            'Invalid card number',
            'Card expired',
            'Payment gateway timeout'
        ]

        return {
            'type': 'payment_event',
            'payment_id': payment_id,
            'order_id': order_id,
            'user_id': user_id,
            'payment_method': random.choice(payment_methods),
            'payment_status': 'completed' if is_success else 'failed',
            'amount': total_amount,
            'currency': 'USD',
            'transaction_id': f'TXN-{payment_id[:8]}' if is_success else None,
            'failure_reason': None if is_success else random.choice(failure_reasons)
        }

    def simulate_refund(
        self,
        user_id: int,
        order_id: str,
        payment_id: str,
        refund_id: str,
        refund_amount: float
    ) -> Dict:
        """Simulate refund request (triggered for 5% of successful orders)"""
        refund_reasons = [
            'customer_request',
            'damaged_product',
            'wrong_item',
            'cancelled_order'
        ]

        return {
            'type': 'refund_event',
            'refund_id': refund_id,
            'order_id': order_id,
            'payment_id': payment_id,
            'user_id': user_id,
            'refund_amount': refund_amount,
            'refund_reason': random.choice(refund_reasons),
            'refund_status': 'completed'
        }

    def cleanup_session(self, session_id: str):
        """Remove completed session"""
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]

    def generate_complete_user_journey(self, user_id: int, session_id: str) -> List[Dict]:
        """Generate a complete user journey from browsing to purchase"""
        events = []

        # 1. Browse products
        browse_events = self.simulate_browsing_session(user_id, session_id)
        events.extend(browse_events)

        # 2. Add to cart (70% probability)
        if random.random() < 0.70:
            cart_event = self.simulate_add_to_cart(user_id, session_id)
            if cart_event:
                events.append(cart_event)

                # 3. Start checkout (50% of those who added to cart)
                if random.random() < 0.50:
                    checkout_event = self.simulate_checkout_start(user_id, session_id)
                    if checkout_event:
                        events.append(checkout_event)

        return events


# Global simulator instance
_simulator = None


def get_user_simulator(num_users: int = 1000) -> UserSimulator:
    """Get or create the global user simulator instance"""
    global _simulator
    if _simulator is None:
        _simulator = UserSimulator(num_users)
    return _simulator


if __name__ == "__main__":
    # Test the simulator
    import uuid

    simulator = UserSimulator(num_users=100)
    user_id = simulator.get_random_user_id()
    session_id = str(uuid.uuid4())

    print(f"Simulating user journey for User {user_id}, Session {session_id}\n")

    events = simulator.generate_complete_user_journey(user_id, session_id)

    for event in events:
        print(f"Event: {event['type']} - {event.get('event_type', event.get('order_status', 'N/A'))}")

    print(f"\nTotal events generated: {len(events)}")
