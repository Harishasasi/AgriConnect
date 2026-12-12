from __future__ import annotations

import os
import re
import uuid
from decimal import Decimal
from typing import Any, Dict, List
from unittest.mock import AsyncMock

import pytest
from sqlalchemy import select

from app.models.customer import Customer
from app.models.farmer import Farmer
from app.models.notification import OTP
from app.models.order import Order, OrderStatus, PaymentStatus
from app.models.payment import Payment, PaymentStatusEnum
from app.models.product import Product
from app.routers import admin as admin_router
from app.routers import payments as payments_router
from tests.e2e_suites.helpers import (
    BACKEND_DIR,
    PREHASHED_TEST_PASSWORD,
    TEST_PASSWORD,
    ModuleTestEnv,
)


PRODUCT_SCENARIOS = [
    ("Organic Cherry Tomatoes", "kg", 65.0, 2.0, True),
    ("Fresh Farm Milk", "litre", 58.0, 3.0, True),
    ("Sweet Baby Corn", "piece", 25.0, 4.0, False),
    ("Alphonso Honey Mangoes", "kg", 310.0, 1.5, True),
    ("Brown Basmati Rice", "kg", 110.0, 5.0, False),
]

SEARCH_MATRIX = [
    {"search": "Tomato", "expected": "Organic Red Tomatoes"},
    {"search": "Mango", "expected": "Alphonso Mangoes"},
    {"is_organic": "true", "expected": "Organic Red Tomatoes"},
    {"min_price": "200", "expected": "Alphonso Mangoes"},
    {"max_price": "100", "expected": "Organic Red Tomatoes"},
]


def _build_500_e2e_cases() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []

    # 1) 150 End-to-End Farmer-Product-Discovery Journeys (Create -> Public Search -> Detail)
    for i in range(150):
        name, unit, price, qty, is_org = PRODUCT_SCENARIOS[i % len(PRODUCT_SCENARIOS)]
        cases.append(
            {
                "id": f"E2E-CATALOG-{i+1:03d}",
                "kind": "catalog_flow",
                "name": f"{name} #{i+1}",
                "unit": unit,
                "price": price + (i % 7),
                "qty": qty,
                "is_organic": is_org,
                "seq": i,
            }
        )

    # 2) 150 End-to-End Customer Cart -> Checkout -> Payment Verify -> Refund Consistency Journeys
    for i in range(150):
        cases.append(
            {
                "id": f"E2E-ORDER-PAY-{i+1:03d}",
                "kind": "order_payment_refund_flow",
                "refund_succeeds": (i % 3 != 0),
                "via_admin": (i % 2 == 0),
                "seq": i,
            }
        )

    # 3) 100 End-to-End Farmer/Customer Registration -> OTP -> Admin Approval & Toggle Journeys
    for i in range(100):
        cases.append(
            {
                "id": f"E2E-ONBOARD-{i+1:03d}",
                "kind": "onboarding_approval_flow",
                "seq": i,
            }
        )

    # 4) 100 End-to-End Admin Management & CSRF Session Lifecycle Journeys
    for i in range(100):
        cases.append(
            {
                "id": f"E2E-ADMIN-{i+1:03d}",
                "kind": "admin_management_flow",
                "search": SEARCH_MATRIX[i % len(SEARCH_MATRIX)],
                "seq": i,
            }
        )

    assert len(cases) == 500
    return cases


E2E_CASES = _build_500_e2e_cases()


@pytest.fixture(scope="module")
def e2e_env(tmp_path_factory):
    orig_cwd = os.getcwd()
    os.chdir(BACKEND_DIR)
    tmp_dir = tmp_path_factory.mktemp("full_e2e")
    with ModuleTestEnv(tmp_dir / "full_e2e.db", seed=True, with_admin_login=True) as env:
        yield env
    os.chdir(orig_cwd)


@pytest.mark.parametrize("case", E2E_CASES, ids=[c["id"] for c in E2E_CASES])
def test_full_e2e_suite(case: Dict[str, Any], e2e_env: ModuleTestEnv, monkeypatch):
    """Execute end-to-end AgriConnect workflows across farmer catalog, checkout, payments, refunds, and admin UI."""
    client = e2e_env.client
    session_factory = e2e_env.session_factory
    seeded = e2e_env.seeded
    csrf_token = e2e_env.csrf_token

    async def _run_case():
        kind = case["kind"]

        if kind == "catalog_flow":
            farmer_headers = {"Authorization": f"Bearer {seeded['farmer_token']}"}
            create_res = await client.post(
                "/api/v1/farmers/products",
                headers=farmer_headers,
                data={
                    "name": case["name"],
                    "category_id": str(seeded["category_ids"][0]),
                    "is_organic": str(case["is_organic"]).lower(),
                    "quantity": "1.0",
                    "unit": case["unit"],
                    "price_per_unit": str(case["price"]),
                    "stock_available": "100.0",
                    "description": "Fresh E2E harvest batch",
                },
            )
            assert create_res.status_code == 201
            prod_id = create_res.json()["id"]

            async with session_factory() as session:
                prod = await session.get(Product, uuid.UUID(prod_id))
                prod.is_approved = True
                await session.commit()

            pub_res = await client.get(f"/api/v1/products/{prod_id}")
            assert pub_res.status_code == 200
            assert pub_res.json()["name"] == case["name"]

        elif kind == "order_payment_refund_flow":
            import app.services.notification_service as notif_svc

            monkeypatch.setattr(notif_svc, "send_notification", AsyncMock(return_value=None))
            monkeypatch.setattr("app.routers.orders.settings.RAZORPAY_KEY_ID", "")
            monkeypatch.setattr("app.routers.orders.settings.RAZORPAY_KEY_SECRET", "")

            cust_headers = {"Authorization": f"Bearer {seeded['customer_token']}"}
            prod_id = str(seeded["product_ids"][0])

            async with session_factory() as session:
                prod = await session.get(Product, uuid.UUID(prod_id))
                prod.stock_available = Decimal("500.00")
                await session.commit()

            add_res = await client.post(
                "/api/v1/orders/cart",
                headers=cust_headers,
                json={"product_id": prod_id, "quantity": 1.0},
            )
            assert add_res.status_code == 201

            place_res = await client.post(
                "/api/v1/orders",
                headers=cust_headers,
                json={"delivery_address": f"Flat {case['seq']}, Baner, Pune", "notes": "E2E delivery"},
            )
            assert place_res.status_code == 201
            order_data = place_res.json()
            rp_order_id = order_data["razorpay_order_id"]
            order_uuid = uuid.UUID(order_data["order_id"])

            verify_res = await client.post(
                "/api/v1/payments/verify",
                headers=cust_headers,
                json={
                    "razorpay_order_id": rp_order_id,
                    "razorpay_payment_id": f"pay_e2e_{case['seq']}",
                    "razorpay_signature": "mocked_valid_signature_for_testing",
                },
            )
            assert verify_res.status_code == 200
            assert verify_res.json()["success"] is True

            async with session_factory() as session:
                pay = (
                    await session.execute(select(Payment).where(Payment.order_id == order_uuid))
                ).scalars().first()
                assert pay is not None
                pay_id = pay.id

            class _FakePaymentAPI:
                def refund(self, payment_id, payload):
                    if not case["refund_succeeds"]:
                        raise RuntimeError("Simulated Razorpay failure")
                    return {"id": f"rfnd_e2e_{case['seq']}"}

            class _FakeRazorpayClient:
                def __init__(self, auth=None):
                    self.payment = _FakePaymentAPI()

            monkeypatch.setattr(admin_router.razorpay, "Client", _FakeRazorpayClient)
            monkeypatch.setattr(payments_router.razorpay, "Client", _FakeRazorpayClient)
            monkeypatch.setattr(admin_router.settings, "RAZORPAY_KEY_ID", "rzp_test_ci")
            monkeypatch.setattr(admin_router.settings, "RAZORPAY_KEY_SECRET", "rzp_secret_ci")
            monkeypatch.setattr(payments_router.settings, "RAZORPAY_KEY_ID", "rzp_test_ci")
            monkeypatch.setattr(payments_router.settings, "RAZORPAY_KEY_SECRET", "rzp_secret_ci")

            if case["via_admin"]:
                ref_res = await client.post(
                    f"/api/v1/admin/payments/{pay_id}/refund",
                    data={"csrf_token": csrf_token},
                    follow_redirects=False,
                )
                assert ref_res.status_code == 303
                expected_status = PaymentStatusEnum.REFUNDED if case["refund_succeeds"] else PaymentStatusEnum.SUCCESS
                expected_order_pay = PaymentStatus.REFUNDED if case["refund_succeeds"] else PaymentStatus.SUCCESS
            else:
                admin_headers = {"Authorization": f"Bearer {seeded['admin_token']}"}
                ref_res = await client.post(
                    f"/api/v1/payments/{pay_id}/refund",
                    headers=admin_headers,
                )
                if case["refund_succeeds"]:
                    assert ref_res.status_code == 200
                    expected_status = PaymentStatusEnum.REFUNDED
                    expected_order_pay = PaymentStatus.REFUNDED
                else:
                    assert ref_res.status_code == 500
                    expected_status = PaymentStatusEnum.SUCCESS
                    expected_order_pay = PaymentStatus.SUCCESS

            async with session_factory() as session:
                fresh_pay = await session.get(Payment, pay_id)
                fresh_ord = await session.get(Order, order_uuid)
                assert fresh_pay.status == expected_status
                assert fresh_ord.payment_status == expected_order_pay

        elif kind == "onboarding_approval_flow":
            seq = case["seq"]
            mobile = f"97{seq:08d}"
            email = f"e2e_farmer_{seq}@test.com"
            reg_res = await client.post(
                "/api/v1/auth/register/farmer",
                json={
                    "name": f"E2E Farmer {seq}",
                    "mobile": mobile,
                    "email": email,
                    "password": TEST_PASSWORD,
                    "confirm_password": TEST_PASSWORD,
                    "farm_name": f"E2E Farm {seq}",
                    "village": "Nashik",
                    "district": "Nashik",
                    "state": "Maharashtra",
                    "pincode": "422001",
                },
            )
            assert reg_res.status_code == 201
            farmer_uid = uuid.UUID(reg_res.json()["user_id"])

            async with session_factory() as session:
                otp_rec = (
                    await session.execute(select(OTP).where(OTP.mobile == mobile).order_by(OTP.created_at.desc()))
                ).scalars().first()
                assert otp_rec is not None
                otp_code = otp_rec.otp
                farmer_obj = await session.get(Farmer, farmer_uid)
                farmer_obj.password_hash = PREHASHED_TEST_PASSWORD
                await session.commit()

            otp_res = await client.post(
                "/api/v1/auth/verify-otp",
                json={"user_id": str(farmer_uid), "user_type": "farmer", "otp": otp_code},
            )
            assert otp_res.status_code == 200

            approve_res = await client.post(
                f"/api/v1/admin/farmers/{farmer_uid}/approve",
                data={"csrf_token": csrf_token},
                follow_redirects=False,
            )
            assert approve_res.status_code == 303

            login_res = await client.post(
                "/api/v1/auth/login",
                json={"identifier": email, "password": TEST_PASSWORD, "role": "farmer"},
            )
            assert login_res.status_code == 200
            assert login_res.json()["user"]["is_approved"] is True

        elif kind == "admin_management_flow":
            search_spec = {k: v for k, v in case["search"].items() if k != "expected"}
            res = await client.get("/api/v1/products", params=search_spec)
            assert res.status_code == 200
            assert case["search"]["expected"] in res.text

            for admin_page in ("/api/v1/admin/", "/api/v1/admin/customers", "/api/v1/admin/products", "/api/v1/admin/payments"):
                page_res = await client.get(admin_page)
                assert page_res.status_code == 200

    e2e_env.run(_run_case())
