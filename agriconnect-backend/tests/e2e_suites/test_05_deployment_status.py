from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List

import pytest

from app.config import Settings
from app.main import app as fastapi_app
from tests.e2e_suites.helpers import ANDROID_DIR, BACKEND_DIR, PROJECT_ROOT, ModuleTestEnv


REQUIRED_TEMPLATES = [
    "base.html",
    "login.html",
    "dashboard.html",
    "farmers.html",
    "customers.html",
    "customer_detail.html",
    "products.html",
    "product_detail.html",
    "product_form.html",
    "orders.html",
    "payments.html",
    "payment_detail.html",
    "reports.html",
]

REQUIRED_STATIC = [
    "css/admin.css",
]

REQUIRED_ALEMBIC_FILES = [
    "alembic.ini",
    "alembic/env.py",
    "alembic/versions/c02bc641b7a9_sqlite_init.py",
    "alembic/versions/d4f8a1e2c910_add_refunded_to_order_payment_status.py",
]

REQUIRED_PACKAGES = [
    "fastapi",
    "uvicorn",
    "sqlalchemy",
    "alembic",
    "pydantic",
    "pydantic-settings",
    "python-jose",
    "passlib",
    "python-multipart",
    "razorpay",
    "pytest",
    "openpyxl",
]

CORS_SCENARIOS = [
    ("development", "", []),
    ("development", "http://localhost:8000,http://127.0.0.1:8000", ["http://localhost:8000", "http://127.0.0.1:8000"]),
    ("production", '["https://agriconnect.example.com"]', ["https://agriconnect.example.com"]),
    ("production", "https://admin.agri.in,https://api.agri.in", ["https://admin.agri.in", "https://api.agri.in"]),
]

OPENAPI_REQUIRED_ROUTES = [
    "/",
    "/health",
    "/api/v1/auth/login",
    "/api/v1/auth/register/farmer",
    "/api/v1/auth/register/customer",
    "/api/v1/products",
    "/api/v1/products/categories",
    "/api/v1/orders",
    "/api/v1/orders/cart",
    "/api/v1/payments/verify",
    "/api/v1/payments/{payment_id}/refund",
    "/api/v1/admin/",
    "/api/v1/admin/customers",
    "/api/v1/admin/products",
    "/api/v1/admin/payments",
]


def _build_500_deployment_cases() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []

    # 1) 150 Container, Compose, Requirements & Env Template Checks
    for i in range(150):
        bucket = i % 5
        if bucket == 0:
            cases.append({"id": f"DEP-DOCKER-{i+1:03d}", "kind": "dockerfile"})
        elif bucket == 1:
            cases.append({"id": f"DEP-COMPOSE-{i+1:03d}", "kind": "docker_compose"})
        elif bucket == 2:
            cases.append({"id": f"DEP-ENV-{i+1:03d}", "kind": "env_example"})
        elif bucket == 3:
            cases.append({"id": f"DEP-REQ-{i+1:03d}", "kind": "requirements", "pkg": REQUIRED_PACKAGES[i % len(REQUIRED_PACKAGES)]})
        else:
            cases.append({"id": f"DEP-ALEMBIC-{i+1:03d}", "kind": "alembic", "rel": REQUIRED_ALEMBIC_FILES[i % len(REQUIRED_ALEMBIC_FILES)]})

    # 2) 150 Template, Static Asset & Android Project Artifact Readiness Checks
    for i in range(150):
        bucket = i % 3
        if bucket == 0:
            cases.append({"id": f"DEP-TPL-{i+1:03d}", "kind": "template", "name": REQUIRED_TEMPLATES[i % len(REQUIRED_TEMPLATES)]})
        elif bucket == 1:
            cases.append({"id": f"DEP-STATIC-{i+1:03d}", "kind": "static", "rel": REQUIRED_STATIC[i % len(REQUIRED_STATIC)]})
        else:
            cases.append({"id": f"DEP-ANDROID-{i+1:03d}", "kind": "android_build"})

    # 3) 200 Live /health, OpenAPI Route Presence & CORS Config Parsing Checks
    for i in range(200):
        bucket = i % 4
        if bucket == 0:
            cases.append({"id": f"DEP-HEALTH-{i+1:03d}", "kind": "health_endpoint"})
        elif bucket == 1:
            cases.append({"id": f"DEP-ROUTE-{i+1:03d}", "kind": "openapi_route", "route": OPENAPI_REQUIRED_ROUTES[i % len(OPENAPI_REQUIRED_ROUTES)]})
        elif bucket == 2:
            cases.append({"id": f"DEP-CORS-{i+1:03d}", "kind": "cors_config", "scenario": CORS_SCENARIOS[i % len(CORS_SCENARIOS)]})
        else:
            cases.append({"id": f"DEP-OPENAPI-{i+1:03d}", "kind": "openapi_doc"})

    assert len(cases) == 500
    return cases


DEPLOYMENT_CASES = _build_500_deployment_cases()
OPENAPI_SPEC = fastapi_app.openapi()


@pytest.fixture(scope="module")
def dep_env(tmp_path_factory):
    orig_cwd = os.getcwd()
    os.chdir(BACKEND_DIR)
    tmp_dir = tmp_path_factory.mktemp("deployment")
    with ModuleTestEnv(tmp_dir / "deployment.db", seed=True) as env:
        yield env
    os.chdir(orig_cwd)


@pytest.mark.parametrize("case", DEPLOYMENT_CASES, ids=[c["id"] for c in DEPLOYMENT_CASES])
def test_deployment_status_suite(case: Dict[str, Any], dep_env: ModuleTestEnv):
    """Verify AgriConnect deployment configuration, containers, migrations, templates, and service health."""
    client = dep_env.client
    kind = case["kind"]

    if kind == "dockerfile":
        df = (BACKEND_DIR / "Dockerfile").read_text(encoding="utf-8")
        assert "FROM python:3.12-slim" in df
        assert "EXPOSE 8000" in df
        assert "uvicorn" in df

    elif kind == "docker_compose":
        dc = (PROJECT_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        assert "redis:" in dc
        assert "backend:" in dc
        assert "8000:8000" in dc

    elif kind == "env_example":
        env_ex = (BACKEND_DIR / ".env.example").read_text(encoding="utf-8")
        for key in ("DATABASE_URL=", "REDIS_URL=", "SECRET_KEY=", "RAZORPAY_KEY_ID="):
            assert key in env_ex

    elif kind == "requirements":
        reqs = (BACKEND_DIR / "requirements.txt").read_text(encoding="utf-8").lower()
        assert case["pkg"].lower() in reqs

    elif kind == "alembic":
        target = BACKEND_DIR / case["rel"]
        assert target.exists() and target.stat().st_size > 0

    elif kind == "template":
        tpl = BACKEND_DIR / "templates" / case["name"]
        assert tpl.exists() and len(tpl.read_text(encoding="utf-8").strip()) > 0

    elif kind == "static":
        asset = BACKEND_DIR / "static" / case["rel"]
        assert asset.exists() and asset.stat().st_size > 0

    elif kind == "android_build":
        assert (ANDROID_DIR / "settings.gradle.kts").exists()
        assert (ANDROID_DIR / "gradlew").exists()
        assert (ANDROID_DIR / "app" / "build.gradle.kts").exists()

    elif kind == "health_endpoint":
        res = dep_env.run(client.get("/health"))
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "ok"
        assert "version" in body

    elif kind == "openapi_route":
        assert case["route"] in OPENAPI_SPEC["paths"]

    elif kind == "cors_config":
        env_name, raw_cors, expected = case["scenario"]
        s = Settings(
            DATABASE_URL="sqlite+aiosqlite:///./ci_tmp.db",
            SECRET_KEY="ci-secret-key-at-least-32-chars-long",
            APP_ENV=env_name,
            CORS_ORIGINS=raw_cors,
        )
        assert s.cors_origins_list == expected

    elif kind == "openapi_doc":
        res = dep_env.run(client.get("/openapi.json"))
        assert res.status_code == 200
        assert res.json()["info"]["title"]
