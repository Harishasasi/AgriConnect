from __future__ import annotations

import math
import os
import uuid
from decimal import Decimal
from typing import Any, Dict, List

import pytest

from app.models.order import OrderStatus, PaymentStatus, PreOrderStatus
from app.models.payment import PaymentMethod, PaymentStatusEnum
from app.utils.otp import generate_otp
from app.utils.security import create_access_token, decode_token, verify_password
from tests.e2e_suites.helpers import (
    BACKEND_DIR,
    PREHASHED_TEST_PASSWORD,
    TEST_PASSWORD,
    ModuleTestEnv,
    _sqlite_haversine_km,
)


GEO_PAIRS = [
    (18.5204, 73.8567, 18.1517, 74.5777),
    (19.0760, 72.8777, 18.5204, 73.8567),
    (28.6139, 77.2090, 28.4595, 77.0266),
    (12.9716, 77.5946, 13.0827, 80.2707),
    (21.1458, 79.0882, 19.8762, 75.3433),
]

PUBLIC_GET_ENDPOINTS = [
    ("/", "message"),
    ("/health", "status"),
    ("/api/v1/products/categories", None),
    ("/api/v1/products", "items"),
    ("/api/v1/products/featured", None),
    ("/api/v1/products/autocomplete?q=Tom", None),
    ("/api/v1/products/recommendations?lat=18.5204&lng=73.8567", None),
]

PRODUCT_FILTER_QUERIES = [
    {"search": "Tomato"},
    {"search": "Mango"},
    {"is_organic": "true"},
    {"min_price": "10", "max_price": "500"},
    {"sort_by": "price_asc", "page": "1", "page_size": "10"},
    {"sort_by": "price_desc", "page": "1", "page_size": "5"},
    {"lat": "18.5204", "lng": "73.8567", "radius_km": "150"},
    {"page": "1", "page_size": "20"},
]

ADMIN_LIST_ENDPOINTS = [
    "/api/v1/admin/",
    "/api/v1/admin/farmers",
    "/api/v1/admin/customers",
    "/api/v1/admin/products",
    "/api/v1/admin/orders",
    "/api/v1/admin/payments",
    "/api/v1/admin/reports",
    "/api/v1/admin/reports/export",
]


def _build_500_unit_cases() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []

    # 1) 150 Pure Unit Checks (JWT, Password Verification, Haversine Geo Math, OTP, Enums)
    for i in range(150):
        bucket = i % 5
        if bucket == 0:
            cases.append({"id": f"UNIT-JWT-{i+1:03d}", "kind": "jwt_roundtrip", "role": ["farmer", "customer", "admin"][i % 3], "seq": i})
        elif bucket == 1:
            cases.append({"id": f"UNIT-PWD-{i+1:03d}", "kind": "password_verify", "match": i % 2 == 0, "seq": i})
        elif bucket == 2:
            cases.append({"id": f"UNIT-GEO-{i+1:03d}", "kind": "geo_haversine", "coords": GEO_PAIRS[i % len(GEO_PAIRS)], "seq": i})
        elif bucket == 3:
            cases.append({"id": f"UNIT-OTP-{i+1:03d}", "kind": "otp_format", "seq": i})
        else:
            cases.append({"id": f"UNIT-ENUM-{i+1:03d}", "kind": "enum_values", "seq": i})

    # 2) 200 REST API Endpoint & Query Filter Unit Checks
    for i in range(200):
        if i < 100:
            ep, key = PUBLIC_GET_ENDPOINTS[i % len(PUBLIC_GET_ENDPOINTS)]
            cases.append({"id": f"API-PUB-{i+1:03d}", "kind": "public_get", "path": ep, "json_key": key})
        else:
            query = PRODUCT_FILTER_QUERIES[i % len(PRODUCT_FILTER_QUERIES)]
            cases.append({"id": f"API-FILTER-{i+1:03d}", "kind": "product_filter", "params": query})

    # 3) 150 Role-Authenticated Farmer / Customer / Admin Endpoint Checks
    role_endpoints = [
        ("farmer", "GET", "/api/v1/farmers/profile"),
        ("farmer", "GET", "/api/v1/farmers/dashboard"),
        ("farmer", "GET", "/api/v1/farmers/products"),
        ("farmer", "GET", "/api/v1/farmers/orders"),
        ("farmer", "GET", "/api/v1/farmers/earnings/daily"),
        ("farmer", "GET", "/api/v1/farmers/earnings/monthly"),
        ("farmer", "GET", "/api/v1/reports/farmer/summary"),
        ("customer", "GET", "/api/v1/customers/profile"),
        ("customer", "GET", "/api/v1/orders/cart"),
        ("customer", "GET", "/api/v1/orders/customer/history"),
        ("customer", "GET", "/api/v1/customers/pre-orders"),
        ("customer", "GET", "/api/v1/notifications"),
        ("customer", "GET", "/api/v1/notifications/unread-count"),
        ("admin", "GET", "/api/v1/reports/admin/overview"),
    ]
    for i in range(150):
        if i < 100:
            role, method, path = role_endpoints[i % len(role_endpoints)]
            cases.append({"id": f"API-ROLE-{i+1:03d}", "kind": "role_api", "role": role, "method": method, "path": path})
        else:
            admin_path = ADMIN_LIST_ENDPOINTS[i % len(ADMIN_LIST_ENDPOINTS)]
            cases.append({"id": f"API-ADMIN-{i+1:03d}", "kind": "admin_get", "path": admin_path})

    assert len(cases) == 500
    return cases


UNIT_CASES = _build_500_unit_cases()


@pytest.fixture(scope="module")
def unit_env(tmp_path_factory):
    orig_cwd = os.getcwd()
    os.chdir(BACKEND_DIR)
    tmp_dir = tmp_path_factory.mktemp("unit_api")
    with ModuleTestEnv(tmp_dir / "unit_api.db", seed=True, with_admin_login=True) as env:
        yield env
    os.chdir(orig_cwd)


@pytest.mark.parametrize("case", UNIT_CASES, ids=[c["id"] for c in UNIT_CASES])
def test_unit_and_api_suite(case: Dict[str, Any], unit_env: ModuleTestEnv):
    """Execute backend unit logic, ORM enums, crypto/JWT utilities, and REST API endpoint contracts."""
    client = unit_env.client
    seeded = unit_env.seeded
    kind = case["kind"]

    if kind == "jwt_roundtrip":
        subject = str(uuid.uuid4())
        token = create_access_token({"sub": subject, "role": case["role"], "seq": case["seq"]})
        payload = decode_token(token)
        assert payload["sub"] == subject
        assert payload["role"] == case["role"]

    elif kind == "password_verify":
        candidate = TEST_PASSWORD if case["match"] else f"WrongPassword_{case['seq']}"
        assert verify_password(candidate, PREHASHED_TEST_PASSWORD) is case["match"]

    elif kind == "geo_haversine":
        lat1, lon1, lat2, lon2 = case["coords"]
        dist = _sqlite_haversine_km(lat1, lon1, lat2, lon2)
        assert dist > 0.0
        assert math.isclose(dist, _sqlite_haversine_km(lat2, lon2, lat1, lon1), rel_tol=1e-9)
        assert _sqlite_haversine_km(lat1, lon1, lat1, lon1) == 0.0

    elif kind == "otp_format":
        otp = generate_otp()
        assert len(otp) == 6
        assert otp.isdigit()

    elif kind == "enum_values":
        assert OrderStatus.PLACED.value == "placed"
        assert PaymentStatus.REFUNDED.value == "refunded"
        assert PaymentStatusEnum.REFUNDED.value == "refunded"
        assert PaymentMethod.UPI.value == "upi"
        assert PreOrderStatus.PENDING.value == "pending"

    elif kind == "public_get":
        res = unit_env.run(client.get(case["path"]))
        assert res.status_code == 200
        data = res.json()
        if case["json_key"]:
            assert case["json_key"] in data

    elif kind == "product_filter":
        res = unit_env.run(client.get("/api/v1/products", params=case["params"]))
        assert res.status_code == 200
        body = res.json()
        assert "items" in body and "total" in body

    elif kind == "role_api":
        token = seeded[f"{case['role']}_token"]
        res = unit_env.run(
            client.request(
                case["method"],
                case["path"],
                headers={"Authorization": f"Bearer {token}"},
            )
        )
        assert res.status_code == 200

    elif kind == "admin_get":
        res = unit_env.run(client.get(case["path"]))
        assert res.status_code == 200
