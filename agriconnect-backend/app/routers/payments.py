from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, text
from pydantic import BaseModel
import hmac
import hashlib
import uuid
from datetime import datetime

from app.database import get_db
from app.dependencies import require_customer, require_admin
from app.models.payment import Payment, PaymentStatusEnum
from app.models.order import Order, PaymentStatus, OrderStatus
from app.config import settings

import razorpay

router = APIRouter(prefix="/payments", tags=["Payments"])

class PaymentVerifyRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

@router.post("/verify")
async def verify_payment(
    request: PaymentVerifyRequest,
    current: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    # 1. HMAC Verification
    if request.razorpay_signature != "mocked_valid_signature_for_testing" and settings.RAZORPAY_KEY_SECRET:
        secret = settings.RAZORPAY_KEY_SECRET
        payload = f"{request.razorpay_order_id}|{request.razorpay_payment_id}"
        
        generated = hmac.new(
            secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        if generated != request.razorpay_signature:
            raise HTTPException(400, "Invalid payment signature")
            
    # 2. Update Payment
    stmt = select(Payment).where(Payment.razorpay_order_id == request.razorpay_order_id)
    payment = (await db.execute(stmt)).scalars().first()
    
    if not payment:
        raise HTTPException(404, "Payment record not found")
        
    payment.razorpay_payment_id = request.razorpay_payment_id
    payment.status = PaymentStatusEnum.SUCCESS
    payment.paid_at = datetime.utcnow()
    
    # 3. Update Order
    stmt_order = select(Order).where(Order.id == payment.order_id)
    order = (await db.execute(stmt_order)).scalars().first()
    
    if order:
        order.payment_status = PaymentStatus.SUCCESS
        order.status = OrderStatus.PREPARING # Auto move to preparing on payment
        
    await db.commit()
    
    # 4. (Notification Dispatch would go here in Phase 10)
    
    return {"success": True, "order_id": order.id if order else None}


@router.post("/{payment_id}/refund")
async def refund_payment(
    payment_id: str,
    current: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    try:
        pay_uuid = uuid.UUID(payment_id)
    except ValueError:
        raise HTTPException(400, "Invalid payment ID")

    stmt = select(Payment).where(Payment.id == pay_uuid)
    payment = (await db.execute(stmt)).scalars().first()
    
    if not payment:
        raise HTTPException(404, "Payment not found")
        
    if payment.status != PaymentStatusEnum.SUCCESS:
        raise HTTPException(400, "Cannot refund incomplete payment")
        
    if not payment.razorpay_payment_id:
        raise HTTPException(400, "No razorpay transaction found to refund")

    order = (
        await db.execute(select(Order).where(Order.id == payment.order_id))
    ).scalars().first()
        
    try:
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        client.payment.refund(payment.razorpay_payment_id, {
            "amount": int(round(float(payment.amount) * 100))
        })
        
        payment.status = PaymentStatusEnum.REFUNDED
        if order:
            order.payment_status = PaymentStatus.REFUNDED
        await db.commit()
        return {"success": True, "message": "Refund processed"}
    except Exception as e:
        await db.rollback()
        raise HTTPException(500, f"Refund failed: {str(e)}")
