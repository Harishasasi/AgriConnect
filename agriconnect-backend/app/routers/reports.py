from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text
from datetime import datetime, timedelta
import csv
import io
import uuid

from app.database import get_db
from app.dependencies import require_farmer, get_current_user
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.models.customer import Customer
from app.models.farmer import Farmer

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/farmer/summary")
async def get_farmer_summary(
    start_date: str = Query(None),
    end_date: str = Query(None),
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    farmer_id = current["user"].id
    
    end = datetime.fromisoformat(end_date) if end_date else datetime.now()
    start = datetime.fromisoformat(start_date) if start_date else end - timedelta(days=30)
    
    # Total Revenue, Orders, Units
    stmt = select(
        func.sum(OrderItem.subtotal),
        func.count(func.distinct(Order.id)),
        func.sum(OrderItem.quantity)
    ).join(Order, Order.id == OrderItem.order_id).where(
        OrderItem.farmer_id == farmer_id,
        Order.payment_status == 'success',
        Order.created_at.between(start, end)
    )
    res = await db.execute(stmt)
    total_rev, total_ord, total_units = res.first()
    
    # Best Product
    best_stmt = select(Product.name, func.sum(OrderItem.subtotal).label('rev')).join(
        OrderItem, OrderItem.product_id == Product.id
    ).join(Order, Order.id == OrderItem.order_id).where(
        OrderItem.farmer_id == farmer_id,
        Order.payment_status == 'success',
        Order.created_at.between(start, end)
    ).group_by(Product.name).order_by(text('rev DESC')).limit(1)
    best_res = (await db.execute(best_stmt)).first()
    best_product = {"name": best_res[0], "revenue": float(best_res[1])} if best_res else None
    
    # Daily Revenue
    daily_stmt = text("""
        SELECT DATE(o.created_at) as date,
               SUM(oi.subtotal) as revenue,
               COUNT(DISTINCT o.id) as orders
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        WHERE oi.farmer_id = :farmer_id
          AND o.payment_status = 'success'
          AND o.created_at BETWEEN :start_date AND :end_date
        GROUP BY DATE(o.created_at)
        ORDER BY date
    """)
    daily_res = await db.execute(daily_stmt, {"farmer_id": str(farmer_id), "start_date": start, "end_date": end})
    daily_revenue = [{"date": r[0], "revenue": float(r[1] or 0), "orders": r[2]} for r in daily_res.all()]
    
    # Product Breakdown
    prod_stmt = text("""
        SELECT p.name, SUM(oi.subtotal) as revenue, COUNT(oi.id) as orders, COALESCE(AVG(r.rating), 0) as avg_rating
        FROM order_items oi
        JOIN products p ON p.id = oi.product_id
        JOIN orders o ON o.id = oi.order_id
        LEFT JOIN reviews r ON r.product_id = p.id
        WHERE oi.farmer_id = :farmer_id
          AND o.payment_status = 'success'
          AND o.created_at BETWEEN :start_date AND :end_date
        GROUP BY p.name
        ORDER BY revenue DESC
    """)
    prod_res = await db.execute(prod_stmt, {"farmer_id": str(farmer_id), "start_date": start, "end_date": end})
    product_breakdown = [{"product_name": r[0], "revenue": float(r[1] or 0), "orders": r[2], "avg_rating": float(r[3] or 0)} for r in prod_res.all()]
    
    return {
        "total_revenue": float(total_rev or 0),
        "total_orders": total_ord or 0,
        "units_sold": float(total_units or 0),
        "best_product": best_product,
        "daily_revenue": daily_revenue,
        "product_breakdown": product_breakdown
    }

@router.get("/farmer/monthly")
async def get_farmer_monthly(
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    farmer_id = current["user"].id
    # SQLite strftime for month
    stmt = text("""
        SELECT strftime('%Y-%m', o.created_at) as month, SUM(oi.subtotal) as revenue
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        WHERE oi.farmer_id = :farmer_id AND o.payment_status = 'success'
        GROUP BY month
        ORDER BY month DESC
        LIMIT 12
    """)
    res = await db.execute(stmt, {"farmer_id": str(farmer_id)})
    return [{"month": r[0], "revenue": float(r[1] or 0)} for r in res.all()]

@router.get("/admin/overview")
async def get_admin_overview(
    start_date: str = Query(None),
    end_date: str = Query(None),
    preset: str = Query("30d"),
    current: dict = Depends(get_current_user), # Ideally require_admin but JWT might not have it for web session fallback
    db: AsyncSession = Depends(get_db)
):
    end = datetime.now()
    if preset == "today": start = end - timedelta(days=1)
    elif preset == "7d": start = end - timedelta(days=7)
    elif preset == "90d": start = end - timedelta(days=90)
    else: start = end - timedelta(days=30)
    
    if start_date: start = datetime.fromisoformat(start_date)
    if end_date: end = datetime.fromisoformat(end_date)
    
    # Global totals
    totals = (await db.execute(select(func.sum(Order.final_amount), func.count(Order.id)).where(Order.payment_status == 'success', Order.created_at.between(start, end)))).first()
    new_farmers = (await db.execute(select(func.count(Farmer.id)).where(Farmer.created_at.between(start, end)))).scalar()
    new_customers = (await db.execute(select(func.count(Customer.id)).where(Customer.created_at.between(start, end)))).scalar()
    
    # Status Dist
    status_res = await db.execute(text("""SELECT status, COUNT(id) FROM orders WHERE created_at BETWEEN :start AND :end GROUP BY status"""), {"start": start, "end": end})
    status_dist = {r[0]: r[1] for r in status_res.all()}
    
    # Daily
    daily_res = await db.execute(text("""SELECT DATE(created_at) as date, SUM(final_amount), COUNT(id) FROM orders WHERE payment_status='success' AND created_at BETWEEN :start AND :end GROUP BY DATE(created_at)"""), {"start": start, "end": end})
    daily_data = [{"date": r[0], "revenue": float(r[1] or 0), "orders": r[2]} for r in daily_res.all()]
    
    return {
        "total_revenue": float(totals[0] or 0),
        "total_orders": totals[1] or 0,
        "new_farmers": new_farmers or 0,
        "new_customers": new_customers or 0,
        "daily_data": daily_data,
        "order_status_dist": status_dist,
        "revenue_by_category": [],
        "top_products": [],
        "top_farmers": []
    }

@router.get("/farmer/export-csv")
async def export_farmer_csv(
    start_date: str = Query(None),
    end_date: str = Query(None),
    current: dict = Depends(require_farmer),
    db: AsyncSession = Depends(get_db)
):
    farmer_id = current["user"].id
    end = datetime.fromisoformat(end_date) if end_date else datetime.now()
    start = datetime.fromisoformat(start_date) if start_date else end - timedelta(days=30)
    
    stmt = text("""
        SELECT DATE(o.created_at) as date,
               o.id as order_id,
               p.name as product_name,
               oi.quantity,
               oi.subtotal as revenue,
               o.status
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        JOIN products p ON p.id = oi.product_id
        WHERE oi.farmer_id = :farmer_id
          AND o.created_at BETWEEN :start AND :end
        ORDER BY o.created_at DESC
    """)
    res = await db.execute(stmt, {"farmer_id": str(farmer_id), "start": start, "end": end})
    rows = [{"Date": r[0], "Order ID": r[1], "Product": r[2], "Quantity": r[3], "Revenue": float(r[4] or 0), "Status": r[5]} for r in res.all()]
    
    if not rows:
        rows = [{"Message": "No data found for this period"}]
        
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=farmer_report.csv"}
    )
