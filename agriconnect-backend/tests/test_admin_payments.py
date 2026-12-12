import re
import uuid
from datetime import datetime, timezone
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
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.models.payment import Payment, PaymentMethod, PaymentStatusEnum
from app.models.product import Category, Product
from app.routers import admin as admin_router
from app.routers import payments as payments_router
from app.utils.security import create_access_token, get_password_hash


@pytest_asyncio.fixture
async def admin_payments_env(tmp_path):
    db_path = tmp_path / "test_admin_payments.db"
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
async def test_payments_requires_authentication(admin_payments_env):
    client, _ = admin_payments_env
    pid = uuid.uuid4()
    for path in ["/api/v1/admin/payments", f"/api/v1/admin/payments/{pid}"]:
        res = await client.get(path, follow_redirects=False)
        assert res.status_code == 303
        assert res.headers.get("location") == "/api/v1/admin/login"

    post_res = await client.post(f"/api/v1/admin/payments/{pid}/refund", follow_redirects=False)
    assert post_res.status_code == 303
    assert post_res.headers.get("location") == "/api/v1/admin/login"


@pytest.mark.asyncio
async def test_payments_empty_state(admin_payments_env):
    client, _ = admin_payments_env
    await _login_admin(client)

    res = await client.get("/api/v1/admin/payments")
    assert res.status_code == 200
    assert 'id="paymentsLoading" role="status" aria-live="polite" hidden style="display: none;"' in res.text
    assert "No payment records yet" in res.text


@pytest.mark.asyncio
async def test_get_admin_payments_renders_with_strict_undefined(admin_payments_env):
    client, session_factory = admin_payments_env
    await _login_admin(client)

    async with session_factory() as session:
        customer = Customer(
            name="Regression Customer",
            phone="9876604444",
            email="regression_pay@example.com",
            password_hash=get_password_hash("Secret123!"),
            is_active=True,
        )
        session.add(customer)
        await session.flush()

        o1 = Order(
            customer_id=customer.id,
            total_amount=Decimal("6000.00"),
            delivery_charge=Decimal("0.00"),
            gst_amount=Decimal("300.00"),
            discount_amount=Decimal("0.00"),
            final_amount=Decimal("6300.00"),
            delivery_address="Pune",
            status=OrderStatus.PACKED,
            payment_status=PaymentStatus.PENDING,
        )
        o2 = Order(
            customer_id=customer.id,
            total_amount=Decimal("500.00"),
            delivery_charge=Decimal("0.00"),
            gst_amount=Decimal("25.00"),
            discount_amount=Decimal("0.00"),
            final_amount=Decimal("525.00"),
            delivery_address="Pune",
            status=OrderStatus.CANCELLED,
            payment_status=PaymentStatus.FAILED,
        )
        session.add_all([o1, o2])
        await session.flush()

        session.add_all(
            [
                Payment(
                    order_id=o1.id,
                    razorpay_order_id="test_order_reg_1",
                    razorpay_payment_id=None,
                    method=None,
                    amount=Decimal("6300.00"),
                    status=PaymentStatusEnum.PENDING,
                    paid_at=None,
                ),
                Payment(
                    order_id=o2.id,
                    razorpay_order_id="order_reg_2",
                    razorpay_payment_id="pay_reg_fail_2",
                    method=PaymentMethod.CARD,
                    amount=Decimal("525.00"),
                    status=PaymentStatusEnum.FAILED,
                    paid_at=None,
                ),
            ]
        )
        await session.commit()

    prev_undefined = admin_router.templates.env.undefined
    admin_router.templates.env.undefined = jinja2.StrictUndefined
    try:
        res = await client.get("/api/v1/admin/payments")
    finally:
        admin_router.templates.env.undefined = prev_undefined

    assert res.status_code == 200
    assert "Total Payments" in res.text
    assert "Successful Volume" in res.text
    assert "Pending Payments" in res.text
    assert "Failed / Refunded" in res.text
    assert "Showing 2 of 2 payment record(s)" in res.text
    assert "test_order_reg_1" in res.text
    assert "pay_reg_fail_2" in res.text
    assert "Not set" in res.text


@pytest.mark.asyncio
async def test_payments_list_filter_detail_and_safe_refund(admin_payments_env, monkeypatch):
    client, session_factory = admin_payments_env
    csrf_token = await _login_admin(client)

    async with session_factory() as session:
        cat = Category(name="Vegetables", icon="V", slug="vegetables")
        farmer = Farmer(
            name="Ramesh Patil",
            mobile="9876501111",
            email="ramesh@example.com",
            password_hash=get_password_hash("Secret123!"),
            is_approved=True,
            is_active=True,
        )
        c1 = Customer(
            name="Priya Sharma",
            phone="9876601111",
            email="priya@example.com",
            password_hash=get_password_hash("Secret123!"),
            is_active=True,
        )
        c2 = Customer(
            name="Arjun Kumar",
            phone="9876602222",
            email="arjun@example.com",
            password_hash=get_password_hash("Secret123!"),
            is_active=True,
        )
        session.add_all([cat, farmer, c1, c2])
        await session.flush()

        prod = Product(
            farmer_id=farmer.id,
            category_id=cat.id,
            name="Fresh Tomatoes",
            quantity=Decimal("1.00"),
            unit="kg",
            price_per_unit=Decimal("50.00"),
            stock_available=Decimal("100.00"),
            is_active=True,
            is_approved=True,
        )
        session.add(prod)
        await session.flush()

        o_success = Order(
            customer_id=c1.id,
            total_amount=Decimal("200.00"),
            delivery_charge=Decimal("30.00"),
            gst_amount=Decimal("10.00"),
            discount_amount=Decimal("0.00"),
            final_amount=Decimal("240.00"),
            delivery_address="12 MG Road, Pune",
            status=OrderStatus.PREPARING,
            payment_status=PaymentStatus.SUCCESS,
        )
        o_pending = Order(
            customer_id=c2.id,
            total_amount=Decimal("100.00"),
            delivery_charge=Decimal("30.00"),
            gst_amount=Decimal("5.00"),
            discount_amount=Decimal("0.00"),
            final_amount=Decimal("135.00"),
            delivery_address="45 FC Road, Pune",
            status=OrderStatus.PLACED,
            payment_status=PaymentStatus.PENDING,
        )
        o_no_tx = Order(
            customer_id=c2.id,
            total_amount=Decimal("150.00"),
            delivery_charge=Decimal("0.00"),
            gst_amount=Decimal("7.50"),
            discount_amount=Decimal("0.00"),
            final_amount=Decimal("157.50"),
            delivery_address="45 FC Road, Pune",
            status=OrderStatus.PREPARING,
            payment_status=PaymentStatus.SUCCESS,
        )
        session.add_all([o_success, o_pending, o_no_tx])
        await session.flush()

        session.add(
            OrderItem(
                order_id=o_success.id,
                product_id=prod.id,
                farmer_id=farmer.id,
                quantity=Decimal("4.00"),
                unit_price=Decimal("50.00"),
                subtotal=Decimal("200.00"),
            )
        )

        p_success = Payment(
            order_id=o_success.id,
            razorpay_order_id="order_RZP_SUCCESS_01",
            razorpay_payment_id="pay_RZP_TX_9991",
            method=PaymentMethod.UPI,
            amount=Decimal("240.00"),
            status=PaymentStatusEnum.SUCCESS,
            paid_at=datetime.now(timezone.utc),
        )
        p_pending = Payment(
            order_id=o_pending.id,
            razorpay_order_id="test_order_abc123",
            razorpay_payment_id=None,
            method=None,
            amount=Decimal("135.00"),
            status=PaymentStatusEnum.PENDING,
        )
        p_no_tx = Payment(
            order_id=o_no_tx.id,
            razorpay_order_id="order_RZP_NOTX_02",
            razorpay_payment_id=None,
            method=PaymentMethod.CARD,
            amount=Decimal("157.50"),
            status=PaymentStatusEnum.SUCCESS,
        )
        session.add_all([p_success, p_pending, p_no_tx])
        await session.commit()

        p_success_id = str(p_success.id)
        p_pending_id = str(p_pending.id)
        p_no_tx_id = str(p_no_tx.id)
        o_success_id = str(o_success.id)
        c1_id = str(c1.id)

    # 1. List payments with StrictUndefined enabled
    prev_undefined = admin_router.templates.env.undefined
    admin_router.templates.env.undefined = jinja2.StrictUndefined
    try:
        res_list = await client.get("/api/v1/admin/payments")
        res_det = await client.get(f"/api/v1/admin/payments/{p_success_id}")
    finally:
        admin_router.templates.env.undefined = prev_undefined

    assert res_list.status_code == 200
    assert "pay_RZP_TX_9991" in res_list.text
    assert "test_order_abc123" in res_list.text
    assert "Priya Sharma" in res_list.text
    assert "Arjun Kumar" in res_list.text
    assert "240.00" in res_list.text
    assert "135.00" in res_list.text

    assert res_det.status_code == 200
    assert 'id="paymentDetailLoading" role="status" aria-live="polite" hidden style="display: none;"' in res_det.text
    assert "pay_RZP_TX_9991" in res_det.text
    assert "order_RZP_SUCCESS_01" in res_det.text
    assert "Fresh Tomatoes" in res_det.text
    assert "12 MG Road, Pune" in res_det.text

    # 2. Search & filters
    for query in ["pay_RZP_TX_9991", "Priya", o_success_id]:
        res_q = await client.get(f"/api/v1/admin/payments?q={query}")
        assert res_q.status_code == 200
        assert "pay_RZP_TX_9991" in res_q.text
        assert "test_order_abc123" not in res_q.text

    res_status = await client.get("/api/v1/admin/payments?status=pending")
    assert res_status.status_code == 200
    assert "test_order_abc123" in res_status.text
    assert "pay_RZP_TX_9991" not in res_status.text

    res_method = await client.get("/api/v1/admin/payments?method=upi")
    assert res_method.status_code == 200
    assert "pay_RZP_TX_9991" in res_method.text
    assert "test_order_abc123" not in res_method.text

    res_bad = await client.get("/api/v1/admin/payments?status=bogus&method=crypto")
    assert res_bad.status_code == 200
    assert "Invalid payment status filter" in res_bad.text

    res_empty = await client.get("/api/v1/admin/payments?q=NoSuchTx")
    assert res_empty.status_code == 200
    assert "No matching payments found" in res_empty.text

    # 3. 404 detail states
    assert (await client.get("/api/v1/admin/payments/bad-uuid")).status_code == 404
    assert (await client.get(f"/api/v1/admin/payments/{uuid.uuid4()}")).status_code == 404

    # 4. Refund safety & CSRF checks (never call real Razorpay!)
    assert (
        await client.post(f"/api/v1/admin/payments/{p_success_id}/refund", follow_redirects=False)
    ).status_code == 403

    refund_calls = []

    class FakeRazorpayPaymentAPI:
        def refund(self, payment_id, payload):
            refund_calls.append((payment_id, payload))
            return {"id": "rfnd_mock_123"}

    class FakeRazorpayClient:
        def __init__(self, auth):
            self.auth = auth
            self.payment = FakeRazorpayPaymentAPI()

    monkeypatch.setattr(admin_router.razorpay, "Client", FakeRazorpayClient)

    # Pending payment cannot be refunded
    res_pend_ref = await client.post(
        f"/api/v1/admin/payments/{p_pending_id}/refund",
        data={"csrf_token": csrf_token},
        follow_redirects=False,
    )
    assert res_pend_ref.status_code == 303
    assert "error=" in res_pend_ref.headers.get("location", "")
    assert len(refund_calls) == 0

    # Success payment without razorpay_payment_id cannot be refunded
    res_notx_ref = await client.post(
        f"/api/v1/admin/payments/{p_no_tx_id}/refund",
        data={"csrf_token": csrf_token},
        follow_redirects=False,
    )
    assert res_notx_ref.status_code == 303
    assert "error=" in res_notx_ref.headers.get("location", "")
    assert len(refund_calls) == 0

    # Placeholder Razorpay credentials block refund call
    monkeypatch.setattr(admin_router.settings, "RAZORPAY_KEY_ID", "rzp_test_xxxxxxxxxxxx")
    monkeypatch.setattr(admin_router.settings, "RAZORPAY_KEY_SECRET", "xxxxxxxxxxxxxxxxxxxx")
    res_unconf_ref = await client.post(
        f"/api/v1/admin/payments/{p_success_id}/refund",
        data={"csrf_token": csrf_token},
        follow_redirects=False,
    )
    assert res_unconf_ref.status_code == 303
    assert "error=" in res_unconf_ref.headers.get("location", "")
    assert len(refund_calls) == 0

    # When Razorpay gateway raises an error, neither Payment.status nor Order.payment_status changes
    class FailingRazorpayPaymentAPI:
        def refund(self, payment_id, payload):
            raise RuntimeError("Gateway timeout")

    class FailingRazorpayClient:
        def __init__(self, auth):
            self.payment = FailingRazorpayPaymentAPI()

    monkeypatch.setattr(admin_router.settings, "RAZORPAY_KEY_ID", "rzp_test_mock_real_id")
    monkeypatch.setattr(admin_router.settings, "RAZORPAY_KEY_SECRET", "mock_secret_value")
    monkeypatch.setattr(admin_router.razorpay, "Client", FailingRazorpayClient)
    res_fail_ref = await client.post(
        f"/api/v1/admin/payments/{p_success_id}/refund",
        data={"csrf_token": csrf_token},
        follow_redirects=False,
    )
    assert res_fail_ref.status_code == 303
    assert "error=" in res_fail_ref.headers.get("location", "")
    async with session_factory() as session:
        p_unchanged = (
            await session.execute(select(Payment).where(Payment.id == uuid.UUID(p_success_id)))
        ).scalar_one()
        o_unchanged = (
            await session.execute(select(Order).where(Order.id == uuid.UUID(o_success_id)))
        ).scalar_one()
        assert p_unchanged.status == PaymentStatusEnum.SUCCESS
        assert o_unchanged.payment_status == PaymentStatus.SUCCESS

    # With mocked non-placeholder keys + mocked Razorpay client, refund updates both Payment and Order to REFUNDED
    monkeypatch.setattr(admin_router.razorpay, "Client", FakeRazorpayClient)
    res_ok_ref = await client.post(
        f"/api/v1/admin/payments/{p_success_id}/refund",
        data={"csrf_token": csrf_token},
        follow_redirects=False,
    )
    assert res_ok_ref.status_code == 303
    assert "notice=" in res_ok_ref.headers.get("location", "")
    assert refund_calls == [("pay_RZP_TX_9991", {"amount": 24000})]

    async with session_factory() as session:
        refreshed = (
            await session.execute(select(Payment).where(Payment.id == uuid.UUID(p_success_id)))
        ).scalar_one()
        refreshed_order = (
            await session.execute(select(Order).where(Order.id == uuid.UUID(o_success_id)))
        ).scalar_one()
        assert refreshed.status == PaymentStatusEnum.REFUNDED
        assert refreshed_order.payment_status == PaymentStatus.REFUNDED

    # Refunded badge displays accurately across Orders, Payment Details, and Customer Details
    res_orders_page = await client.get("/api/v1/admin/orders")
    assert res_orders_page.status_code == 200
    assert "badge-info" in res_orders_page.text and "refunded" in res_orders_page.text

    res_pay_det_after = await client.get(f"/api/v1/admin/payments/{p_success_id}")
    assert res_pay_det_after.status_code == 200
    assert "badge-info" in res_pay_det_after.text and "refunded" in res_pay_det_after.text

    res_cust_det_after = await client.get(f"/api/v1/admin/customers/{c1_id}")
    assert res_cust_det_after.status_code == 200
    assert "badge-info" in res_cust_det_after.text and "refunded" in res_cust_det_after.text

    # 5. Regression check across all completed Admin Panel modules
    for path in [
        "/api/v1/admin/",
        "/api/v1/admin/farmers",
        "/api/v1/admin/customers",
        "/api/v1/admin/products",
        "/api/v1/admin/orders",
        "/api/v1/admin/reports",
        "/api/v1/admin/reports/export",
    ]:
        res = await client.get(path)
        assert res.status_code == 200, f"{path} failed with {res.status_code}"


@pytest.mark.asyncio
async def test_api_refund_updates_payment_and_order_atomically(admin_payments_env, monkeypatch):
    client, session_factory = admin_payments_env

    async with session_factory() as session:
        admin = (await session.execute(select(Admin))).scalar_one()
        customer = Customer(
            name="API Refund Customer",
            phone="9876603333",
            email="api_refund@example.com",
            password_hash=get_password_hash("Secret123!"),
            is_active=True,
        )
        session.add(customer)
        await session.flush()

        order = Order(
            customer_id=customer.id,
            total_amount=Decimal("100.00"),
            delivery_charge=Decimal("0.00"),
            gst_amount=Decimal("5.00"),
            discount_amount=Decimal("0.00"),
            final_amount=Decimal("105.00"),
            delivery_address="Pune",
            status=OrderStatus.PREPARING,
            payment_status=PaymentStatus.SUCCESS,
        )
        session.add(order)
        await session.flush()

        payment = Payment(
            order_id=order.id,
            razorpay_order_id="order_API_RZP_1",
            razorpay_payment_id="pay_API_RZP_1",
            method=PaymentMethod.UPI,
            amount=Decimal("105.00"),
            status=PaymentStatusEnum.SUCCESS,
        )
        session.add(payment)
        await session.commit()

        admin_token = create_access_token({"sub": str(admin.id), "role": "admin", "name": admin.name})
        payment_id = str(payment.id)
        order_id = str(order.id)

    headers = {"Authorization": f"Bearer {admin_token}"}
    monkeypatch.setattr(payments_router.settings, "RAZORPAY_KEY_ID", "rzp_test_mock_real_id")
    monkeypatch.setattr(payments_router.settings, "RAZORPAY_KEY_SECRET", "mock_secret_value")

    # 1. Failed Razorpay refund leaves both statuses SUCCESS
    class FailingAPI:
        def refund(self, pid, payload):
            raise RuntimeError("Razorpay error")

    class FailingClient:
        def __init__(self, auth):
            self.payment = FailingAPI()

    monkeypatch.setattr(payments_router.razorpay, "Client", FailingClient)
    res_fail = await client.post(f"/api/v1/payments/{payment_id}/refund", headers=headers)
    assert res_fail.status_code == 500

    async with session_factory() as session:
        p_db = (await session.execute(select(Payment).where(Payment.id == uuid.UUID(payment_id)))).scalar_one()
        o_db = (await session.execute(select(Order).where(Order.id == uuid.UUID(order_id)))).scalar_one()
        assert p_db.status == PaymentStatusEnum.SUCCESS
        assert o_db.payment_status == PaymentStatus.SUCCESS

    # 2. Successful Razorpay refund updates both statuses to REFUNDED
    api_calls = []

    class SuccessAPI:
        def refund(self, pid, payload):
            api_calls.append((pid, payload))
            return {"id": "rfnd_api_123"}

    class SuccessClient:
        def __init__(self, auth):
            self.payment = SuccessAPI()

    monkeypatch.setattr(payments_router.razorpay, "Client", SuccessClient)
    res_ok = await client.post(f"/api/v1/payments/{payment_id}/refund", headers=headers)
    assert res_ok.status_code == 200
    assert res_ok.json()["success"] is True
    assert api_calls == [("pay_API_RZP_1", {"amount": 10500})]

    async with session_factory() as session:
        p_db = (await session.execute(select(Payment).where(Payment.id == uuid.UUID(payment_id)))).scalar_one()
        o_db = (await session.execute(select(Order).where(Order.id == uuid.UUID(order_id)))).scalar_one()
        assert p_db.status == PaymentStatusEnum.REFUNDED
        assert o_db.payment_status == PaymentStatus.REFUNDED
