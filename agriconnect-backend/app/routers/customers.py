from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
from typing import Optional, List

from app.database import get_db
from app.models.customer import Customer
from app.models.product import Product
from app.models.order import PreOrder, PreOrderStatus
from app.schemas.order import PreOrderCreateRequest, PreOrderResponse
from app.dependencies import require_customer

router = APIRouter(prefix="/customers", tags=["Customers"])

from app.schemas.customer import CustomerProfileUpdate

@router.get("/profile")
async def get_profile(current: dict = Depends(require_customer)):
    user = current["user"]
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "mobile": user.phone,  # Customer uses phone, but Android expects 'mobile'
        "address": user.address,
        "pincode": user.pincode,
        "latitude": user.latitude,
        "longitude": user.longitude,
        "profile_image": getattr(user, 'profile_image', None)
    }

@router.put("/profile")
async def update_profile(
    request: CustomerProfileUpdate,
    current: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    if request.name is not None: user.name = request.name
    if request.address is not None: user.address = request.address
    if request.pincode is not None: user.pincode = request.pincode
    if request.latitude is not None: user.latitude = request.latitude
    if request.longitude is not None: user.longitude = request.longitude
    if request.profile_image is not None: user.profile_image = request.profile_image
    
    await db.commit()
    
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "mobile": user.phone,
        "address": user.address,
        "pincode": user.pincode,
        "latitude": user.latitude,
        "longitude": user.longitude,
        "profile_image": getattr(user, 'profile_image', None)
    }

@router.post("/pre-orders", status_code=201, response_model=PreOrderResponse)
async def create_pre_order(
    request: PreOrderCreateRequest,
    current: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    
    # Check if product exists
    stmt = select(Product).where(Product.id == request.product_id)
    res = await db.execute(stmt)
    product = res.scalars().first()
    
    if not product:
        raise HTTPException(404, "Product not found")
        
    pre_order = PreOrder(
        customer_id=user.id,
        product_id=product.id,
        quantity=request.quantity,
        status=PreOrderStatus.PENDING,
        expected_harvest_date=product.harvest_date
    )
    
    db.add(pre_order)
    await db.commit()
    await db.refresh(pre_order)
    
    return PreOrderResponse(
        id=pre_order.id,
        product_id=pre_order.product_id,
        product_name=product.name,
        quantity=pre_order.quantity,
        status=pre_order.status,
        expected_harvest_date=pre_order.expected_harvest_date,
        created_at=pre_order.created_at
    )

@router.get("/pre-orders", response_model=List[PreOrderResponse])
async def list_pre_orders(
    current: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    
    # We join with products to get product_name
    stmt = select(PreOrder, Product).join(Product, Product.id == PreOrder.product_id).where(PreOrder.customer_id == user.id)
    res = await db.execute(stmt)
    
    items = []
    for po, p in res.all():
        items.append(PreOrderResponse(
            id=po.id,
            product_id=po.product_id,
            product_name=p.name,
            quantity=po.quantity,
            status=po.status,
            expected_harvest_date=po.expected_harvest_date,
            created_at=po.created_at
        ))
        
    return items
