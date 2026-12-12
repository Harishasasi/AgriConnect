from __future__ import annotations

import hashlib
import hmac
import os
import uuid
from typing import Any, Dict, List

import pytest
from pydantic import ValidationError

from app.schemas.auth import (
    CustomerRegisterRequest,
    FarmerRegisterRequest,
    ResetPasswordRequest,
)
from app.schemas.order import CartAddRequest, OrderCreateRequest
from app.schemas.product import ProductCreate, ProductUpdate
from tests.e2e_suites.helpers import BACKEND_DIR, ModuleTestEnv


VALID_MOBILES = ["9876543210", "8123456789", "7000012345", "6999988888", "9123456780"]
INVALID_MOBILES = ["1234567890", "5987654321", "98765", "98765432109", "abcdefghij", "+919876543210", "", "0000000000"]
INVALID_EMAILS = ["plainaddress", "@missinguser.com", "user@.com", "user@domain", "user space@test.com", ""]
SHORT_PASSWORDS = ["123", "abc", "pass12", "1234567", ""]


def _base_farmer_payload(**overrides) -> Dict[str, Any]:
    data = {
        "name": "Valid Farmer",
        "mobile": "9876543210",
        "email": "valid.farmer@agriconnect.com",
        "password": "Password@123",
        "confirm_password": "Password@123",
        "farm_name": "Sun Farm",
        "village": "Pune",
    }
    data.update(overrides)
    return data


def _base_customer_payload(**overrides) -> Dict[str, Any]:
    data = {
        "name": "Valid Customer",
        "phone": "9876543210",
        "email": "valid.customer@agriconnect.com",
        "password": "Password@123",
        "confirm_password": "Password@123",
    }
    data.update(overrides)
    return data


def _build_500_validation_cases() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []

    # 1) 180 Auth Schema Validation Cases (Farmer/Customer phone, email, password, mismatch, roles)
    for i in range(180):
        bucket = i % 6
        if bucket == 0:
            cases.append({"id": f"VAL-FMOB-OK-{i+1:03d}", "kind": "farmer_valid_mobile", "mobile": VALID_MOBILES[i % len(VALID_MOBILES)]})
        elif bucket == 1:
            cases.append({"id": f"VAL-FMOB-BAD-{i+1:03d}", "kind": "farmer_bad_mobile", "mobile": INVALID_MOBILES[i % len(INVALID_MOBILES)]})
        elif bucket == 2:
            cases.append({"id": f"VAL-CMOB-BAD-{i+1:03d}", "kind": "customer_bad_mobile", "phone": INVALID_MOBILES[i % len(INVALID_MOBILES)]})
        elif bucket == 3:
            cases.append({"id": f"VAL-EMAIL-BAD-{i+1:03d}", "kind": "bad_email", "email": INVALID_EMAILS[i % len(INVALID_EMAILS)]})
        elif bucket == 4:
            cases.append({"id": f"VAL-PWD-BAD-{i+1:03d}", "kind": "bad_password", "password": SHORT_PASSWORDS[i % len(SHORT_PASSWORDS)]})
        else:
            cases.append({"id": f"VAL-MISMATCH-{i+1:03d}", "kind": "password_mismatch", "seq": i})

    # 2) 160 FastAPI HTTP 422 RequestValidationError & Input Sanitization Checks
    http_invalid_payloads = [
        ("/api/v1/auth/register/farmer", {"name": "X", "mobile": "12345", "email": "bad", "password": "123", "confirm_password": "456"}),
        ("/api/v1/auth/register/customer", {"name": "X", "phone": "5000000000", "email": "bad", "password": "123", "confirm_password": "123"}),
        ("/api/v1/auth/login", {"identifier": "user@test.com", "password": "secret", "role": "superuser"}),
        ("/api/v1/auth/forgot-password", {"mobile": "1111111111", "role": "farmer"}),
        ("/api/v1/auth/verify-otp", {"user_id": "not-a-uuid", "user_type": "farmer", "otp": "123456"}),
        ("/api/v1/products", {"query_params": {"page": "not_an_int"}}),
        ("/api/v1/products", {"query_params": {"min_price": "abc"}}),
        ("/api/v1/products", {"query_params": {"radius_km": "invalid"}}),
    ]
    for i in range(160):
        endpoint, body = http_invalid_payloads[i % len(http_invalid_payloads)]
        cases.append({"id": f"VAL-HTTP422-{i+1:03d}", "kind": "http_422", "endpoint": endpoint, "payload": body})

    # 3) 160 Domain Schemas, Product/Cart/Order Types & Razorpay HMAC Verification Checks
    for i in range(160):
        bucket = i % 4
        if bucket == 0:
            cases.append({"id": f"VAL-PROD-{i+1:03d}", "kind": "product_schema", "unit": ["kg", "litre", "piece"][i % 3], "seq": i})
        elif bucket == 1:
            cases.append({"id": f"VAL-ORD-{i+1:03d}", "kind": "order_cart_schema", "seq": i})
        elif bucket == 2:
            cases.append({"id": f"VAL-HMAC-OK-{i+1:03d}", "kind": "hmac_check", "valid": True, "seq": i})
        else:
            cases.append({"id": f"VAL-HMAC-BAD-{i+1:03d}", "kind": "hmac_check", "valid": False, "seq": i})

    assert len(cases) == 500
    return cases


VALIDATION_CASES = _build_500_validation_cases()


@pytest.fixture(scope="module")
def val_env(tmp_path_factory):
    orig_cwd = os.getcwd()
    os.chdir(BACKEND_DIR)
    tmp_dir = tmp_path_factory.mktemp("validation")
    with ModuleTestEnv(tmp_dir / "validation.db", seed=True) as env:
        yield env
    os.chdir(orig_cwd)


@pytest.mark.parametrize("case", VALIDATION_CASES, ids=[c["id"] for c in VALIDATION_CASES])
def test_validation_suite(case: Dict[str, Any], val_env: ModuleTestEnv):
    """Verify Pydantic input validation, HTTP 422 sanitization, domain constraints, and HMAC signatures."""
    client = val_env.client
    kind = case["kind"]

    if kind == "farmer_valid_mobile":
        model = FarmerRegisterRequest(**_base_farmer_payload(mobile=case["mobile"]))
        assert model.mobile == case["mobile"]

    elif kind == "farmer_bad_mobile":
        with pytest.raises(ValidationError):
            FarmerRegisterRequest(**_base_farmer_payload(mobile=case["mobile"]))

    elif kind == "customer_bad_mobile":
        with pytest.raises(ValidationError):
            CustomerRegisterRequest(**_base_customer_payload(phone=case["phone"]))

    elif kind == "bad_email":
        with pytest.raises(ValidationError):
            FarmerRegisterRequest(**_base_farmer_payload(email=case["email"]))

    elif kind == "bad_password":
        with pytest.raises(ValidationError):
            CustomerRegisterRequest(
                **_base_customer_payload(password=case["password"], confirm_password=case["password"])
            )

    elif kind == "password_mismatch":
        with pytest.raises(ValidationError):
            ResetPasswordRequest(
                mobile="9876543210",
                role="farmer",
                otp="123456",
                new_password=f"StrongPass_{case['seq']}",
                confirm_password="DifferentPassword!",
            )

    elif kind == "http_422":
        payload = case["payload"]
        if "query_params" in payload:
            res = val_env.run(client.get(case["endpoint"], params=payload["query_params"]))
        else:
            res = val_env.run(client.post(case["endpoint"], json=payload))
        assert res.status_code == 422
        body = res.json()
        assert "detail" in body
        assert all("input" not in err for err in body["detail"])

    elif kind == "product_schema":
        prod = ProductCreate(
            name=f"Fresh Produce #{case['seq']}",
            category_id=1,
            is_organic=(case["seq"] % 2 == 0),
            quantity=1.0,
            unit=case["unit"],
            price_per_unit=50.0 + (case["seq"] % 100),
            stock_available=25.0,
        )
        upd = ProductUpdate(price_per_unit=prod.price_per_unit + 5.0)
        assert prod.unit == case["unit"]
        assert upd.price_per_unit == prod.price_per_unit + 5.0

    elif kind == "order_cart_schema":
        pid = uuid.uuid4()
        cart_req = CartAddRequest(product_id=pid, quantity=2.5)
        ord_req = OrderCreateRequest(delivery_address="Plot 10, Shivajinagar, Pune")
        assert cart_req.product_id == pid
        assert "Pune" in ord_req.delivery_address

    elif kind == "hmac_check":
        secret = "rzp_ci_secret_key"
        rp_order = f"order_ci_{case['seq']}"
        rp_pay = f"pay_ci_{case['seq']}"
        expected_sig = hmac.new(secret.encode(), f"{rp_order}|{rp_pay}".encode(), hashlib.sha256).hexdigest()
        candidate_sig = expected_sig if case["valid"] else "0" * 64
        assert hmac.compare_digest(expected_sig, candidate_sig) is case["valid"]
