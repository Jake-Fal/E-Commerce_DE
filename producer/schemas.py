"""
Pydantic schemas for E-Commerce event types
Single source of truth for event structure
"""

from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, Field, validator
import uuid


# ===================================
# Enums for constrained values
# ===================================

class EventType(str, Enum):
    """User event types"""
    PAGE_VIEW = "page_view"
    PRODUCT_VIEW = "product_view"
    ADD_TO_CART = "add_to_cart"
    REMOVE_FROM_CART = "remove_from_cart"
    CHECKOUT_START = "checkout_start"


class OrderStatus(str, Enum):
    """Order status values"""
    CREATED = "created"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PaymentMethod(str, Enum):
    """Payment method types"""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    APPLE_PAY = "apple_pay"
    GOOGLE_PAY = "google_pay"


class PaymentStatus(str, Enum):
    """Payment status values"""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class RefundReason(str, Enum):
    """Refund reason categories"""
    CUSTOMER_REQUEST = "customer_request"
    DAMAGED_PRODUCT = "damaged_product"
    WRONG_ITEM = "wrong_item"
    CANCELLED_ORDER = "cancelled_order"
    FRAUD = "fraud"


class RefundStatus(str, Enum):
    """Refund status values"""
    PENDING = "pending"
    COMPLETED = "completed"
    REJECTED = "rejected"


class DeviceType(str, Enum):
    """Device types"""
    MOBILE = "mobile"
    TABLET = "tablet"
    DESKTOP = "desktop"


# ===================================
# Event Schemas
# ===================================

class UserEventSchema(BaseModel):
    """Schema for user activity events"""
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: int = Field(..., gt=0)
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: EventType
    product_id: Optional[int] = Field(None, gt=0)
    product_name: Optional[str] = None
    product_category: Optional[str] = None
    product_price: Optional[Decimal] = Field(None, ge=0)
    page_url: Optional[str] = None
    device_type: DeviceType
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ingestion_timestamp: datetime = Field(default_factory=datetime.utcnow)

    @validator('product_price', pre=True)
    def validate_product_price(cls, v):
        if v is not None:
            return round(float(v), 2)
        return v

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }


class OrderItem(BaseModel):
    """Order line item schema"""
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., gt=0)

    @validator('unit_price', pre=True)
    def validate_unit_price(cls, v):
        return round(float(v), 2)

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class OrderEventSchema(BaseModel):
    """Schema for order events"""
    order_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: int = Field(..., gt=0)
    order_status: OrderStatus
    total_amount: Decimal = Field(..., gt=0)
    discount_amount: Decimal = Field(default=0, ge=0)
    tax_amount: Decimal = Field(default=0, ge=0)
    shipping_state: str
    order_items: List[OrderItem]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ingestion_timestamp: datetime = Field(default_factory=datetime.utcnow)

    @validator('total_amount', 'discount_amount', 'tax_amount', pre=True)
    def validate_amounts(cls, v):
        return round(float(v), 2)

    @validator('order_items')
    def validate_order_items(cls, v):
        if not v:
            raise ValueError('Order must have at least one item')
        return v

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }


class PaymentEventSchema(BaseModel):
    """Schema for payment events"""
    payment_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str
    user_id: int = Field(..., gt=0)
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(default="USD")
    transaction_id: Optional[str] = None
    failure_reason: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ingestion_timestamp: datetime = Field(default_factory=datetime.utcnow)

    @validator('amount', pre=True)
    def validate_amount(cls, v):
        return round(float(v), 2)

    @validator('failure_reason', always=True)
    def validate_failure_reason(cls, v, values):
        if values.get('payment_status') == PaymentStatus.FAILED and not v:
            return 'Unknown payment failure'
        return v

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }


class RefundEventSchema(BaseModel):
    """Schema for refund events"""
    refund_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str
    payment_id: str
    user_id: int = Field(..., gt=0)
    refund_amount: Decimal = Field(..., gt=0)
    refund_reason: RefundReason
    refund_status: RefundStatus
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ingestion_timestamp: datetime = Field(default_factory=datetime.utcnow)

    @validator('refund_amount', pre=True)
    def validate_refund_amount(cls, v):
        return round(float(v), 2)

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }
