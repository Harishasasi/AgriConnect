import re
import uuid
from decimal import Decimal

import jinja2
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import app.models  # noqa: F401 - register all ORM models on Base.metadata
from app.database import Base, get_db
from app.main import app
from app.models.customer import Customer
from app.models.farmer import Farmer
from app.models.notification import Admin
from app.models.order import Cart, Order, OrderItem, OrderStatus, PaymentStatus
from app.models.product import Category, Product
from app.routers import admin as admin_router
from app.utils.security import get_password_hash


@pytest_asyncio.fixture
async def admin_products_env(tmp_path):
    db_path = tmp_path / "test_admin_products.db"
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )

    async def override_get_db():
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    async with session_factory() as session:
        session.add(
            Admin(
                name="System Admin",
                email="admin@agriconnect.com",
                password_hash=get_password_hash("password123"),
            )
        )
        session.add_all(
            [
                Category(name="Vegetables", icon="V", slug="vegetables"),
                Category(name="Fruits", icon="F", slug="fruits"),
            ]
        )
        await session.commit()

    app.dependency_overrides[get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            yield client, session_factory
    finally:
        app.dependency_overrides.pop(get_db, None)
        await engine.dispose()


async def _login_admin(client: AsyncClient) -> str:
    login_res = await client.post(
        "/api/v1/admin/login",
        data={"email": "admin@agriconnect.com", "password": "password123"},
        follow_redirects=False,
    )
    assert login_res.status_code == 303
    dash_res = await client.get("/api/v1/admin/")
    assert dash_res.status_code == 200
    match = re.search(r'name="csrf_token" value="([^"]+)"', dash_res.text)
    assert match
    return match.group(1)


@pytest.mark.asyncio
async def test_products_requires_authentication(admin_products_env):
    client, _ = admin_products_env
    pid = uuid.uuid4()
    for path in [
        "/api/v1/admin/products",
        "/api/v1/admin/products/new",
        f"/api/v1/admin/products/{pid}",
        f"/api/v1/admin/products/{pid}/edit",
    ]:
        res = await client.get(path, follow_redirects=False)
        assert res.status_code == 303
        assert res.headers.get("location") == "/api/v1/admin/login"

    for post_path in [
        "/api/v1/admin/products/create",
        f"/api/v1/admin/products/{pid}/edit",
        f"/api/v1/admin/products/{pid}/toggle-status",
        f"/api/v1/admin/products/{pid}/delete",
    ]:
        res = await client.post(post_path, follow_redirects=False)
        assert res.status_code == 303
        assert res.headers.get("location") == "/api/v1/admin/login"


@pytest.mark.asyncio
async def test_products_empty_state(admin_products_env):
    client, _ = admin_products_env
    await _login_admin(client)

    res = await client.get("/api/v1/admin/products")
    assert res.status_code == 200
    assert 'id="productsLoading" role="status" aria-live="polite" hidden style="display: none;"' in res.text
    assert "No products in catalog yet" in res.text


@pytest.mark.asyncio
async def test_products_list_filter_detail_crud_and_safe_delete(admin_products_env):
    client, session_factory = admin_products_env
    csrf_token = await _login_admin(client)

    async with session_factory() as session:
        cats = {c.slug: c.id for c in (await session.execute(select(Category))).scalars().all()}
        farmer = Farmer(
            name="Ramesh Patil",
            mobile="9876501111",
            email="ramesh@example.com",
            password_hash=get_password_hash("Secret123!"),
            farm_name="Patil Organic Farm",
            village="Khed",
            district="Pune",
            state="Maharashtra",
            latitude=18.6600,
            longitude=73.9200,
            is_approved=True,
            is_active=True,
        )
        customer = Customer(
            name="Priya Sharma",
            phone="9876601111",
            email="priya@example.com",
            password_hash=get_password_hash("Secret123!"),
            is_active=True,
        )
        session.add_all([farmer, customer])
        await session.flush()

        p_ordered = Product(
            farmer_id=farmer.id,
            category_id=cats["vegetables"],
            name="Fresh Tomatoes",
            description="Sun-ripened tomatoes",
            image_url="https://example.com/tomato.jpg",
            is_organic=True,
            quantity=Decimal("1.00"),
            unit="kg",
            price_per_unit=Decimal("40.00"),
            stock_available=Decimal("50.00"),
            is_active=True,
            is_approved=True,
        )
        p_unused = Product(
            farmer_id=farmer.id,
            category_id=cats["fruits"],
            name="Alphonso Mangoes",
            description="Sweet mangoes",
            image_url=None,
            is_organic=False,
            quantity=Decimal("1.00"),
            unit="kg",
            price_per_unit=Decimal("350.00"),
            stock_available=Decimal("0.00"),
            is_active=False,
            is_approved=False,
        )
        session.add_all([p_ordered, p_unused])
        await session.flush()

        order = Order(
            customer_id=customer.id,
            total_amount=Decimal("80.00"),
            delivery_charge=Decimal("30.00"),
            gst_amount=Decimal("4.00"),
            discount_amount=Decimal("0.00"),
            final_amount=Decimal("114.00"),
            delivery_address="Pune",
            status=OrderStatus.PLACED,
            payment_status=PaymentStatus.PENDING,
        )
        session.add(order)
        await session.flush()

        session.add(
            OrderItem(
                order_id=order.id,
                product_id=p_ordered.id,
                farmer_id=farmer.id,
                quantity=Decimal("2.00"),
                unit_price=Decimal("40.00"),
                subtotal=Decimal("80.00"),
            )
        )
        session.add(Cart(customer_id=customer.id, product_id=p_unused.id, quantity=Decimal("1.00")))
        await session.commit()

        farmer_id = str(farmer.id)
        veg_id = cats["vegetables"]
        fruits_id = cats["fruits"]
        p_ordered_id = str(p_ordered.id)
        p_unused_id = str(p_unused.id)

    # 1. List products (including StrictUndefined check to catch any missing template context vars)
    prev_undefined = admin_router.templates.env.undefined
    admin_router.templates.env.undefined = jinja2.StrictUndefined
    try:
        res_list = await client.get("/api/v1/admin/products")
    finally:
        admin_router.templates.env.undefined = prev_undefined
    assert res_list.status_code == 200
    assert "Total Products" in res_list.text
    assert "Fresh Tomatoes" in res_list.text
    assert "Alphonso Mangoes" in res_list.text
    assert "https://example.com/tomato.jpg" in res_list.text
    assert "Ramesh Patil" in res_list.text

    # 2. Search & Category & Status filtering
    res_q = await client.get("/api/v1/admin/products?q=Tomato")
    assert res_q.status_code == 200
    assert "Fresh Tomatoes" in res_q.text and "Alphonso Mangoes" not in res_q.text

    res_cat = await client.get(f"/api/v1/admin/products?category_id={fruits_id}")
    assert res_cat.status_code == 200
    assert "Alphonso Mangoes" in res_cat.text and "Fresh Tomatoes" not in res_cat.text

    res_oos = await client.get("/api/v1/admin/products?status=out_of_stock")
    assert res_oos.status_code == 200
    assert "Alphonso Mangoes" in res_oos.text and "Fresh Tomatoes" not in res_oos.text

    res_pending = await client.get("/api/v1/admin/products?status=pending_approval")
    assert res_pending.status_code == 200
    assert "Alphonso Mangoes" in res_pending.text and "Fresh Tomatoes" not in res_pending.text

    res_bad = await client.get("/api/v1/admin/products?category_id=abc&status=invalid")
    assert res_bad.status_code == 200
    assert "Invalid category filter" in res_bad.text

    res_empty = await client.get("/api/v1/admin/products?q=NoSuchCrop")
    assert res_empty.status_code == 200
    assert "No matching products found" in res_empty.text

    # 3. Details view & 404 handling
    res_det = await client.get(f"/api/v1/admin/products/{p_ordered_id}")
    assert res_det.status_code == 200
    assert 'id="productDetailLoading" role="status" aria-live="polite" hidden style="display: none;"' in res_det.text
    assert "Fresh Tomatoes" in res_det.text
    assert "Patil Organic Farm" in res_det.text
    assert "80.00" in res_det.text

    res_det_no_img = await client.get(f"/api/v1/admin/products/{p_unused_id}")
    assert res_det_no_img.status_code == 200
    assert "No product image uploaded" in res_det_no_img.text

    assert (await client.get("/api/v1/admin/products/bad-uuid")).status_code == 404
    assert (await client.get(f"/api/v1/admin/products/{uuid.uuid4()}")).status_code == 404

    # 4. Create product (validation error + success + CSRF)
    res_new_page = await client.get("/api/v1/admin/products/new")
    assert res_new_page.status_code == 200
    assert 'id="productFormLoading"' in res_new_page.text

    assert (
        await client.post("/api/v1/admin/products/create", data={"name": "Bad"}, follow_redirects=False)
    ).status_code == 403

    res_invalid_create = await client.post(
        "/api/v1/admin/products/create",
        data={
            "csrf_token": csrf_token,
            "name": "Bad Price",
            "farmer_id": farmer_id,
            "category_id": str(veg_id),
            "unit": "kg",
            "price_per_unit": "-5",
            "quantity": "1",
            "stock_available": "10",
            "delivery_radius_km": "20",
        },
    )
    assert res_invalid_create.status_code == 400
    assert "Price per unit must be greater than 0" in res_invalid_create.text

    res_create = await client.post(
        "/api/v1/admin/products/create",
        data={
            "csrf_token": csrf_token,
            "name": "Fresh Spinach",
            "farmer_id": farmer_id,
            "category_id": str(veg_id),
            "description": "Tender spinach",
            "unit": "kg",
            "price_per_unit": "30.00",
            "quantity": "1.00",
            "stock_available": "25.00",
            "delivery_radius_km": "25",
            "harvest_date": "2026-12-10",
            "expiry_date": "2026-12-15",
            "image_url": "https://example.com/spinach.jpg",
            "is_organic": "true",
            "is_active": "true",
            "is_approved": "true",
        },
        follow_redirects=False,
    )
    assert res_create.status_code == 303
    created_loc = res_create.headers.get("location", "")
    assert "/api/v1/admin/products/" in created_loc
    created_id = created_loc.split("/products/")[1].split("?")[0]

    async with session_factory() as session:
        created_prod = (
            await session.execute(select(Product).where(Product.id == uuid.UUID(created_id)))
        ).scalar_one()
        assert created_prod.name == "Fresh Spinach"
        assert float(created_prod.latitude) == pytest.approx(18.6600)

    # 5. Edit product
    res_edit_page = await client.get(f"/api/v1/admin/products/{created_id}/edit")
    assert res_edit_page.status_code == 200
    assert "Fresh Spinach" in res_edit_page.text

    res_edit_post = await client.post(
        f"/api/v1/admin/products/{created_id}/edit",
        data={
            "csrf_token": csrf_token,
            "name": "Organic Fresh Spinach",
            "farmer_id": farmer_id,
            "category_id": str(veg_id),
            "description": "Updated spinach",
            "unit": "kg",
            "price_per_unit": "35.00",
            "quantity": "1.00",
            "stock_available": "30.00",
            "delivery_radius_km": "30",
            "is_organic": "true",
            "is_active": "true",
            "is_approved": "true",
        },
        follow_redirects=False,
    )
    assert res_edit_post.status_code == 303

    async with session_factory() as session:
        updated_prod = (
            await session.execute(select(Product).where(Product.id == uuid.UUID(created_id)))
        ).scalar_one()
        assert updated_prod.name == "Organic Fresh Spinach"
        assert float(updated_prod.price_per_unit) == 35.0

    # 6. Toggle status (CSRF + DB persistence)
    assert (
        await client.post(f"/api/v1/admin/products/{created_id}/toggle-status", follow_redirects=False)
    ).status_code == 403

    res_toggle = await client.post(
        f"/api/v1/admin/products/{created_id}/toggle-status",
        data={"csrf_token": csrf_token, "next_page": "detail"},
        follow_redirects=False,
    )
    assert res_toggle.status_code == 303
    async with session_factory() as session:
        toggled = (
            await session.execute(select(Product).where(Product.id == uuid.UUID(created_id)))
        ).scalar_one()
        assert toggled.is_active is False

    # 7. Safe delete: referenced product blocked, unreferenced product deleted
    assert (
        await client.post(f"/api/v1/admin/products/{p_ordered_id}/delete", follow_redirects=False)
    ).status_code == 403

    res_del_ref = await client.post(
        f"/api/v1/admin/products/{p_ordered_id}/delete",
        data={"csrf_token": csrf_token, "next_page": "detail"},
        follow_redirects=False,
    )
    assert res_del_ref.status_code == 303
    assert "error=" in res_del_ref.headers.get("location", "")
    async with session_factory() as session:
        still_there = (
            await session.execute(select(Product).where(Product.id == uuid.UUID(p_ordered_id)))
        ).scalar_one_or_none()
        assert still_there is not None

    res_del_unused = await client.post(
        f"/api/v1/admin/products/{p_unused_id}/delete",
        data={"csrf_token": csrf_token, "next_page": "list"},
        follow_redirects=False,
    )
    assert res_del_unused.status_code == 303
    assert "notice=" in res_del_unused.headers.get("location", "")
    async with session_factory() as session:
        gone = (
            await session.execute(select(Product).where(Product.id == uuid.UUID(p_unused_id)))
        ).scalar_one_or_none()
        assert gone is None

    # 8. Regression check across Dashboard, Farmers, Customers, Orders, Reports
    for path in [
        "/api/v1/admin/",
        "/api/v1/admin/farmers",
        "/api/v1/admin/customers",
        "/api/v1/admin/orders",
        "/api/v1/admin/reports",
        "/api/v1/admin/reports/export",
        "/api/v1/admin/payments",
    ]:
        res = await client.get(path)
        assert res.status_code == 200, f"{path} failed with {res.status_code}"
