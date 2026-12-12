from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text, update, or_, case
from sqlalchemy.orm import selectinload
from datetime import datetime, date, timedelta
import uuid

from app.database import get_db
from app.dependencies import require_farmer
from app.models.farmer import Farmer
from app.models.product import Product
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.schemas.product import ProductResponse, ProductListResponse
from app.schemas.farmer import (
    FarmerProfileUpdate, DashboardStatsResponse, 
    EarningsDailyResponse, DailyEarningItem,
    EarningsMonthlyResponse, MonthlyEarningItem,
    FarmerOrderUpdateStatus
)
from app.utils.cloudinary import upload_image

router = APIRouter(prefix="/farmers", tags=["Farmers"])

@router.get("/profile")
async def get_profile(current: dict = Depends(require_farmer)):
    user = current["user"]
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "mobile": user.mobile,
        "farm_name": user.farm_name,
        "village": user.village,
        "district": user.district,
        "state": user.state,
        "profile_image": user.profile_image,
        "is_approved": user.is_approved
    }

@router.put("/profile")
async def update_profile(
    request: FarmerProfileUpdate,
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    if request.name: user.name = request.name
    if request.farm_name: user.farm_name = request.farm_name
    if request.farm_address: user.farm_address = request.farm_address
    if request.village: user.village = request.village
    if request.district: user.district = request.district
    if request.state: user.state = request.state
    if request.pincode: user.pincode = request.pincode
    if request.bank_account: user.bank_account = request.bank_account
    if request.ifsc_code: user.ifsc_code = request.ifsc_code
    if request.upi_id: user.upi_id = request.upi_id
    if request.profile_image: user.profile_image = request.profile_image
    
    await db.commit()
    return user

@router.post("/products", status_code=201, response_model=ProductResponse)
async def create_product(
    name: str = Form(...),
    category_id: int = Form(...),
    is_organic: bool = Form(False),
    quantity: float = Form(...),
    unit: str = Form(...),
    price_per_unit: float = Form(...),
    stock_available: float = Form(...),
    harvest_date: date = Form(None),
    expiry_date: date = Form(None),
    description: str = Form(None),
    delivery_radius_km: int = Form(20),
    latitude: float = Form(None),
    longitude: float = Form(None),
    file: UploadFile = File(None),
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    image_url = None
    if file:
        image_url = await upload_image(file, folder="agriconnect/products")
        
    new_product = Product(
        name=name,
        category_id=category_id,
        farmer_id=user.id,
        is_organic=is_organic,
        quantity=quantity,
        unit=unit,
        price_per_unit=price_per_unit,
        stock_available=stock_available,
        harvest_date=harvest_date,
        expiry_date=expiry_date,
        description=description,
        delivery_radius_km=delivery_radius_km,
        latitude=latitude,
        longitude=longitude,
        image_url=image_url,
        is_active=True,
        is_approved=True  # auto-approve for now
    )
    db.add(new_product)
    await db.commit()

    # Re-fetch with joins so Pydantic can serialize category + farmer
    result = await db.execute(
        select(Product)
        .options(selectinload(Product.category), selectinload(Product.farmer))
        .where(Product.id == new_product.id)
    )
    product = result.scalar_one()
    return product

@router.get("/products", response_model=ProductListResponse)
async def list_products(
    status: str = "all",  # active | inactive | all
    page: int = 1,
    page_size: int = 20,
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    stmt = select(Product).where(Product.farmer_id == user.id)

    if status == "active":
        stmt = stmt.where(Product.is_active == True)
    elif status == "inactive":
        stmt = stmt.where(Product.is_active == False)

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    # Fetch with eager loads so Pydantic can serialize category + farmer
    stmt = (
        stmt
        .options(selectinload(Product.category), selectinload(Product.farmer))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .order_by(Product.created_at.desc())
    )
    result = await db.execute(stmt)
    items = result.scalars().all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }

@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: uuid.UUID,
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    result = await db.execute(
        select(Product)
        .options(selectinload(Product.category), selectinload(Product.farmer))
        .where(Product.id == product_id, Product.farmer_id == user.id)
    )
    product = result.scalars().first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: uuid.UUID,
    name: str = Form(None),
    category_id: int = Form(None),
    is_organic: bool = Form(None),
    quantity: float = Form(None),
    unit: str = Form(None),
    price_per_unit: float = Form(None),
    stock_available: float = Form(None),
    harvest_date: date = Form(None),
    expiry_date: date = Form(None),
    description: str = Form(None),
    delivery_radius_km: int = Form(None),
    is_active: bool = Form(None),
    file: UploadFile = File(None),
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.farmer_id == user.id)
    )
    product = result.scalars().first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if file:
        product.image_url = await upload_image(file, folder="agriconnect/products")

    if name is not None: product.name = name
    if category_id is not None: product.category_id = category_id
    if is_organic is not None: product.is_organic = is_organic
    if quantity is not None: product.quantity = quantity
    if unit is not None: product.unit = unit
    if price_per_unit is not None: product.price_per_unit = price_per_unit
    if stock_available is not None: product.stock_available = stock_available
    if harvest_date is not None: product.harvest_date = harvest_date
    if expiry_date is not None: product.expiry_date = expiry_date
    if description is not None: product.description = description
    if delivery_radius_km is not None: product.delivery_radius_km = delivery_radius_km
    if is_active is not None: product.is_active = is_active

    await db.commit()

    # Re-fetch with joins so Pydantic can serialize category + farmer
    refetched = await db.execute(
        select(Product)
        .options(selectinload(Product.category), selectinload(Product.farmer))
        .where(Product.id == product_id)
    )
    return refetched.scalar_one()

@router.delete("/products/{product_id}")
async def delete_product(
    product_id: uuid.UUID,
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    stmt = select(Product).where(Product.id == product_id, Product.farmer_id == user.id)
    result = await db.execute(stmt)
    product = result.scalars().first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.is_active = False  # Soft delete
    await db.commit()
    return {"message": "Product deleted successfully"}


@router.get("/orders")
async def list_orders(
    status: str = "all",
    page: int = 1,
    page_size: int = 20,
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    # We query order_items specifically for this farmer, joined with orders for order status and Product for name
    stmt = select(OrderItem, Order, Product).join(Order, Order.id == OrderItem.order_id).join(Product, Product.id == OrderItem.product_id).where(OrderItem.farmer_id == user.id)
    
    if status != "all":
        stmt = stmt.where(Order.status == status)
        
    # Limit logic here would technically paginate order items, not orders. 
    # For simplicity, returning a joined result mapped appropriately.
    stmt = stmt.offset((page - 1) * page_size).limit(page_size).order_by(Order.created_at.desc())
    result = await db.execute(stmt)
    
    items = []
    for oi, o, p in result.all():
        items.append({
            "order_item_id": oi.id,
            "order_id": o.id,
            "product_name": p.name,
            "quantity": oi.quantity,
            "unit": p.unit,
            "subtotal": oi.subtotal,
            "status": o.status,
            "date": o.created_at
        })
        
    return items

@router.put("/orders/{order_item_id}/status")
async def update_order_status(
    order_item_id: uuid.UUID,
    request: FarmerOrderUpdateStatus,
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    # Find the order item
    stmt = select(OrderItem).where(OrderItem.id == order_item_id, OrderItem.farmer_id == user.id)
    result = await db.execute(stmt)
    oi = result.scalars().first()
    if not oi:
        raise HTTPException(404, "Order item not found")
        
    # Technically status is on Order right now, not OrderItem. 
    # We'll update the whole Order status for simplicity, or we should have an OrderItem status.
    # The models have status on Order. Let's update Order status.
    stmt_order = select(Order).where(Order.id == oi.order_id)
    res_order = await db.execute(stmt_order)
    order_obj = res_order.scalars().first()
    
    if request.status not in [OrderStatus.PREPARING, OrderStatus.PACKED]:
        raise HTTPException(400, "Farmer can only set status to preparing or packed")
        
    order_obj.status = request.status
    await db.commit()
    
    return {"message": f"Status updated to {request.status}"}

@router.get("/dashboard", response_model=DashboardStatsResponse)
async def get_dashboard(
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    # Aggregation SQL using SQLite compatible syntax
    
    # SQLite doesn't natively support FILTER (WHERE ...). We use SUM(CASE WHEN ... THEN 1 ELSE 0 END)
    
    sql = text("""
        SELECT
            (SELECT COUNT(*) FROM products WHERE farmer_id = :id AND is_active = 1) as total_products,
            SUM(CASE WHEN o.status IN ('placed', 'preparing', 'packed') THEN 1 ELSE 0 END) as active_orders,
            SUM(CASE WHEN o.status = 'placed' THEN 1 ELSE 0 END) as pending_orders,
            COALESCE(SUM(CASE WHEN DATE(o.created_at) = DATE('now') AND o.payment_status = 'success' THEN oi.subtotal ELSE 0 END), 0) as today_earnings,
            COALESCE(SUM(CASE WHEN strftime('%Y-%m', o.created_at) = strftime('%Y-%m', 'now') AND o.payment_status = 'success' THEN oi.subtotal ELSE 0 END), 0) as monthly_earnings
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        WHERE oi.farmer_id = :id
    """)
    
    result = await db.execute(sql, {"id": user.id.hex})
    row = result.fetchone()
    
    return DashboardStatsResponse(
        total_products=row[0] or 0 if row else 0,
        active_orders=row[1] or 0 if row else 0,
        pending_orders=row[2] or 0 if row else 0,
        today_earnings=row[3] or 0.0 if row else 0.0,
        monthly_earnings=row[4] or 0.0 if row else 0.0
    )

@router.get("/earnings/daily", response_model=EarningsDailyResponse)
async def daily_earnings(
    days: int = 7,
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    
    # SQLite grouping by Date
    sql = text("""
        SELECT DATE(o.created_at) as d, SUM(oi.subtotal) as amt
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        WHERE oi.farmer_id = :id AND o.payment_status = 'success'
          AND DATE(o.created_at) >= DATE('now', :modifier)
        GROUP BY DATE(o.created_at)
        ORDER BY d ASC
    """)
    modifier = f"-{days} days"
    result = await db.execute(sql, {"id": user.id.hex, "modifier": modifier})
    
    earnings = []
    total = 0.0
    
    for row in result.all():
        amt = row[1] or 0.0
        earnings.append(DailyEarningItem(
            date=datetime.strptime(row[0], "%Y-%m-%d").date(),
            amount=amt
        ))
        total += amt
        
    return EarningsDailyResponse(days=days, earnings=earnings, total=total)

@router.get("/earnings/monthly", response_model=EarningsMonthlyResponse)
async def monthly_earnings(
    months: int = 12,
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    user = current["user"]
    
    # SQLite grouping by Month
    sql = text("""
        SELECT strftime('%Y-%m-01', o.created_at) as m, SUM(oi.subtotal) as amt
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        WHERE oi.farmer_id = :id AND o.payment_status = 'success'
          AND o.created_at >= date('now', :modifier)
        GROUP BY strftime('%Y-%m', o.created_at)
        ORDER BY m ASC
    """)
    modifier = f"-{months} months"
    result = await db.execute(sql, {"id": user.id.hex, "modifier": modifier})
    
    earnings = []
    total = 0.0
    for row in result.all():
        amt = row[1] or 0.0
        earnings.append(MonthlyEarningItem(
            month=datetime.strptime(row[0], "%Y-%m-%d").date(),
            amount=amt
        ))
        total += amt
        
    return EarningsMonthlyResponse(months=months, earnings=earnings, total=total)
