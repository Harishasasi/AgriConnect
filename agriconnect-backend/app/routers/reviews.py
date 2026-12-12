from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel, Field
import uuid

from app.database import get_db
from app.dependencies import require_customer
from app.models.review import Review
from app.models.order import Order, OrderStatus, OrderItem
from app.models.customer import Customer

router = APIRouter(prefix="/reviews", tags=["Reviews"])

class ReviewCreateRequest(BaseModel):
    product_id: str
    farmer_id: str
    order_id: str
    rating: int = Field(..., ge=1, le=5)
    review_text: str

@router.post("")
async def create_review(
    request: ReviewCreateRequest,
    current: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    user_id = current["user"].id
    
    # 1. Verify order belongs to customer + status == 'delivered'
    order_stmt = select(Order).where(Order.id == uuid.UUID(request.order_id), Order.customer_id == user_id)
    order = (await db.execute(order_stmt)).scalars().first()
    if not order:
        raise HTTPException(404, "Order not found")
    if order.status != OrderStatus.DELIVERED:
        raise HTTPException(400, "You can only review delivered orders")
        
    # 2. Verify product_id is in order items
    items_stmt = select(OrderItem).where(OrderItem.order_id == order.id, OrderItem.product_id == uuid.UUID(request.product_id))
    item = (await db.execute(items_stmt)).scalars().first()
    if not item:
        raise HTTPException(400, "Product not found in this order")
        
    # 3. Check no existing review
    existing_stmt = select(Review).where(Review.order_id == order.id, Review.product_id == uuid.UUID(request.product_id))
    existing = (await db.execute(existing_stmt)).scalars().first()
    if existing:
        raise HTTPException(400, "You have already reviewed this product for this order")
        
    review = Review(
        product_id=uuid.UUID(request.product_id),
        farmer_id=uuid.UUID(request.farmer_id),
        customer_id=user_id,
        order_id=order.id,
        rating=request.rating,
        review_text=request.review_text
    )
    db.add(review)
    await db.commit()
    
    return {"message": "Review submitted successfully"}

@router.get("/product/{product_id}")
async def get_product_reviews(
    product_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db)
):
    # Fetch reviews
    stmt = select(Review, Customer).join(Customer, Customer.id == Review.customer_id).where(Review.product_id == product_id).order_by(Review.created_at.desc())
    res = (await db.execute(stmt)).all()
    
    total_reviews = len(res)
    if total_reviews == 0:
        return {
            "avg_rating": 0.0,
            "total_reviews": 0,
            "distribution": {5: 0, 4: 0, 3: 0, 2: 0, 1: 0},
            "reviews": []
        }
        
    avg_rating = sum(r[0].rating for r in res) / total_reviews
    
    dist = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    for r, c in res:
        dist[r.rating] += 1
        
    paginated = res[(page-1)*page_size : page*page_size]
    
    return {
        "avg_rating": round(avg_rating, 1),
        "total_reviews": total_reviews,
        "distribution": dist,
        "reviews": [{
            "id": r.id,
            "customer_name": c.name.split(" ")[0] if c.name else "Anonymous",
            "rating": r.rating,
            "text": r.review_text,
            "date": r.created_at.strftime("%d %b %Y")
        } for r, c in paginated]
    }

@router.get("/farmer/{farmer_id}")
async def get_farmer_reviews(
    farmer_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(func.avg(Review.rating), func.count(Review.id)).where(Review.farmer_id == farmer_id)
    avg, count = (await db.execute(stmt)).first()
    
    return {
        "avg_rating": round(avg or 0.0, 1),
        "total_reviews": count or 0
    }
