from fastapi import APIRouter, Depends, Request, Form, Response, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, delete, cast, String
from sqlalchemy.orm import selectinload
from urllib.parse import quote_plus
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Optional, Tuple
import csv
import hashlib
import hmac
import io
import razorpay
import secrets
import uuid

from app.config import settings
from app.database import get_db
from app.models.farmer import Farmer
from app.models.customer import Customer
from app.models.order import Cart, Order, OrderItem, OrderStatus, PaymentStatus, PreOrder
from app.models.product import Product, Category
from app.models.payment import Payment, PaymentMethod, PaymentStatusEnum
from app.models.review import Review
from app.models.delivery import DeliveryAssignment, DeliveryStatus
from app.models.notification import Admin
from app.utils.cache import cache_get, cache_set
from app.utils.security import create_access_token, decode_token, verify_password

router = APIRouter(prefix="/admin", tags=["Admin Web"])
templates = Jinja2Templates(directory="templates")

ADMIN_SESSION_COOKIE = "admin_session"
ADMIN_COOKIE_PATH = "/api/v1/admin"
ADMIN_LOGIN_URL = "/api/v1/admin/login"
ADMIN_SESSION_TTL_SECONDS = 8 * 3600


class AdminAuthRedirect(Exception):
    """Raised when an unauthenticated browser request hits an Admin Web route."""

    def __init__(self, url: str = ADMIN_LOGIN_URL):
        self.url = url


def _is_secure_cookie() -> bool:
    return settings.APP_ENV == "production"


def _generate_csrf_token(jti: str) -> str:
    """Derive a session-bound CSRF token from the session jti using SECRET_KEY."""
    return hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        f"admin-csrf:{jti}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def _template_response(
    request: Request,
    template_name: str,
    context: dict,
    status_code: int = 200,
) -> HTMLResponse:
    return templates.TemplateResponse(
        template_name,
        {
            "request": request,
            "csrf_token": getattr(request.state, "admin_csrf_token", ""),
            **context,
        },
        status_code=status_code,
    )


def _farmer_status(farmer: Farmer) -> str:
    """Derive template verification_status from Farmer boolean flags."""
    if farmer.is_approved:
        return "approved"
    if not farmer.is_active:
        return "rejected"
    return "pending"


def _mask_aadhaar(aadhaar: Optional[str]) -> str:
    """Mask Aadhaar numbers so only the last 4 digits are visible in the Admin UI."""
    if not aadhaar:
        return "-"
    cleaned = aadhaar.replace(" ", "").replace("-", "")
    if len(cleaned) <= 4:
        return "*" * len(cleaned)
    if len(cleaned) == 12:
        return f"XXXX-XXXX-{cleaned[-4:]}"
    return ("*" * (len(cleaned) - 4)) + cleaned[-4:]


def _verify_admin_csrf(request: Request, csrf_token: Optional[str]) -> None:
    expected_csrf = getattr(request.state, "admin_csrf_token", "")
    if not csrf_token or not expected_csrf or not hmac.compare_digest(csrf_token, expected_csrf):
        raise HTTPException(status_code=403, detail="Invalid or missing CSRF token")


# Admin Cookie Dependency
async def get_admin_session(request: Request, db: AsyncSession) -> Optional[Tuple[Admin, dict]]:
    admin_token = request.cookies.get(ADMIN_SESSION_COOKIE)
    if not admin_token:
        return None
    try:
        payload = decode_token(admin_token)
    except HTTPException:
        return None

    if payload.get("role") != "admin" or payload.get("type") != "admin_web":
        return None

    jti = payload.get("jti")
    sub = payload.get("sub")
    if not jti or not sub:
        return None

    if await cache_get(f"admin_revoked:{jti}"):
        return None

    try:
        admin_uuid = uuid.UUID(str(sub))
    except (ValueError, AttributeError):
        return None

    admin = (await db.execute(select(Admin).where(Admin.id == admin_uuid))).scalars().first()
    if not admin:
        return None
    return admin, payload


async def get_admin_user(request: Request, db: AsyncSession) -> Optional[Admin]:
    session = await get_admin_session(request, db)
    return session[0] if session else None


async def require_admin_web(request: Request, db: AsyncSession) -> Admin:
    session = await get_admin_session(request, db)
    if not session:
        raise AdminAuthRedirect()
    admin, payload = session
    request.state.admin_csrf_token = _generate_csrf_token(payload["jti"])
    return admin


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login")
async def login_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    admin = (await db.execute(select(Admin).where(Admin.email == email))).scalars().first()
    if admin and verify_password(password, admin.password_hash):
        session_token = create_access_token(
            data={
                "sub": str(admin.id),
                "role": "admin",
                "type": "admin_web",
                "jti": secrets.token_urlsafe(16),
            },
            expires_delta=timedelta(seconds=ADMIN_SESSION_TTL_SECONDS),
        )
        response = RedirectResponse(url="/api/v1/admin/", status_code=303)
        response.set_cookie(
            key=ADMIN_SESSION_COOKIE,
            value=session_token,
            httponly=True,
            secure=_is_secure_cookie(),
            samesite="lax",
            max_age=ADMIN_SESSION_TTL_SECONDS,
            path=ADMIN_COOKIE_PATH,
        )
        return response
    return templates.TemplateResponse(
        "login.html",
        {"request": request, "error": "Invalid credentials"},
        status_code=401,
    )


@router.post("/logout")
async def logout(
    request: Request,
    csrf_token: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
):
    session = await get_admin_session(request, db)
    if not session:
        return RedirectResponse(url=ADMIN_LOGIN_URL, status_code=303)

    _, payload = session
    expected_csrf = _generate_csrf_token(payload["jti"])
    if not csrf_token or not hmac.compare_digest(csrf_token, expected_csrf):
        raise HTTPException(status_code=403, detail="Invalid or missing CSRF token")

    await cache_set(f"admin_revoked:{payload['jti']}", "1", ttl=ADMIN_SESSION_TTL_SECONDS)

    response = RedirectResponse(url=ADMIN_LOGIN_URL, status_code=303)
    response.delete_cookie(
        key=ADMIN_SESSION_COOKIE,
        path=ADMIN_COOKIE_PATH,
        httponly=True,
        secure=_is_secure_cookie(),
        samesite="lax",
    )
    return response


@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: AsyncSession = Depends(get_db)):
    await require_admin_web(request, db)

    # KPIs
    active_farmers = (
        await db.execute(select(func.count(Farmer.id)).where(Farmer.is_approved == True))
    ).scalar() or 0
    total_customers = (await db.execute(select(func.count(Customer.id)))).scalar() or 0
    pending_farmers = (
        await db.execute(
            select(func.count(Farmer.id)).where(
                Farmer.is_approved == False,
                Farmer.is_active == True,
            )
        )
    ).scalar() or 0

    all_orders = (await db.execute(select(Order).order_by(Order.created_at.asc()))).scalars().all()
    now_utc = datetime.now(timezone.utc)
    today = now_utc.date()
    cutoff_30d = today - timedelta(days=30)

    today_orders = sum(1 for o in all_orders if o.created_at and o.created_at.date() == today)
    monthly_revenue = sum(
        float(o.final_amount)
        for o in all_orders
        if o.created_at and o.created_at.date() >= cutoff_30d
    )

    # Recent Orders
    recent_orders_stmt = (
        select(Order, Customer)
        .join(Customer, Customer.id == Order.customer_id)
        .order_by(Order.created_at.desc())
        .limit(10)
    )
    recent_orders_res = await db.execute(recent_orders_stmt)
    recent_orders = [
        {
            "id": str(order.id),
            "customer_name": customer.name,
            "final_amount": float(order.final_amount),
            "status": order.status.value,
            "created_at": order.created_at.strftime("%Y-%m-%d %H:%M"),
        }
        for order, customer in recent_orders_res.all()
    ]

    stats = {
        "active_farmers": active_farmers,
        "total_customers": total_customers,
        "today_orders": today_orders,
        "monthly_revenue": round(float(monthly_revenue), 2),
        "pending_farmers": pending_farmers,
    }

    # Charts data computed from database orders
    daily_totals = defaultdict(float)
    status_counts = {
        OrderStatus.PLACED: 0,
        OrderStatus.PREPARING: 0,
        OrderStatus.PACKED: 0,
        OrderStatus.OUT_FOR_DELIVERY: 0,
        OrderStatus.DELIVERED: 0,
    }
    for o in all_orders:
        if o.created_at and o.created_at.date() >= cutoff_30d:
            daily_totals[o.created_at.strftime("%Y-%m-%d")] += float(o.final_amount)
        if o.status in status_counts:
            status_counts[o.status] += 1

    if daily_totals:
        chart_labels = sorted(daily_totals.keys())
        chart_revenue = [round(daily_totals[d], 2) for d in chart_labels]
    else:
        chart_labels = ["No orders (30d)"]
        chart_revenue = [0]

    donut_labels = ["Placed", "Preparing", "Packed", "Out for Delivery", "Delivered"]
    donut_data = [
        status_counts[OrderStatus.PLACED],
        status_counts[OrderStatus.PREPARING],
        status_counts[OrderStatus.PACKED],
        status_counts[OrderStatus.OUT_FOR_DELIVERY],
        status_counts[OrderStatus.DELIVERED],
    ]

    return _template_response(
        request,
        "dashboard.html",
        {
            "active_page": "dashboard",
            "stats": stats,
            "recent_orders": recent_orders,
            "chart_labels": chart_labels,
            "chart_revenue": chart_revenue,
            "donut_labels": donut_labels,
            "donut_data": donut_data,
        },
    )


@router.get("/farmers", response_class=HTMLResponse)
async def list_farmers(request: Request, status: str = None, db: AsyncSession = Depends(get_db)):
    await require_admin_web(request, db)
    stmt = select(Farmer)
    if status == "approved":
        stmt = stmt.where(Farmer.is_approved == True)
    elif status == "pending":
        stmt = stmt.where(Farmer.is_approved == False, Farmer.is_active == True)
    elif status == "rejected":
        stmt = stmt.where(Farmer.is_approved == False, Farmer.is_active == False)

    farmers_res = await db.execute(stmt.order_by(Farmer.created_at.desc()))
    farmers = [
        {
            "id": str(f.id),
            "name": f.name,
            "village": f.village,
            "district": f.district,
            "mobile": f.mobile,
            "aadhaar_number": _mask_aadhaar(f.aadhaar_number),
            "verification_status": _farmer_status(f),
        }
        for f in farmers_res.scalars().all()
    ]

    return _template_response(
        request,
        "farmers.html",
        {
            "active_page": "farmers",
            "farmers": farmers,
            "current_status": status,
        },
    )


@router.post("/farmers/{farmer_id}/approve")
async def approve_farmer(farmer_id: uuid.UUID, request: Request, db: AsyncSession = Depends(get_db)):
    await require_admin_web(request, db)
    stmt = select(Farmer).where(Farmer.id == farmer_id)
    farmer = (await db.execute(stmt)).scalars().first()
    if farmer:
        farmer.is_approved = True
        farmer.is_active = True
        await db.commit()
    return RedirectResponse(url="/api/v1/admin/farmers", status_code=303)


@router.post("/farmers/{farmer_id}/reject")
async def reject_farmer(farmer_id: uuid.UUID, request: Request, db: AsyncSession = Depends(get_db)):
    await require_admin_web(request, db)
    stmt = select(Farmer).where(Farmer.id == farmer_id)
    farmer = (await db.execute(stmt)).scalars().first()
    if farmer:
        farmer.is_approved = False
        farmer.is_active = False
        await db.commit()
    return RedirectResponse(url="/api/v1/admin/farmers", status_code=303)


@router.get("/orders", response_class=HTMLResponse)
async def list_orders(request: Request, db: AsyncSession = Depends(get_db)):
    await require_admin_web(request, db)
    stmt = select(Order, Customer).join(Customer, Customer.id == Order.customer_id).order_by(Order.created_at.desc())
    res = await db.execute(stmt)
    orders = [
        {
            "id": str(order.id),
            "customer_name": customer.name,
            "final_amount": float(order.final_amount),
            "status": order.status.value,
            "payment_status": order.payment_status.value,
            "created_at": order.created_at.strftime("%Y-%m-%d %H:%M"),
        }
        for order, customer in res.all()
    ]
    return _template_response(
        request,
        "orders.html",
        {
            "active_page": "orders",
            "orders": orders,
        },
    )


@router.post("/orders/{order_id}/assign-delivery")
async def assign_delivery(
    order_id: uuid.UUID,
    request: Request,
    partner_name: str = Form(...),
    partner_phone: str = Form(...),
    vehicle_number: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)
    order = (await db.execute(select(Order).where(Order.id == order_id))).scalars().first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    assignment = (
        await db.execute(select(DeliveryAssignment).where(DeliveryAssignment.order_id == order_id))
    ).scalars().first()
    if assignment:
        assignment.delivery_partner_name = partner_name
        assignment.delivery_partner_phone = partner_phone
        assignment.vehicle_number = vehicle_number
        assignment.status = DeliveryStatus.ASSIGNED
    else:
        assignment = DeliveryAssignment(
            order_id=order_id,
            delivery_partner_name=partner_name,
            delivery_partner_phone=partner_phone,
            vehicle_number=vehicle_number,
            status=DeliveryStatus.ASSIGNED,
        )
        db.add(assignment)

    order.status = OrderStatus.OUT_FOR_DELIVERY
    await db.commit()
    return RedirectResponse(url="/api/v1/admin/orders", status_code=303)


@router.get("/reports", response_class=HTMLResponse)
async def reports(request: Request, db: AsyncSession = Depends(get_db)):
    await require_admin_web(request, db)

    orders = (await db.execute(select(Order).order_by(Order.created_at.asc()))).scalars().all()
    total_rev = sum(float(o.final_amount) for o in orders)
    total_ord = len(orders)
    avg = (total_rev / total_ord) if total_ord > 0 else 0.0

    products_sold_val = (await db.execute(select(func.sum(OrderItem.quantity)))).scalar() or 0
    products_sold = round(float(products_sold_val), 2)

    monthly_totals = defaultdict(float)
    for o in orders:
        if o.created_at:
            monthly_totals[o.created_at.strftime("%Y-%m")] += float(o.final_amount)

    if monthly_totals:
        chart_labels = sorted(monthly_totals.keys())
        chart_revenue = [round(monthly_totals[m], 2) for m in chart_labels]
    else:
        chart_labels = ["No data"]
        chart_revenue = [0]

    cat_stmt = (
        select(Category.name, func.sum(OrderItem.subtotal))
        .join(Product, Product.category_id == Category.id)
        .join(OrderItem, OrderItem.product_id == Product.id)
        .group_by(Category.name)
        .order_by(func.sum(OrderItem.subtotal).desc())
    )
    cat_rows = (await db.execute(cat_stmt)).all()
    if cat_rows:
        cat_labels = [row[0] for row in cat_rows]
        cat_revenue = [round(float(row[1] or 0), 2) for row in cat_rows]
    else:
        cat_labels = ["No data"]
        cat_revenue = [0]

    top_products_stmt = (
        select(Product.name, func.sum(OrderItem.quantity), func.sum(OrderItem.subtotal))
        .join(OrderItem, OrderItem.product_id == Product.id)
        .group_by(Product.id, Product.name)
        .order_by(func.sum(OrderItem.subtotal).desc())
        .limit(5)
    )
    top_products = [
        {
            "name": name,
            "units_sold": round(float(units or 0), 2),
            "revenue": round(float(rev or 0), 2),
        }
        for name, units, rev in (await db.execute(top_products_stmt)).all()
    ]

    top_farmers_stmt = (
        select(Farmer.name, Farmer.district, func.sum(OrderItem.subtotal))
        .join(OrderItem, OrderItem.farmer_id == Farmer.id)
        .group_by(Farmer.id, Farmer.name, Farmer.district)
        .order_by(func.sum(OrderItem.subtotal).desc())
        .limit(5)
    )
    top_farmers = [
        {
            "name": name,
            "district": district or "-",
            "revenue": round(float(rev or 0), 2),
        }
        for name, district, rev in (await db.execute(top_farmers_stmt)).all()
    ]

    stats = {
        "total_revenue": round(float(total_rev), 2),
        "total_orders": total_ord,
        "avg_order_value": round(float(avg), 2),
        "products_sold": products_sold,
    }

    return _template_response(
        request,
        "reports.html",
        {
            "active_page": "reports",
            "stats": stats,
            "chart_labels": chart_labels,
            "chart_revenue": chart_revenue,
            "cat_labels": cat_labels,
            "cat_revenue": cat_revenue,
            "top_products": top_products,
            "top_farmers": top_farmers,
        },
    )


@router.get("/reports/export")
async def export_reports(request: Request, db: AsyncSession = Depends(get_db)):
    await require_admin_web(request, db)
    orders = (await db.execute(select(Order).order_by(Order.created_at.desc()))).scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Order ID", "Date", "Amount", "Status", "Payment Status"])
    for o in orders:
        writer.writerow([
            str(o.id),
            o.created_at.strftime("%Y-%m-%d %H:%M") if o.created_at else "",
            f"{float(o.final_amount):.2f}",
            o.status.value,
            o.payment_status.value,
        ])

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=report.csv"},
    )


# Customer Management
@router.get("/customers", response_class=HTMLResponse)
async def list_customers(
    request: Request,
    q: Optional[str] = None,
    status: Optional[str] = None,
    notice: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)

    total_customers = (await db.execute(select(func.count(Customer.id)))).scalar() or 0
    active_customers = (
        await db.execute(select(func.count(Customer.id)).where(Customer.is_active == True))
    ).scalar() or 0
    inactive_customers = (
        await db.execute(select(func.count(Customer.id)).where(Customer.is_active == False))
    ).scalar() or 0

    stmt = select(Customer)
    normalized_status = (status or "").strip().lower()
    if normalized_status == "active":
        stmt = stmt.where(Customer.is_active == True)
    elif normalized_status == "inactive":
        stmt = stmt.where(Customer.is_active == False)
    elif normalized_status:
        error = error or f"Invalid status filter '{status}'."
        normalized_status = ""

    search_query = (q or "").strip()
    if search_query:
        pattern = f"%{search_query}%"
        stmt = stmt.where(
            or_(
                Customer.name.ilike(pattern),
                Customer.email.ilike(pattern),
                Customer.phone.ilike(pattern),
                Customer.address.ilike(pattern),
                Customer.pincode.ilike(pattern),
            )
        )

    customer_rows = (
        await db.execute(stmt.order_by(Customer.created_at.desc()))
    ).scalars().all()

    order_agg_stmt = select(
        Order.customer_id,
        func.count(Order.id),
        func.coalesce(func.sum(Order.final_amount), 0),
    ).group_by(Order.customer_id)
    order_stats = {
        row[0]: {"order_count": int(row[1] or 0), "total_spent": round(float(row[2] or 0), 2)}
        for row in (await db.execute(order_agg_stmt)).all()
    }

    customers = [
        {
            "id": str(c.id),
            "name": c.name,
            "email": c.email,
            "phone": c.phone,
            "address": c.address,
            "pincode": c.pincode,
            "is_active": bool(c.is_active),
            "created_at": c.created_at.strftime("%Y-%m-%d %H:%M") if c.created_at else "-",
            "order_count": order_stats.get(c.id, {}).get("order_count", 0),
            "total_spent": order_stats.get(c.id, {}).get("total_spent", 0.0),
        }
        for c in customer_rows
    ]

    return _template_response(
        request,
        "customers.html",
        {
            "active_page": "customers",
            "customers": customers,
            "stats": {
                "total_customers": total_customers,
                "active_customers": active_customers,
                "inactive_customers": inactive_customers,
            },
            "search_query": search_query,
            "current_status": normalized_status,
            "notice": notice,
            "error": error,
        },
    )


@router.get("/customers/{customer_id}", response_class=HTMLResponse)
async def customer_detail(
    customer_id: str,
    request: Request,
    notice: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)

    try:
        cust_uuid = uuid.UUID(customer_id)
    except ValueError:
        return _template_response(
            request,
            "customer_detail.html",
            {
                "active_page": "customers",
                "customer": None,
                "orders": [],
                "order_summary": None,
                "notice": None,
                "error": "Invalid customer ID format.",
            },
            status_code=404,
        )

    cust = (await db.execute(select(Customer).where(Customer.id == cust_uuid))).scalars().first()
    if not cust:
        return _template_response(
            request,
            "customer_detail.html",
            {
                "active_page": "customers",
                "customer": None,
                "orders": [],
                "order_summary": None,
                "notice": None,
                "error": "Customer account not found.",
            },
            status_code=404,
        )

    orders_rows = (
        await db.execute(
            select(Order).where(Order.customer_id == cust.id).order_by(Order.created_at.desc())
        )
    ).scalars().all()

    cart_count = (
        await db.execute(select(func.count(Cart.id)).where(Cart.customer_id == cust.id))
    ).scalar() or 0
    preorder_count = (
        await db.execute(select(func.count(PreOrder.id)).where(PreOrder.customer_id == cust.id))
    ).scalar() or 0

    orders = [
        {
            "id": str(o.id),
            "final_amount": round(float(o.final_amount), 2),
            "status": o.status.value,
            "payment_status": o.payment_status.value,
            "delivery_address": o.delivery_address,
            "created_at": o.created_at.strftime("%Y-%m-%d %H:%M") if o.created_at else "-",
        }
        for o in orders_rows
    ]

    customer_data = {
        "id": str(cust.id),
        "name": cust.name,
        "email": cust.email,
        "phone": cust.phone,
        "address": cust.address,
        "pincode": cust.pincode,
        "latitude": float(cust.latitude) if cust.latitude is not None else None,
        "longitude": float(cust.longitude) if cust.longitude is not None else None,
        "is_active": bool(cust.is_active),
        "has_fcm_token": bool(cust.fcm_token),
        "created_at": cust.created_at.strftime("%Y-%m-%d %H:%M") if cust.created_at else "-",
        "updated_at": cust.updated_at.strftime("%Y-%m-%d %H:%M") if cust.updated_at else "-",
    }

    order_summary = {
        "total_orders": len(orders_rows),
        "total_spent": round(sum(float(o.final_amount) for o in orders_rows), 2),
        "cart_items": cart_count,
        "pre_orders": preorder_count,
    }

    return _template_response(
        request,
        "customer_detail.html",
        {
            "active_page": "customers",
            "customer": customer_data,
            "orders": orders,
            "order_summary": order_summary,
            "notice": notice,
            "error": error,
        },
    )


@router.post("/customers/{customer_id}/toggle-status")
async def toggle_customer_status(
    customer_id: str,
    request: Request,
    csrf_token: Optional[str] = Form(None),
    next_page: Optional[str] = Form("list"),
    q: Optional[str] = Form(""),
    status_filter: Optional[str] = Form(""),
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)
    _verify_admin_csrf(request, csrf_token)

    try:
        cust_uuid = uuid.UUID(customer_id)
    except ValueError:
        return RedirectResponse(
            url=f"/api/v1/admin/customers?error={quote_plus('Invalid customer ID.')}",
            status_code=303,
        )

    cust = (await db.execute(select(Customer).where(Customer.id == cust_uuid))).scalars().first()
    if not cust:
        return RedirectResponse(
            url=f"/api/v1/admin/customers?error={quote_plus('Customer account not found.')}",
            status_code=303,
        )

    cust.is_active = not bool(cust.is_active)
    await db.commit()

    state_label = "activated" if cust.is_active else "deactivated"
    msg = quote_plus(f"Customer '{cust.name}' has been {state_label}.")

    if next_page == "detail":
        return RedirectResponse(
            url=f"/api/v1/admin/customers/{cust.id}?notice={msg}",
            status_code=303,
        )

    params = [f"notice={msg}"]
    if q and q.strip():
        params.append(f"q={quote_plus(q.strip())}")
    if status_filter and status_filter.strip():
        params.append(f"status={quote_plus(status_filter.strip())}")
    return RedirectResponse(url=f"/api/v1/admin/customers?{'&'.join(params)}", status_code=303)


def _parse_product_form_values(
    name: str,
    farmer_id: str,
    category_id: str,
    description: str,
    unit: str,
    price_per_unit: str,
    quantity: str,
    stock_available: str,
    delivery_radius_km: str,
    harvest_date: str,
    expiry_date: str,
    image_url: str,
    is_organic: bool,
    is_active: bool,
    is_approved: bool,
) -> Tuple[Optional[dict], Optional[str], dict]:
    """Validate and parse product create/edit form values without raising raw 422 JSON."""
    form_state = {
        "name": name.strip(),
        "farmer_id": farmer_id.strip(),
        "category_id": category_id.strip(),
        "description": description.strip(),
        "unit": unit.strip(),
        "price_per_unit": price_per_unit.strip(),
        "quantity": quantity.strip(),
        "stock_available": stock_available.strip(),
        "delivery_radius_km": delivery_radius_km.strip(),
        "harvest_date": harvest_date.strip(),
        "expiry_date": expiry_date.strip(),
        "image_url": image_url.strip(),
        "is_organic": is_organic,
        "is_active": is_active,
        "is_approved": is_approved,
    }

    if not form_state["name"]:
        return None, "Product name is required.", form_state

    try:
        farmer_uuid = uuid.UUID(form_state["farmer_id"])
    except ValueError:
        return None, "Please select a valid farmer/seller.", form_state

    try:
        cat_int = int(form_state["category_id"])
    except ValueError:
        return None, "Please select a valid category.", form_state

    if not form_state["unit"]:
        return None, "Unit is required (e.g. kg, litre, piece).", form_state

    try:
        price_val = Decimal(form_state["price_per_unit"])
        if price_val <= 0:
            return None, "Price per unit must be greater than 0.", form_state
    except (InvalidOperation, ValueError):
        return None, "Price per unit must be a valid number.", form_state

    try:
        qty_val = Decimal(form_state["quantity"])
        if qty_val <= 0:
            return None, "Pack/base quantity must be greater than 0.", form_state
    except (InvalidOperation, ValueError):
        return None, "Quantity must be a valid number.", form_state

    try:
        stock_val = Decimal(form_state["stock_available"])
        if stock_val < 0:
            return None, "Stock available cannot be negative.", form_state
    except (InvalidOperation, ValueError):
        return None, "Stock available must be a valid number.", form_state

    try:
        radius_val = int(form_state["delivery_radius_km"] or "20")
        if radius_val <= 0:
            return None, "Delivery radius must be greater than 0 km.", form_state
    except ValueError:
        return None, "Delivery radius must be a whole number.", form_state

    parsed_harvest = None
    if form_state["harvest_date"]:
        try:
            parsed_harvest = date.fromisoformat(form_state["harvest_date"])
        except ValueError:
            return None, "Harvest date must be in YYYY-MM-DD format.", form_state

    parsed_expiry = None
    if form_state["expiry_date"]:
        try:
            parsed_expiry = date.fromisoformat(form_state["expiry_date"])
        except ValueError:
            return None, "Expiry date must be in YYYY-MM-DD format.", form_state

    if parsed_harvest and parsed_expiry and parsed_expiry < parsed_harvest:
        return None, "Expiry date cannot be earlier than harvest date.", form_state

    img_val = form_state["image_url"] or None
    if img_val and not (img_val.startswith("http://") or img_val.startswith("https://")):
        return None, "Image URL must start with http:// or https://.", form_state

    parsed = {
        "name": form_state["name"],
        "farmer_id": farmer_uuid,
        "category_id": cat_int,
        "description": form_state["description"] or None,
        "unit": form_state["unit"],
        "price_per_unit": price_val,
        "quantity": qty_val,
        "stock_available": stock_val,
        "delivery_radius_km": radius_val,
        "harvest_date": parsed_harvest,
        "expiry_date": parsed_expiry,
        "image_url": img_val,
        "is_organic": is_organic,
        "is_active": is_active,
        "is_approved": is_approved,
    }
    return parsed, None, form_state


# Products Management
@router.get("/products", response_class=HTMLResponse)
async def list_products(
    request: Request,
    q: Optional[str] = None,
    category_id: Optional[str] = None,
    status: Optional[str] = None,
    notice: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)

    total_products = (await db.execute(select(func.count(Product.id)))).scalar() or 0
    active_products = (
        await db.execute(select(func.count(Product.id)).where(Product.is_active == True))
    ).scalar() or 0
    out_of_stock = (
        await db.execute(select(func.count(Product.id)).where(Product.stock_available <= 0))
    ).scalar() or 0
    organic_products = (
        await db.execute(select(func.count(Product.id)).where(Product.is_organic == True))
    ).scalar() or 0

    categories = (await db.execute(select(Category).order_by(Category.name.asc()))).scalars().all()

    stmt = (
        select(Product, Category, Farmer)
        .join(Category, Category.id == Product.category_id)
        .join(Farmer, Farmer.id == Product.farmer_id)
    )

    parsed_category_id: Optional[int] = None
    if category_id and category_id.strip():
        try:
            parsed_category_id = int(category_id.strip())
            stmt = stmt.where(Product.category_id == parsed_category_id)
        except ValueError:
            error = error or f"Invalid category filter '{category_id}'."

    normalized_status = (status or "").strip().lower()
    if normalized_status == "active":
        stmt = stmt.where(Product.is_active == True)
    elif normalized_status == "inactive":
        stmt = stmt.where(Product.is_active == False)
    elif normalized_status == "out_of_stock":
        stmt = stmt.where(Product.stock_available <= 0)
    elif normalized_status == "pending_approval":
        stmt = stmt.where(Product.is_approved == False)
    elif normalized_status:
        error = error or f"Invalid status filter '{status}'."
        normalized_status = ""

    search_query = (q or "").strip()
    if search_query:
        pattern = f"%{search_query}%"
        stmt = stmt.where(
            or_(
                Product.name.ilike(pattern),
                Product.description.ilike(pattern),
                Category.name.ilike(pattern),
                Farmer.name.ilike(pattern),
                Farmer.farm_name.ilike(pattern),
            )
        )

    rows = (await db.execute(stmt.order_by(Product.created_at.desc()))).all()

    order_agg_rows = (
        await db.execute(
            select(
                OrderItem.product_id,
                func.count(OrderItem.id),
                func.coalesce(func.sum(OrderItem.quantity), 0),
            ).group_by(OrderItem.product_id)
        )
    ).all()
    order_stats = {
        r[0]: {"order_count": int(r[1] or 0), "units_sold": round(float(r[2] or 0), 2)}
        for r in order_agg_rows
    }

    products = [
        {
            "id": str(p.id),
            "name": p.name,
            "image_url": p.image_url,
            "category_name": c.name,
            "category_icon": c.icon or "",
            "price_per_unit": round(float(p.price_per_unit), 2),
            "quantity": round(float(p.quantity), 2),
            "unit": p.unit,
            "stock_available": round(float(p.stock_available), 2),
            "is_organic": bool(p.is_organic),
            "is_active": bool(p.is_active),
            "is_approved": bool(p.is_approved),
            "farmer_name": f.name,
            "farm_name": f.farm_name,
            "farmer_location": ", ".join(part for part in [f.village, f.district] if part) or "-",
            "created_at": p.created_at.strftime("%Y-%m-%d %H:%M") if p.created_at else "-",
            "order_count": order_stats.get(p.id, {}).get("order_count", 0),
            "units_sold": order_stats.get(p.id, {}).get("units_sold", 0.0),
        }
        for p, c, f in rows
    ]

    return _template_response(
        request,
        "products.html",
        {
            "active_page": "products",
            "products": products,
            "categories": [{"id": c.id, "name": c.name} for c in categories],
            "stats": {
                "total_products": total_products,
                "active_products": active_products,
                "out_of_stock": out_of_stock,
                "organic_products": organic_products,
            },
            "search_query": search_query,
            "current_category_id": parsed_category_id,
            "current_status": normalized_status,
            "notice": notice,
            "error": error,
        },
    )


@router.get("/products/new", response_class=HTMLResponse)
async def new_product_page(request: Request, db: AsyncSession = Depends(get_db)):
    await require_admin_web(request, db)
    categories = (await db.execute(select(Category).order_by(Category.name.asc()))).scalars().all()
    farmers = (await db.execute(select(Farmer).order_by(Farmer.name.asc()))).scalars().all()

    default_form = {
        "name": "",
        "farmer_id": str(farmers[0].id) if len(farmers) == 1 else "",
        "category_id": str(categories[0].id) if len(categories) == 1 else "",
        "description": "",
        "unit": "kg",
        "price_per_unit": "",
        "quantity": "1",
        "stock_available": "",
        "delivery_radius_km": "20",
        "harvest_date": "",
        "expiry_date": "",
        "image_url": "",
        "is_organic": False,
        "is_active": True,
        "is_approved": True,
    }

    return _template_response(
        request,
        "product_form.html",
        {
            "active_page": "products",
            "mode": "create",
            "product_id": None,
            "form": default_form,
            "categories": [{"id": c.id, "name": c.name} for c in categories],
            "farmers": [
                {"id": str(f.id), "name": f.name, "farm_name": f.farm_name or f.village or ""}
                for f in farmers
            ],
            "error": None if farmers and categories else "At least one farmer and one category are required before adding products.",
        },
    )


@router.post("/products/create")
async def create_product_admin(
    request: Request,
    csrf_token: Optional[str] = Form(None),
    name: str = Form(""),
    farmer_id: str = Form(""),
    category_id: str = Form(""),
    description: str = Form(""),
    unit: str = Form(""),
    price_per_unit: str = Form(""),
    quantity: str = Form(""),
    stock_available: str = Form(""),
    delivery_radius_km: str = Form("20"),
    harvest_date: str = Form(""),
    expiry_date: str = Form(""),
    image_url: str = Form(""),
    is_organic: Optional[str] = Form(None),
    is_active: Optional[str] = Form(None),
    is_approved: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)
    _verify_admin_csrf(request, csrf_token)

    parsed, err, form_state = _parse_product_form_values(
        name=name,
        farmer_id=farmer_id,
        category_id=category_id,
        description=description,
        unit=unit,
        price_per_unit=price_per_unit,
        quantity=quantity,
        stock_available=stock_available,
        delivery_radius_km=delivery_radius_km,
        harvest_date=harvest_date,
        expiry_date=expiry_date,
        image_url=image_url,
        is_organic=bool(is_organic),
        is_active=bool(is_active),
        is_approved=bool(is_approved),
    )

    categories = (await db.execute(select(Category).order_by(Category.name.asc()))).scalars().all()
    farmers = (await db.execute(select(Farmer).order_by(Farmer.name.asc()))).scalars().all()

    farmer_obj = None
    category_obj = None
    if not err and parsed:
        farmer_obj = (
            await db.execute(select(Farmer).where(Farmer.id == parsed["farmer_id"]))
        ).scalars().first()
        category_obj = (
            await db.execute(select(Category).where(Category.id == parsed["category_id"]))
        ).scalars().first()
        if not farmer_obj:
            err = "Selected farmer does not exist."
        elif not category_obj:
            err = "Selected category does not exist."

    if err or not parsed or not farmer_obj:
        return _template_response(
            request,
            "product_form.html",
            {
                "active_page": "products",
                "mode": "create",
                "product_id": None,
                "form": form_state,
                "categories": [{"id": c.id, "name": c.name} for c in categories],
                "farmers": [
                    {"id": str(f.id), "name": f.name, "farm_name": f.farm_name or f.village or ""}
                    for f in farmers
                ],
                "error": err,
            },
            status_code=400,
        )

    new_product = Product(
        name=parsed["name"],
        farmer_id=parsed["farmer_id"],
        category_id=parsed["category_id"],
        description=parsed["description"],
        unit=parsed["unit"],
        price_per_unit=parsed["price_per_unit"],
        quantity=parsed["quantity"],
        stock_available=parsed["stock_available"],
        delivery_radius_km=parsed["delivery_radius_km"],
        harvest_date=parsed["harvest_date"],
        expiry_date=parsed["expiry_date"],
        image_url=parsed["image_url"],
        latitude=farmer_obj.latitude,
        longitude=farmer_obj.longitude,
        is_organic=parsed["is_organic"],
        is_active=parsed["is_active"],
        is_approved=parsed["is_approved"],
    )
    db.add(new_product)
    await db.commit()

    msg = quote_plus(f"Product '{new_product.name}' created successfully.")
    return RedirectResponse(url=f"/api/v1/admin/products/{new_product.id}?notice={msg}", status_code=303)


@router.get("/products/{product_id}", response_class=HTMLResponse)
async def product_detail(
    product_id: str,
    request: Request,
    notice: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)

    try:
        prod_uuid = uuid.UUID(product_id)
    except ValueError:
        return _template_response(
            request,
            "product_detail.html",
            {
                "active_page": "products",
                "product": None,
                "order_items": [],
                "reviews": [],
                "summary": None,
                "notice": None,
                "error": "Invalid product ID format.",
            },
            status_code=404,
        )

    product = (
        await db.execute(
            select(Product)
            .options(selectinload(Product.category), selectinload(Product.farmer))
            .where(Product.id == prod_uuid)
        )
    ).scalars().first()

    if not product:
        return _template_response(
            request,
            "product_detail.html",
            {
                "active_page": "products",
                "product": None,
                "order_items": [],
                "reviews": [],
                "summary": None,
                "notice": None,
                "error": "Product not found.",
            },
            status_code=404,
        )

    order_rows = (
        await db.execute(
            select(OrderItem, Order, Customer)
            .join(Order, Order.id == OrderItem.order_id)
            .join(Customer, Customer.id == Order.customer_id)
            .where(OrderItem.product_id == product.id)
            .order_by(Order.created_at.desc())
        )
    ).all()

    review_rows = (
        await db.execute(
            select(Review, Customer)
            .join(Customer, Customer.id == Review.customer_id)
            .where(Review.product_id == product.id)
            .order_by(Review.created_at.desc())
        )
    ).all()

    preorder_count = (
        await db.execute(select(func.count(PreOrder.id)).where(PreOrder.product_id == product.id))
    ).scalar() or 0

    order_items = [
        {
            "order_id": str(o.id),
            "customer_name": c.name,
            "quantity": round(float(oi.quantity), 2),
            "subtotal": round(float(oi.subtotal), 2),
            "status": o.status.value,
            "created_at": o.created_at.strftime("%Y-%m-%d %H:%M") if o.created_at else "-",
        }
        for oi, o, c in order_rows
    ]

    reviews = [
        {
            "customer_name": c.name,
            "rating": r.rating,
            "review_text": r.review_text or "-",
            "created_at": r.created_at.strftime("%Y-%m-%d") if r.created_at else "-",
        }
        for r, c in review_rows
    ]

    avg_rating = (
        round(sum(r.rating for r, _ in review_rows) / len(review_rows), 1)
        if review_rows
        else 0.0
    )

    farmer = product.farmer
    category = product.category

    product_data = {
        "id": str(product.id),
        "name": product.name,
        "description": product.description,
        "image_url": product.image_url,
        "category_name": category.name if category else "-",
        "is_organic": bool(product.is_organic),
        "quantity": round(float(product.quantity), 2),
        "unit": product.unit,
        "price_per_unit": round(float(product.price_per_unit), 2),
        "stock_available": round(float(product.stock_available), 2),
        "harvest_date": product.harvest_date.isoformat() if product.harvest_date else None,
        "expiry_date": product.expiry_date.isoformat() if product.expiry_date else None,
        "delivery_radius_km": product.delivery_radius_km,
        "latitude": float(product.latitude) if product.latitude is not None else None,
        "longitude": float(product.longitude) if product.longitude is not None else None,
        "is_active": bool(product.is_active),
        "is_approved": bool(product.is_approved),
        "created_at": product.created_at.strftime("%Y-%m-%d %H:%M") if product.created_at else "-",
        "updated_at": product.updated_at.strftime("%Y-%m-%d %H:%M") if product.updated_at else "-",
        "farmer_name": farmer.name if farmer else "-",
        "farm_name": farmer.farm_name if farmer else None,
        "farmer_mobile": farmer.mobile if farmer else "-",
        "farmer_email": farmer.email if farmer else "-",
        "farmer_location": (
            ", ".join(p for p in [farmer.village, farmer.district, farmer.state] if p)
            if farmer
            else "-"
        ),
        "farmer_approved": bool(farmer.is_approved) if farmer else False,
    }

    summary = {
        "units_sold": round(sum(float(oi.quantity) for oi, _, _ in order_rows), 2),
        "total_revenue": round(sum(float(oi.subtotal) for oi, _, _ in order_rows), 2),
        "order_count": len(order_rows),
        "review_count": len(review_rows),
        "avg_rating": avg_rating,
        "can_delete": len(order_rows) == 0 and len(review_rows) == 0 and preorder_count == 0,
    }

    return _template_response(
        request,
        "product_detail.html",
        {
            "active_page": "products",
            "product": product_data,
            "order_items": order_items,
            "reviews": reviews,
            "summary": summary,
            "notice": notice,
            "error": error,
        },
    )


@router.get("/products/{product_id}/edit", response_class=HTMLResponse)
async def edit_product_page(
    product_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)

    try:
        prod_uuid = uuid.UUID(product_id)
    except ValueError:
        return _template_response(
            request,
            "product_detail.html",
            {
                "active_page": "products",
                "product": None,
                "order_items": [],
                "reviews": [],
                "summary": None,
                "notice": None,
                "error": "Invalid product ID format.",
            },
            status_code=404,
        )

    product = (await db.execute(select(Product).where(Product.id == prod_uuid))).scalars().first()
    if not product:
        return _template_response(
            request,
            "product_detail.html",
            {
                "active_page": "products",
                "product": None,
                "order_items": [],
                "reviews": [],
                "summary": None,
                "notice": None,
                "error": "Product not found.",
            },
            status_code=404,
        )

    categories = (await db.execute(select(Category).order_by(Category.name.asc()))).scalars().all()
    farmers = (await db.execute(select(Farmer).order_by(Farmer.name.asc()))).scalars().all()

    form_state = {
        "name": product.name,
        "farmer_id": str(product.farmer_id),
        "category_id": str(product.category_id),
        "description": product.description or "",
        "unit": product.unit,
        "price_per_unit": str(float(product.price_per_unit)),
        "quantity": str(float(product.quantity)),
        "stock_available": str(float(product.stock_available)),
        "delivery_radius_km": str(product.delivery_radius_km),
        "harvest_date": product.harvest_date.isoformat() if product.harvest_date else "",
        "expiry_date": product.expiry_date.isoformat() if product.expiry_date else "",
        "image_url": product.image_url or "",
        "is_organic": bool(product.is_organic),
        "is_active": bool(product.is_active),
        "is_approved": bool(product.is_approved),
    }

    return _template_response(
        request,
        "product_form.html",
        {
            "active_page": "products",
            "mode": "edit",
            "product_id": str(product.id),
            "form": form_state,
            "categories": [{"id": c.id, "name": c.name} for c in categories],
            "farmers": [
                {"id": str(f.id), "name": f.name, "farm_name": f.farm_name or f.village or ""}
                for f in farmers
            ],
            "error": None,
        },
    )


@router.post("/products/{product_id}/edit")
async def update_product_admin(
    product_id: str,
    request: Request,
    csrf_token: Optional[str] = Form(None),
    name: str = Form(""),
    farmer_id: str = Form(""),
    category_id: str = Form(""),
    description: str = Form(""),
    unit: str = Form(""),
    price_per_unit: str = Form(""),
    quantity: str = Form(""),
    stock_available: str = Form(""),
    delivery_radius_km: str = Form("20"),
    harvest_date: str = Form(""),
    expiry_date: str = Form(""),
    image_url: str = Form(""),
    is_organic: Optional[str] = Form(None),
    is_active: Optional[str] = Form(None),
    is_approved: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)
    _verify_admin_csrf(request, csrf_token)

    try:
        prod_uuid = uuid.UUID(product_id)
    except ValueError:
        return RedirectResponse(
            url=f"/api/v1/admin/products?error={quote_plus('Invalid product ID.')}",
            status_code=303,
        )

    product = (await db.execute(select(Product).where(Product.id == prod_uuid))).scalars().first()
    if not product:
        return RedirectResponse(
            url=f"/api/v1/admin/products?error={quote_plus('Product not found.')}",
            status_code=303,
        )

    parsed, err, form_state = _parse_product_form_values(
        name=name,
        farmer_id=farmer_id,
        category_id=category_id,
        description=description,
        unit=unit,
        price_per_unit=price_per_unit,
        quantity=quantity,
        stock_available=stock_available,
        delivery_radius_km=delivery_radius_km,
        harvest_date=harvest_date,
        expiry_date=expiry_date,
        image_url=image_url,
        is_organic=bool(is_organic),
        is_active=bool(is_active),
        is_approved=bool(is_approved),
    )

    categories = (await db.execute(select(Category).order_by(Category.name.asc()))).scalars().all()
    farmers = (await db.execute(select(Farmer).order_by(Farmer.name.asc()))).scalars().all()

    farmer_obj = None
    if not err and parsed:
        farmer_obj = (
            await db.execute(select(Farmer).where(Farmer.id == parsed["farmer_id"]))
        ).scalars().first()
        category_obj = (
            await db.execute(select(Category).where(Category.id == parsed["category_id"]))
        ).scalars().first()
        if not farmer_obj:
            err = "Selected farmer does not exist."
        elif not category_obj:
            err = "Selected category does not exist."

    if err or not parsed or not farmer_obj:
        return _template_response(
            request,
            "product_form.html",
            {
                "active_page": "products",
                "mode": "edit",
                "product_id": str(product.id),
                "form": form_state,
                "categories": [{"id": c.id, "name": c.name} for c in categories],
                "farmers": [
                    {"id": str(f.id), "name": f.name, "farm_name": f.farm_name or f.village or ""}
                    for f in farmers
                ],
                "error": err,
            },
            status_code=400,
        )

    product.name = parsed["name"]
    product.farmer_id = parsed["farmer_id"]
    product.category_id = parsed["category_id"]
    product.description = parsed["description"]
    product.unit = parsed["unit"]
    product.price_per_unit = parsed["price_per_unit"]
    product.quantity = parsed["quantity"]
    product.stock_available = parsed["stock_available"]
    product.delivery_radius_km = parsed["delivery_radius_km"]
    product.harvest_date = parsed["harvest_date"]
    product.expiry_date = parsed["expiry_date"]
    product.image_url = parsed["image_url"]
    product.latitude = farmer_obj.latitude
    product.longitude = farmer_obj.longitude
    product.is_organic = parsed["is_organic"]
    product.is_active = parsed["is_active"]
    product.is_approved = parsed["is_approved"]
    await db.commit()

    msg = quote_plus(f"Product '{product.name}' updated successfully.")
    return RedirectResponse(url=f"/api/v1/admin/products/{product.id}?notice={msg}", status_code=303)


@router.post("/products/{product_id}/toggle-status")
async def toggle_product_status(
    product_id: str,
    request: Request,
    csrf_token: Optional[str] = Form(None),
    next_page: Optional[str] = Form("list"),
    q: Optional[str] = Form(""),
    category_id: Optional[str] = Form(""),
    status_filter: Optional[str] = Form(""),
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)
    _verify_admin_csrf(request, csrf_token)

    try:
        prod_uuid = uuid.UUID(product_id)
    except ValueError:
        return RedirectResponse(
            url=f"/api/v1/admin/products?error={quote_plus('Invalid product ID.')}",
            status_code=303,
        )

    product = (await db.execute(select(Product).where(Product.id == prod_uuid))).scalars().first()
    if not product:
        return RedirectResponse(
            url=f"/api/v1/admin/products?error={quote_plus('Product not found.')}",
            status_code=303,
        )

    product.is_active = not bool(product.is_active)
    await db.commit()

    state_label = "activated" if product.is_active else "deactivated"
    msg = quote_plus(f"Product '{product.name}' has been {state_label}.")

    if next_page == "detail":
        return RedirectResponse(url=f"/api/v1/admin/products/{product.id}?notice={msg}", status_code=303)

    params = [f"notice={msg}"]
    if q and q.strip():
        params.append(f"q={quote_plus(q.strip())}")
    if category_id and category_id.strip():
        params.append(f"category_id={quote_plus(category_id.strip())}")
    if status_filter and status_filter.strip():
        params.append(f"status={quote_plus(status_filter.strip())}")
    return RedirectResponse(url=f"/api/v1/admin/products?{'&'.join(params)}", status_code=303)


@router.post("/products/{product_id}/delete")
async def delete_product_admin(
    product_id: str,
    request: Request,
    csrf_token: Optional[str] = Form(None),
    next_page: Optional[str] = Form("list"),
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)
    _verify_admin_csrf(request, csrf_token)

    try:
        prod_uuid = uuid.UUID(product_id)
    except ValueError:
        return RedirectResponse(
            url=f"/api/v1/admin/products?error={quote_plus('Invalid product ID.')}",
            status_code=303,
        )

    product = (await db.execute(select(Product).where(Product.id == prod_uuid))).scalars().first()
    if not product:
        return RedirectResponse(
            url=f"/api/v1/admin/products?error={quote_plus('Product not found.')}",
            status_code=303,
        )

    order_ref = (
        await db.execute(select(func.count(OrderItem.id)).where(OrderItem.product_id == prod_uuid))
    ).scalar() or 0
    review_ref = (
        await db.execute(select(func.count(Review.id)).where(Review.product_id == prod_uuid))
    ).scalar() or 0
    preorder_ref = (
        await db.execute(select(func.count(PreOrder.id)).where(PreOrder.product_id == prod_uuid))
    ).scalar() or 0

    if order_ref > 0 or review_ref > 0 or preorder_ref > 0:
        err_msg = quote_plus(
            f"Cannot delete '{product.name}' because it is referenced by existing order, review, or pre-order records. Deactivate it instead."
        )
        target = (
            f"/api/v1/admin/products/{product.id}?error={err_msg}"
            if next_page == "detail"
            else f"/api/v1/admin/products?error={err_msg}"
        )
        return RedirectResponse(url=target, status_code=303)

    product_name = product.name
    await db.execute(delete(Cart).where(Cart.product_id == prod_uuid))
    await db.delete(product)
    await db.commit()

    msg = quote_plus(f"Product '{product_name}' was deleted.")
    return RedirectResponse(url=f"/api/v1/admin/products?notice={msg}", status_code=303)


def _is_razorpay_configured() -> bool:
    key_id = (settings.RAZORPAY_KEY_ID or "").strip()
    key_secret = (settings.RAZORPAY_KEY_SECRET or "").strip()
    if not key_id or not key_secret:
        return False
    if key_id == "rzp_test_xxxxxxxxxxxx" or key_secret == "xxxxxxxxxxxxxxxxxxxx":
        return False
    return True


# Payments Management
@router.get("/payments", response_class=HTMLResponse)
async def list_payments(
    request: Request,
    q: Optional[str] = None,
    status: Optional[str] = None,
    method: Optional[str] = None,
    notice: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)

    all_payments = (await db.execute(select(Payment))).scalars().all()
    total_payments = len(all_payments)
    successful_volume = round(
        sum(float(p.amount) for p in all_payments if p.status == PaymentStatusEnum.SUCCESS),
        2,
    )
    pending_count = sum(1 for p in all_payments if p.status == PaymentStatusEnum.PENDING)
    failed_refunded_count = sum(
        1 for p in all_payments if p.status in (PaymentStatusEnum.FAILED, PaymentStatusEnum.REFUNDED)
    )

    stmt = (
        select(Payment, Order, Customer)
        .join(Order, Order.id == Payment.order_id)
        .join(Customer, Customer.id == Order.customer_id)
    )

    normalized_status = (status or "").strip().lower()
    if normalized_status:
        try:
            status_enum = PaymentStatusEnum(normalized_status)
            stmt = stmt.where(Payment.status == status_enum)
        except ValueError:
            error = error or f"Invalid payment status filter '{status}'."
            normalized_status = ""

    normalized_method = (method or "").strip().lower()
    if normalized_method:
        try:
            method_enum = PaymentMethod(normalized_method)
            stmt = stmt.where(Payment.method == method_enum)
        except ValueError:
            error = error or f"Invalid payment method filter '{method}'."
            normalized_method = ""

    search_query = (q or "").strip()
    if search_query:
        pattern = f"%{search_query}%"
        no_dash_pattern = f"%{search_query.replace('-', '')}%"
        stmt = stmt.where(
            or_(
                Payment.razorpay_payment_id.ilike(pattern),
                Payment.razorpay_order_id.ilike(pattern),
                cast(Payment.id, String).ilike(no_dash_pattern),
                cast(Order.id, String).ilike(no_dash_pattern),
                Customer.name.ilike(pattern),
                Customer.email.ilike(pattern),
                Customer.phone.ilike(pattern),
            )
        )

    rows = (await db.execute(stmt.order_by(Payment.created_at.desc()))).all()

    payments = [
        {
            "id": str(p.id),
            "order_id": str(o.id),
            "razorpay_order_id": p.razorpay_order_id,
            "razorpay_payment_id": p.razorpay_payment_id,
            "transaction_id": p.razorpay_payment_id or p.razorpay_order_id or str(p.id),
            "has_gateway_payment_id": bool(p.razorpay_payment_id),
            "customer_id": str(c.id),
            "customer_name": c.name,
            "customer_email": c.email,
            "customer_phone": c.phone,
            "amount": round(float(p.amount), 2),
            "method": p.method.value if p.method else None,
            "status": p.status.value,
            "paid_at": p.paid_at.strftime("%Y-%m-%d %H:%M") if p.paid_at else None,
            "created_at": p.created_at.strftime("%Y-%m-%d %H:%M") if p.created_at else "-",
        }
        for p, o, c in rows
    ]

    return _template_response(
        request,
        "payments.html",
        {
            "active_page": "payments",
            "payments": payments,
            "stats": {
                "total_payments": total_payments,
                "successful_volume": successful_volume,
                "pending_count": pending_count,
                "failed_refunded_count": failed_refunded_count,
            },
            "status_options": [s.value for s in PaymentStatusEnum],
            "method_options": [m.value for m in PaymentMethod],
            "search_query": search_query,
            "current_status": normalized_status,
            "current_method": normalized_method,
            "notice": notice,
            "error": error,
        },
    )


@router.get("/payments/{payment_id}", response_class=HTMLResponse)
async def payment_detail(
    payment_id: str,
    request: Request,
    notice: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)

    try:
        pay_uuid = uuid.UUID(payment_id)
    except ValueError:
        return _template_response(
            request,
            "payment_detail.html",
            {
                "active_page": "payments",
                "payment": None,
                "order": None,
                "customer": None,
                "order_items": [],
                "gateway_configured": _is_razorpay_configured(),
                "notice": None,
                "error": "Invalid payment ID format.",
            },
            status_code=404,
        )

    row = (
        await db.execute(
            select(Payment, Order, Customer)
            .join(Order, Order.id == Payment.order_id)
            .join(Customer, Customer.id == Order.customer_id)
            .where(Payment.id == pay_uuid)
        )
    ).first()

    if not row:
        return _template_response(
            request,
            "payment_detail.html",
            {
                "active_page": "payments",
                "payment": None,
                "order": None,
                "customer": None,
                "order_items": [],
                "gateway_configured": _is_razorpay_configured(),
                "notice": None,
                "error": "Payment record not found.",
            },
            status_code=404,
        )

    payment, order, customer = row

    item_rows = (
        await db.execute(
            select(OrderItem, Product, Farmer)
            .join(Product, Product.id == OrderItem.product_id)
            .join(Farmer, Farmer.id == OrderItem.farmer_id)
            .where(OrderItem.order_id == order.id)
        )
    ).all()

    gateway_configured = _is_razorpay_configured()
    can_refund = (
        payment.status == PaymentStatusEnum.SUCCESS
        and bool(payment.razorpay_payment_id)
        and gateway_configured
    )

    payment_data = {
        "id": str(payment.id),
        "order_id": str(order.id),
        "razorpay_order_id": payment.razorpay_order_id,
        "razorpay_payment_id": payment.razorpay_payment_id,
        "amount": round(float(payment.amount), 2),
        "method": payment.method.value if payment.method else None,
        "status": payment.status.value,
        "paid_at": payment.paid_at.strftime("%Y-%m-%d %H:%M") if payment.paid_at else None,
        "created_at": payment.created_at.strftime("%Y-%m-%d %H:%M") if payment.created_at else "-",
        "can_refund": can_refund,
        "eligible_for_refund": payment.status == PaymentStatusEnum.SUCCESS and bool(payment.razorpay_payment_id),
    }

    order_data = {
        "id": str(order.id),
        "total_amount": round(float(order.total_amount), 2),
        "delivery_charge": round(float(order.delivery_charge), 2),
        "gst_amount": round(float(order.gst_amount), 2),
        "discount_amount": round(float(order.discount_amount), 2),
        "final_amount": round(float(order.final_amount), 2),
        "status": order.status.value,
        "payment_status": order.payment_status.value,
        "delivery_address": order.delivery_address,
        "created_at": order.created_at.strftime("%Y-%m-%d %H:%M") if order.created_at else "-",
    }

    customer_data = {
        "id": str(customer.id),
        "name": customer.name,
        "email": customer.email,
        "phone": customer.phone,
    }

    order_items = [
        {
            "product_id": str(p.id),
            "product_name": p.name,
            "farmer_name": f.name,
            "quantity": round(float(oi.quantity), 2),
            "unit": p.unit,
            "unit_price": round(float(oi.unit_price), 2),
            "subtotal": round(float(oi.subtotal), 2),
        }
        for oi, p, f in item_rows
    ]

    return _template_response(
        request,
        "payment_detail.html",
        {
            "active_page": "payments",
            "payment": payment_data,
            "order": order_data,
            "customer": customer_data,
            "order_items": order_items,
            "gateway_configured": gateway_configured,
            "notice": notice,
            "error": error,
        },
    )


@router.post("/payments/{payment_id}/refund")
async def refund_payment_admin(
    payment_id: str,
    request: Request,
    csrf_token: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
):
    await require_admin_web(request, db)
    _verify_admin_csrf(request, csrf_token)

    try:
        pay_uuid = uuid.UUID(payment_id)
    except ValueError:
        return RedirectResponse(
            url=f"/api/v1/admin/payments?error={quote_plus('Invalid payment ID.')}",
            status_code=303,
        )

    payment = (await db.execute(select(Payment).where(Payment.id == pay_uuid))).scalars().first()
    if not payment:
        return RedirectResponse(
            url=f"/api/v1/admin/payments?error={quote_plus('Payment record not found.')}",
            status_code=303,
        )

    if payment.status != PaymentStatusEnum.SUCCESS:
        err = quote_plus("Only successful payments can be refunded.")
        return RedirectResponse(url=f"/api/v1/admin/payments/{pay_uuid}?error={err}", status_code=303)

    if not payment.razorpay_payment_id:
        err = quote_plus("No Razorpay transaction ID is recorded for this payment.")
        return RedirectResponse(url=f"/api/v1/admin/payments/{pay_uuid}?error={err}", status_code=303)

    if not _is_razorpay_configured():
        err = quote_plus("Razorpay credentials are not configured; refund was not initiated.")
        return RedirectResponse(url=f"/api/v1/admin/payments/{pay_uuid}?error={err}", status_code=303)

    rzp_payment_id = payment.razorpay_payment_id
    refund_amount_paise = int(round(float(payment.amount) * 100))
    order = (await db.execute(select(Order).where(Order.id == payment.order_id))).scalars().first()

    try:
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        client.payment.refund(
            rzp_payment_id,
            {"amount": refund_amount_paise},
        )
        payment.status = PaymentStatusEnum.REFUNDED
        if order:
            order.payment_status = PaymentStatus.REFUNDED
        await db.commit()
    except Exception as exc:
        await db.rollback()
        err = quote_plus(f"Razorpay refund failed: {str(exc)}")
        return RedirectResponse(url=f"/api/v1/admin/payments/{pay_uuid}?error={err}", status_code=303)

    msg = quote_plus(f"Refund processed via Razorpay for payment {rzp_payment_id}.")
    return RedirectResponse(url=f"/api/v1/admin/payments/{pay_uuid}?notice={msg}", status_code=303)
