from __future__ import annotations

import asyncio
import math
import re
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, AsyncIterator, Dict

from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import app.models  # noqa: F401 - register all SQLAlchemy models
from app.database import Base, get_db
from app.main import app
from app.models.customer import Customer
from app.models.farmer import Farmer
from app.models.notification import Admin
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.models.payment import Payment, PaymentMethod, PaymentStatusEnum
from app.models.product import Category, Product
from app.utils.security import create_access_token, get_password_hash


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent
ANDROID_DIR = PROJECT_ROOT / "agriconnect-android"

TEST_ADMIN_EMAIL = "admin@agriconnect.com"
TEST_PASSWORD = "TestPassword@123"
# Hash once per test process so 500-case suites execute in seconds instead of minutes
PREHASHED_TEST_PASSWORD = get_password_hash(TEST_PASSWORD)


def _sqlite_haversine_km(lat1, lon1, lat2, lon2):
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return 9999.0
    radius_km = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius_km * c


def register_sqlite_math_functions(engine) -> None:
    @event.listens_for(engine.sync_engine, "connect")
    def _on_connect(dbapi_connection, _connection_record):
        dbapi_connection.create_function("haversine_km", 4, _sqlite_haversine_km)
        dbapi_connection.create_function("cos", 1, math.cos)
        dbapi_connection.create_function("radians", 1, math.radians)


async def _seed_session_factory(session_factory) -> Dict[str, Any]:
    async with session_factory() as session:
        admin_user = Admin(
            name="System Admin",
            email=TEST_ADMIN_EMAIL,
            password_hash=PREHASHED_TEST_PASSWORD,
        )
        farmer_user = Farmer(
            id=uuid.uuid4(),
            name="Ramesh Kumar",
            mobile="9876543210",
            email="farmer@agriconnect.com",
            password_hash=PREHASHED_TEST_PASSWORD,
            farm_name="Green Valley Organic Farm",
            farm_address="Plot 14, Baramati Road",
            village="Baramati",
            district="Pune",
            state="Maharashtra",
            pincode="413102",
            latitude=18.1517,
            longitude=74.5777,
            aadhaar_number="123456789012",
            bank_account="9182736455",
            ifsc_code="SBIN0001234",
            upi_id="ramesh@upi",
            is_approved=True,
            is_active=True,
        )
        customer_user = Customer(
            id=uuid.uuid4(),
            name="Anita Sharma",
            phone="9876500001",
            email="customer@agriconnect.com",
            password_hash=PREHASHED_TEST_PASSWORD,
            address="Flat 402, Kothrud, Pune",
            pincode="411038",
            latitude=18.5074,
            longitude=73.8077,
            is_active=True,
        )
        cat_veg = Category(name="Vegetables", icon="🥬", slug="vegetables")
        cat_fruit = Category(name="Fruits", icon="🍎", slug="fruits")
        cat_grain = Category(name="Grains", icon="🌾", slug="grains")
        cat_dairy = Category(name="Dairy", icon="🥛", slug="dairy")
        session.add_all([admin_user, farmer_user, customer_user, cat_veg, cat_fruit, cat_grain, cat_dairy])
        await session.flush()

        prod_tomato = Product(
            id=uuid.uuid4(),
            farmer_id=farmer_user.id,
            category_id=cat_veg.id,
            name="Organic Red Tomatoes",
            description="Fresh vine-ripened tomatoes harvested daily",
            is_organic=True,
            quantity=1.0,
            unit="kg",
            price_per_unit=Decimal("45.00"),
            stock_available=Decimal("120.00"),
            delivery_radius_km=50,
            latitude=18.1517,
            longitude=74.5777,
            is_active=True,
            is_approved=True,
        )
        prod_mango = Product(
            id=uuid.uuid4(),
            farmer_id=farmer_user.id,
            category_id=cat_fruit.id,
            name="Alphonso Mangoes",
            description="Naturally ripened Ratnagiri mangoes",
            is_organic=True,
            quantity=1.0,
            unit="kg",
            price_per_unit=Decimal("280.00"),
            stock_available=Decimal("60.00"),
            delivery_radius_km=50,
            latitude=18.1517,
            longitude=74.5777,
            is_active=True,
            is_approved=True,
        )
        session.add_all([prod_tomato, prod_mango])
        await session.flush()

        order = Order(
            id=uuid.uuid4(),
            customer_id=customer_user.id,
            total_amount=Decimal("450.00"),
            delivery_charge=Decimal("30.00"),
            gst_amount=Decimal("22.50"),
            discount_amount=Decimal("0.00"),
            final_amount=Decimal("502.50"),
            delivery_address="Flat 402, Kothrud, Pune",
            delivery_latitude=18.5074,
            delivery_longitude=73.8077,
            status=OrderStatus.PREPARING,
            payment_status=PaymentStatus.SUCCESS,
        )
        session.add(order)
        await session.flush()

        order_item = OrderItem(
            id=uuid.uuid4(),
            order_id=order.id,
            product_id=prod_tomato.id,
            farmer_id=farmer_user.id,
            quantity=Decimal("10.00"),
            unit_price=Decimal("45.00"),
            subtotal=Decimal("450.00"),
        )
        payment = Payment(
            id=uuid.uuid4(),
            order_id=order.id,
            razorpay_order_id="order_seed_001",
            razorpay_payment_id="pay_seed_001",
            method=PaymentMethod.UPI,
            amount=Decimal("502.50"),
            status=PaymentStatusEnum.SUCCESS,
            paid_at=datetime.now(timezone.utc),
        )
        session.add_all([order_item, payment])
        await session.commit()

        return {
            "admin_id": admin_user.id,
            "farmer_id": farmer_user.id,
            "customer_id": customer_user.id,
            "category_ids": [cat_veg.id, cat_fruit.id, cat_grain.id, cat_dairy.id],
            "product_ids": [prod_tomato.id, prod_mango.id],
            "order_id": order.id,
            "payment_id": payment.id,
            "farmer_token": create_access_token({"sub": str(farmer_user.id), "role": "farmer"}),
            "customer_token": create_access_token({"sub": str(customer_user.id), "role": "customer"}),
            "admin_token": create_access_token({"sub": str(admin_user.id), "role": "admin"}),
        }


def seed_standalone_db(db_path: Path) -> None:
    """Create and seed an isolated SQLite DB without altering FastAPI dependency overrides."""
    async def _seed():
        engine = create_async_engine(
            f"sqlite+aiosqlite:///{db_path}",
            connect_args={"check_same_thread": False},
        )
        register_sqlite_math_functions(engine)
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            session_factory = async_sessionmaker(
                bind=engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
                autocommit=False,
            )
            await _seed_session_factory(session_factory)
        finally:
            await engine.dispose()

    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(_seed())
    finally:
        loop.close()


@asynccontextmanager
async def create_isolated_env(db_path: Path, seed: bool = True) -> AsyncIterator[Dict[str, Any]]:
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )
    register_sqlite_math_functions(engine)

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

    seeded: Dict[str, Any] = await _seed_session_factory(session_factory) if seed else {}

    app.dependency_overrides[get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            yield {
                "client": client,
                "session_factory": session_factory,
                "seeded": seeded,
            }
    finally:
        app.dependency_overrides.pop(get_db, None)
        await engine.dispose()


async def login_admin(client: AsyncClient) -> str:
    login_res = await client.post(
        "/api/v1/admin/login",
        data={"email": TEST_ADMIN_EMAIL, "password": TEST_PASSWORD},
        follow_redirects=False,
    )
    assert login_res.status_code == 303
    dash_res = await client.get("/api/v1/admin/")
    assert dash_res.status_code == 200
    match = re.search(r'name="csrf_token" value="([^"]+)"', dash_res.text)
    assert match
    return match.group(1)


class ModuleTestEnv:
    """Persistent single-event-loop environment for fast, deadlock-free module-scoped SQLite + ASGI suites."""

    def __init__(self, db_path: Path, seed: bool = True, with_admin_login: bool = False):
        self.db_path = db_path
        self.seed = seed
        self.with_admin_login = with_admin_login
        self.loop = asyncio.new_event_loop()
        self._cm = None
        self.client: AsyncClient = None  # type: ignore[assignment]
        self.session_factory = None
        self.seeded: Dict[str, Any] = {}
        self.csrf_token: str = ""

    def __enter__(self) -> "ModuleTestEnv":
        async def _enter():
            self._cm = create_isolated_env(self.db_path, seed=self.seed)
            data = await self._cm.__aenter__()
            self.client = data["client"]
            self.session_factory = data["session_factory"]
            self.seeded = data["seeded"]
            if self.with_admin_login:
                self.csrf_token = await login_admin(self.client)

        self.loop.run_until_complete(_enter())
        return self

    def run(self, coro):
        return self.loop.run_until_complete(coro)

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        async def _exit():
            if self._cm is not None:
                await self._cm.__aexit__(exc_type, exc_val, exc_tb)

        try:
            self.loop.run_until_complete(_exit())
        finally:
            self.loop.close()
