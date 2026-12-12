import re
import uuid
from decimal import Decimal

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
from app.models.order import Order, OrderStatus, PaymentStatus
from app.utils.security import get_password_hash


@pytest_asyncio.fixture
async def admin_test_env(tmp_path):
    db_path = tmp_path / "test_admin_customers.db"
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
async def test_customers_requires_authentication(admin_test_env):
    client, _ = admin_test_env
    for path in [
        "/api/v1/admin/customers",
        f"/api/v1/admin/customers/{uuid.uuid4()}",
    ]:
        res = await client.get(path, follow_redirects=False)
        assert res.status_code == 303
        assert res.headers.get("location") == "/api/v1/admin/login"

    post_res = await client.post(
        f"/api/v1/admin/customers/{uuid.uuid4()}/toggle-status",
        follow_redirects=False,
    )
    assert post_res.status_code == 303
    assert post_res.headers.get("location") == "/api/v1/admin/login"


@pytest.mark.asyncio
async def test_customers_empty_state(admin_test_env):
    client, _ = admin_test_env
    await _login_admin(client)

    res = await client.get("/api/v1/admin/customers")
    assert res.status_code == 200
    assert "No customers registered yet" in res.text


@pytest.mark.asyncio
async def test_customers_list_search_filter_and_details(admin_test_env):
    client, session_factory = admin_test_env
    csrf_token = await _login_admin(client)

    async with session_factory() as session:
        c1 = Customer(
            name="Priya Sharma",
            phone="9876601111",
            email="priya@example.com",
            password_hash=get_password_hash("Secret123!"),
            address="12 MG Road, Pune",
            pincode="411001",
            latitude=18.5204,
            longitude=73.8567,
            is_active=True,
        )
        c2 = Customer(
            name="Arjun Kumar",
            phone="9876602222",
            email="arjun@example.com",
            password_hash=get_password_hash("Secret123!"),
            address=None,
            pincode=None,
            is_active=False,
        )
        session.add_all([c1, c2])
        await session.flush()

        session.add(
            Order(
                customer_id=c1.id,
                total_amount=Decimal("250.00"),
                delivery_charge=Decimal("30.00"),
                gst_amount=Decimal("12.50"),
                discount_amount=Decimal("0.00"),
                final_amount=Decimal("292.50"),
                delivery_address="12 MG Road, Pune",
                status=OrderStatus.PLACED,
                payment_status=PaymentStatus.PENDING,
            )
        )
        await session.commit()
        c1_id = str(c1.id)
        c2_id = str(c2.id)

    # List all customers
    res_all = await client.get("/api/v1/admin/customers")
    assert res_all.status_code == 200
    assert 'id="customersLoading" role="status" aria-live="polite" hidden style="display: none;"' in res_all.text
    assert "Priya Sharma" in res_all.text
    assert "priya@example.com" in res_all.text
    assert "9876601111" in res_all.text
    assert "292.50" in res_all.text
    assert "Arjun Kumar" in res_all.text

    # Search by name, phone, and pincode
    for query in ["Priya", "9876601111", "411001"]:
        res_search = await client.get(f"/api/v1/admin/customers?q={query}")
        assert res_search.status_code == 200
        assert "Priya Sharma" in res_search.text
        assert "Arjun Kumar" not in res_search.text

    # Search with no matches shows empty search state
    res_none = await client.get("/api/v1/admin/customers?q=NoSuchPerson")
    assert res_none.status_code == 200
    assert "No matching customers found" in res_none.text

    # Status filter
    res_active = await client.get("/api/v1/admin/customers?status=active")
    assert res_active.status_code == 200
    assert "Priya Sharma" in res_active.text
    assert "Arjun Kumar" not in res_active.text

    res_inactive = await client.get("/api/v1/admin/customers?status=inactive")
    assert res_inactive.status_code == 200
    assert "Arjun Kumar" in res_inactive.text
    assert "Priya Sharma" not in res_inactive.text

    # Invalid status filter shows error banner gracefully
    res_bad_status = await client.get("/api/v1/admin/customers?status=bogus")
    assert res_bad_status.status_code == 200
    assert "Invalid status filter" in res_bad_status.text

    # Customer details view (with order)
    res_detail = await client.get(f"/api/v1/admin/customers/{c1_id}")
    assert res_detail.status_code == 200
    assert 'id="detailLoading" role="status" aria-live="polite" hidden style="display: none;"' in res_detail.text
    assert "Priya Sharma" in res_detail.text
    assert "12 MG Road, Pune" in res_detail.text
    assert "411001" in res_detail.text
    assert "292.50" in res_detail.text

    # Customer details view (without orders)
    res_detail_empty = await client.get(f"/api/v1/admin/customers/{c2_id}")
    assert res_detail_empty.status_code == 200
    assert "Arjun Kumar" in res_detail_empty.text
    assert "No orders placed yet" in res_detail_empty.text

    # Invalid or missing customer ID returns 404 error state
    res_bad_id = await client.get("/api/v1/admin/customers/not-a-uuid")
    assert res_bad_id.status_code == 404
    assert "Invalid customer ID format" in res_bad_id.text

    res_missing = await client.get(f"/api/v1/admin/customers/{uuid.uuid4()}")
    assert res_missing.status_code == 404
    assert "Customer account not found" in res_missing.text

    # Toggle status rejects missing/invalid CSRF
    res_no_csrf = await client.post(
        f"/api/v1/admin/customers/{c1_id}/toggle-status",
        follow_redirects=False,
    )
    assert res_no_csrf.status_code == 403

    # Toggle status succeeds with valid CSRF (True -> False -> True)
    res_deact = await client.post(
        f"/api/v1/admin/customers/{c1_id}/toggle-status",
        data={"csrf_token": csrf_token, "next_page": "detail"},
        follow_redirects=False,
    )
    assert res_deact.status_code == 303
    assert f"/api/v1/admin/customers/{c1_id}?notice=" in res_deact.headers.get("location", "")

    async with session_factory() as session:
        c1_db = (await session.execute(select(Customer).where(Customer.id == uuid.UUID(c1_id)))).scalar_one()
        assert c1_db.is_active is False

    res_act = await client.post(
        f"/api/v1/admin/customers/{c1_id}/toggle-status",
        data={"csrf_token": csrf_token, "next_page": "list", "q": "Priya", "status_filter": ""},
        follow_redirects=False,
    )
    assert res_act.status_code == 303
    assert "/api/v1/admin/customers?notice=" in res_act.headers.get("location", "")

    async with session_factory() as session:
        c1_db = (await session.execute(select(Customer).where(Customer.id == uuid.UUID(c1_id)))).scalar_one()
        assert c1_db.is_active is True


@pytest.mark.asyncio
async def test_existing_admin_pages_unaffected(admin_test_env):
    client, session_factory = admin_test_env
    await _login_admin(client)

    async with session_factory() as session:
        session.add(
            Farmer(
                name="Demo Farmer",
                mobile="9876543210",
                email="demo_farmer@example.com",
                password_hash=get_password_hash("Secret123!"),
                aadhaar_number="123456789012",
                is_approved=True,
                is_active=True,
            )
        )
        await session.commit()

    for path in [
        "/api/v1/admin/",
        "/api/v1/admin/farmers",
        "/api/v1/admin/orders",
        "/api/v1/admin/reports",
        "/api/v1/admin/reports/export",
        "/api/v1/admin/products",
        "/api/v1/admin/payments",
    ]:
        res = await client.get(path)
        assert res.status_code == 200, f"{path} failed with {res.status_code}"
