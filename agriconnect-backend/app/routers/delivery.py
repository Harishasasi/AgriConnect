from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, text
from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime

from app.database import get_db
from app.dependencies import require_admin, require_customer
from app.models.order import Order, OrderStatus, PaymentStatus
from app.models.delivery import DeliveryAssignment, DeliveryStatus
from app.models.customer import Customer
from app.services.delivery_service import cluster_deliveries, nearest_neighbor_route

router = APIRouter(prefix="/delivery", tags=["Delivery"])

class OptimizeRequest(BaseModel):
    date: str
    area_filter: Optional[str] = None

class StatusUpdateRequest(BaseModel):
    status: str
    failure_reason: Optional[str] = None

class FailureReportRequest(BaseModel):
    failure_reason: str
    reattempt_date: Optional[str] = None

@router.post("/optimize")
async def optimize_delivery_routes(
    request: OptimizeRequest,
    current: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    # Fetch packed orders
    # Need date filter, using simplistic text matching for SQLite
    # In Postgres we'd do func.date(Order.created_at) == request.date
    stmt = select(Order, Customer).join(Customer, Customer.id == Order.customer_id).where(
        Order.status == OrderStatus.PACKED,
        Order.payment_status == PaymentStatus.SUCCESS
    )
    res = await db.execute(stmt)
    rows = res.all()
    
    orders = []
    for order, customer in rows:
        # SQLite string comparison for date prefix
        if str(order.created_at).startswith(request.date):
            if order.delivery_latitude and order.delivery_longitude:
                orders.append({
                    "order_id": str(order.id),
                    "customer_name": customer.name,
                    "address": order.delivery_address,
                    "lat": float(order.delivery_latitude),
                    "lng": float(order.delivery_longitude),
                    "order_obj": order
                })
                
    if not orders:
        return {"message": "No eligible orders found for routing", "clusters": []}
        
    clusters = cluster_deliveries(orders, radius_km=3.0)
    
    results = []
    for cluster in clusters:
        route = nearest_neighbor_route(cluster)
        
        # Calculate total km
        total_km = 0.0
        from app.services.delivery_service import haversine_km
        for i in range(len(route) - 1):
            total_km += haversine_km(route[i]["lat"], route[i]["lng"], route[i+1]["lat"], route[i+1]["lng"])
            
        cluster_id = str(uuid.uuid4())
        
        # We need to map order_id strings back to UUID for DB
        # The prompt says: Create DeliveryAssignment records per cluster (one assignment per order)
        for stop in route:
            assignment = DeliveryAssignment(
                order_id=uuid.UUID(stop["order_id"]),
                optimized_route={"cluster_id": cluster_id, "route": [{k: v for k, v in r.items() if k != "order_obj"} for r in route]},
                status=DeliveryStatus.ASSIGNED
            )
            db.add(assignment)
            
            # Update order status to out for delivery? Or keep it packed until partner is actually assigned?
            # Prompt says "creates delivery_assignment record". We leave order status alone until assigned/picked up.
        
        results.append({
            "cluster_id": cluster_id,
            "orders": [r["order_id"] for r in route],
            "optimized_route": [{k: v for k, v in r.items() if k != "order_obj"} for r in route],
            "total_km": round(total_km, 2)
        })
        
    await db.commit()
    return {"message": "Routes optimized successfully", "clusters": results}


@router.put("/{assignment_id}/status")
async def update_delivery_status(
    assignment_id: uuid.UUID,
    request: StatusUpdateRequest,
    current: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(DeliveryAssignment).where(DeliveryAssignment.id == assignment_id)
    assignment = (await db.execute(stmt)).scalars().first()
    
    if not assignment:
        raise HTTPException(404, "Assignment not found")
        
    if request.status == "failed" and not request.failure_reason:
        raise HTTPException(400, "failure_reason required for failed status")
        
    assignment.status = DeliveryStatus(request.status)
    if request.status == "delivered":
        assignment.delivered_at = datetime.utcnow()
    elif request.status == "failed":
        assignment.failure_reason = request.failure_reason
        
    # Update corresponding order
    order_stmt = select(Order).where(Order.id == assignment.order_id)
    order = (await db.execute(order_stmt)).scalars().first()
    
    if order:
        order_status_map = {
            "assigned": OrderStatus.PACKED,
            "picked_up": OrderStatus.OUT_FOR_DELIVERY,
            "out_for_delivery": OrderStatus.OUT_FOR_DELIVERY,
            "delivered": OrderStatus.DELIVERED,
            "failed": OrderStatus.PACKED # revert if failed? Or keep separate state
        }
        if request.status in order_status_map:
            order.status = order_status_map[request.status]
            
    await db.commit()
    
    # 5. Send notification to customer (in Phase 9)
    return {"message": "Status updated successfully", "assignment_id": assignment.id}


@router.get("/track/{order_id}")
async def track_order(
    order_id: uuid.UUID,
    current: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    user_id = current["user"].id
    
    order_stmt = select(Order).where(Order.id == order_id, Order.customer_id == user_id)
    order = (await db.execute(order_stmt)).scalars().first()
    if not order:
        raise HTTPException(404, "Order not found")
        
    assignment_stmt = select(DeliveryAssignment).where(DeliveryAssignment.order_id == order.id)
    assignment = (await db.execute(assignment_stmt)).scalars().first()
    
    return {
        "order": {
            "id": order.id,
            "status": order.status.value,
            "delivery_address": order.delivery_address
        },
        "delivery_assignment": {
            "id": assignment.id,
            "status": assignment.status.value,
            "partner_name": assignment.delivery_partner_name,
            "partner_phone": assignment.delivery_partner_phone,
            "vehicle_number": assignment.vehicle_number,
            "estimated_delivery_time": assignment.estimated_delivery_time
        } if assignment else None
    }


@router.get("/assignments")
async def list_assignments(
    date: Optional[str] = None,
    status: Optional[str] = None,
    current: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(DeliveryAssignment)
    if status:
        stmt = stmt.where(DeliveryAssignment.status == DeliveryStatus(status))
        
    res = await db.execute(stmt)
    assignments = res.scalars().all()
    
    # Filter by date in python since created_at is datetime
    if date:
        assignments = [a for a in assignments if str(a.created_at).startswith(date)]
        
    return assignments


@router.post("/{assignment_id}/report-failure")
async def report_failure(
    assignment_id: uuid.UUID,
    request: FailureReportRequest,
    current: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(DeliveryAssignment).where(DeliveryAssignment.id == assignment_id)
    assignment = (await db.execute(stmt)).scalars().first()
    if not assignment:
        raise HTTPException(404, "Assignment not found")
        
    assignment.status = DeliveryStatus.FAILED
    assignment.failure_reason = request.failure_reason
    
    await db.commit()
    return {"message": "Failure reported"}
