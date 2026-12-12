import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import app.models  # noqa: F401 - ensure all ORM models are registered on Base.metadata
from app.database import Base, get_db
from app.main import app
from app.models.farmer import Farmer
from app.utils.security import get_password_hash


@pytest_asyncio.fixture
async def test_session_factory(tmp_path):
    db_path = tmp_path / "test_agriconnect.db"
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

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield session_factory
    finally:
        app.dependency_overrides.pop(get_db, None)
        await engine.dispose()


@pytest_asyncio.fixture
async def client(test_session_factory):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_register_farmer(client: AsyncClient):
    response = await client.post("/api/v1/auth/register/farmer", json={
        "name": "Test Farmer",
        "mobile": "9876543210",
        "email": "farmer_test@test.com",
        "password": "TestPassword@123",
        "confirm_password": "TestPassword@123",
        "farm_name": "Test Farm",
        "farm_address": "Test Address",
        "village": "Pune",
        "district": "Pune",
        "state": "MH",
        "pincode": "411001",
        "latitude": 18.5204,
        "longitude": 73.8567,
        "aadhaar_number": "123456789012",
        "bank_account": "123456789",
        "ifsc_code": "SBIN0000001",
        "upi_id": "test@upi",
    })

    assert response.status_code == 201
    assert "user_id" in response.json()


@pytest.mark.asyncio
async def test_login_unapproved_farmer_fails(client: AsyncClient, test_session_factory):
    async with test_session_factory() as session:
        session.add(
            Farmer(
                name="Unapproved Test Farmer",
                mobile="9876543219",
                email="unapproved_farmer@test.com",
                password_hash=get_password_hash("TestPassword@123"),
                farm_name="Test Farm",
                farm_address="Test Address",
                village="Pune",
                district="Pune",
                state="MH",
                pincode="411001",
                latitude=18.5204,
                longitude=73.8567,
                is_approved=False,
                is_active=False,
            )
        )
        await session.commit()

    response = await client.post("/api/v1/auth/login", json={
        "identifier": "unapproved_farmer@test.com",
        "password": "TestPassword@123",
        "role": "farmer",
    })

    assert response.status_code == 403
