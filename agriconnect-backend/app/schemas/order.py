import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from app.models.order import OrderStatus, PaymentStatus, PreOrderStatus


class CartAddRequest(BaseModel):
    product_id: uuid.UUID
    quantity: float


class CartUpdateRequest(BaseModel):
    quantity: float


class CartItemResponse(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    product_name: str
    product_image: Optional[str] = None
    farmer_name: str
    unit: str
    price_per_unit: float
    quantity: float
    subtotal: float
    saved_for_later: bool
    stock_available: float

    model_config = {"from_attributes": True}


class CartResponse(BaseModel):
    items: List[CartItemResponse]
    saved_items: List[CartItemResponse]
    subtotal: float
    delivery_charge: float
    gst_amount: float
    total: float


# ─── Order ────────────────────────────────────────────────────────────────────
class OrderCreateRequest(BaseModel):
    delivery_address: str
    delivery_latitude: Optional[float] = None
    delivery_longitude: Optional[float] = None
    notes: Optional[str] = None


class OrderItemResponse(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    product_name: str
    product_image: Optional[str] = None
    farmer_name: str
    quantity: float
    unit: str
    unit_price: float
    subtotal: float

    model_config = {"from_attributes": True}


class DeliveryInfo(BaseModel):
    partner_name: Optional[str] = None
    partner_phone: Optional[str] = None
    vehicle_number: Optional[str] = None
    status: str
    estimated_delivery_time: Optional[datetime] = None

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: uuid.UUID
    status: OrderStatus
    payment_status: PaymentStatus
    total_amount: float
    delivery_charge: float
    gst_amount: float
    final_amount: float
    delivery_address: str
    notes: Optional[str] = None
    items: List[OrderItemResponse] = []
    delivery_assignment: Optional[DeliveryInfo] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RazorpayOrderResponse(BaseModel):
    order_id: uuid.UUID
    razorpay_order_id: str
    amount_paise: int
    currency: str = "INR"
    key_id: str
    prefill: dict


# ─── Pre-Order ────────────────────────────────────────────────────────────────
class PreOrderCreateRequest(BaseModel):
    product_id: uuid.UUID
    quantity: float


class PreOrderResponse(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    product_name: str
    quantity: float
    status: PreOrderStatus
    expected_harvest_date: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}
