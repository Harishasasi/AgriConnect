from __future__ import annotations

import os
import re
import socket
import subprocess
import sys
import time
from typing import Any, Dict, List

import pytest

from tests.e2e_suites.helpers import (
    BACKEND_DIR,
    TEST_ADMIN_EMAIL,
    TEST_PASSWORD,
    ModuleTestEnv,
    seed_standalone_db,
)


ADMIN_ROUTES_WITH_PARAMS = [
    ("/api/v1/admin/", {"": ""}),
    ("/api/v1/admin/farmers", {"search": "Ramesh"}),
    ("/api/v1/admin/customers", {"search": "Anita"}),
    ("/api/v1/admin/customers", {"search": "9876500001"}),
    ("/api/v1/admin/products", {"search": "Tomato"}),
    ("/api/v1/admin/products", {"status": "active"}),
    ("/api/v1/admin/products", {"status": "inactive"}),
    ("/api/v1/admin/orders", {"": ""}),
    ("/api/v1/admin/payments", {"": ""}),
    ("/api/v1/admin/payments", {"status": "success"}),
    ("/api/v1/admin/payments", {"method": "upi"}),
    ("/api/v1/admin/reports", {"": ""}),
    ("/api/v1/admin/products/new", {"": ""}),
]

VIEWPORTS = [
    (360, 780),
    (412, 915),
    (768, 1024),
    (1024, 768),
    (1280, 720),
    (1366, 768),
    (1440, 900),
    (1920, 1080),
]

SEARCH_TERMS = [
    "Tomato",
    "Mango",
    "Organic",
    "Ramesh",
    "Anita",
    "order_seed_001",
    "pay_seed_001",
    "Baramati",
    "Pune",
    "NonExistentSearchXYZ",
]


def _build_500_web_cases() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []

    # 1) 200 Authenticated Admin Portal & Query Rendering Cases
    for i in range(200):
        path, params = ADMIN_ROUTES_WITH_PARAMS[i % len(ADMIN_ROUTES_WITH_PARAMS)]
        vw, vh = VIEWPORTS[i % len(VIEWPORTS)]
        extra_search = SEARCH_TERMS[i % len(SEARCH_TERMS)]
        cases.append(
            {
                "id": f"WEB-PAGE-{i+1:03d}",
                "kind": "admin_page",
                "path": path,
                "params": params if i % 2 == 0 else {"search": extra_search},
                "viewport": (vw, vh),
                "use_selenium": i < 26,
            }
        )

    # 2) 150 Unauthenticated Browser Redirect Enforcement Cases
    protected_paths = [
        "/api/v1/admin/",
        "/api/v1/admin/farmers",
        "/api/v1/admin/customers",
        "/api/v1/admin/products",
        "/api/v1/admin/products/new",
        "/api/v1/admin/orders",
        "/api/v1/admin/payments",
        "/api/v1/admin/reports",
        "/api/v1/admin/customers/{customer_id}",
        "/api/v1/admin/products/{product_id}",
    ]
    for i in range(150):
        cases.append(
            {
                "id": f"WEB-AUTH-{i+1:03d}",
                "kind": "unauth_redirect",
                "path": protected_paths[i % len(protected_paths)],
                "query": f"?ref=check_{i+1}",
            }
        )

    # 3) 150 DOM, Detail Views, Static CSS, OpenAPI Docs & CSRF Landmarks
    detail_paths = [
        ("/api/v1/admin/login", "AgriConnect", "page"),
        ("/api/v1/admin/customers/{customer_id}", "Anita Sharma", "detail"),
        ("/api/v1/admin/products/{product_id}", "Organic Red Tomatoes", "detail"),
        ("/api/v1/admin/products/{product_id}/edit", "Organic Red Tomatoes", "detail"),
        ("/api/v1/admin/payments/{payment_id}", "pay_seed_001", "detail"),
        ("/docs", "Swagger UI", "docs"),
        ("/redoc", "ReDoc", "docs"),
        ("/static/css/admin.css", "--color-accent", "asset"),
        ("/api/v1/admin/", "csrf_token", "csrf"),
        ("/api/v1/admin/payments", "Total Payments", "kpi"),
    ]
    for i in range(150):
        path, expected_marker, subtype = detail_paths[i % len(detail_paths)]
        cases.append(
            {
                "id": f"WEB-DOM-{i+1:03d}",
                "kind": "dom_asset",
                "subtype": subtype,
                "path": path,
                "expected": expected_marker,
                "viewport": VIEWPORTS[i % len(VIEWPORTS)],
            }
        )

    assert len(cases) == 500
    return cases


WEB_CASES = _build_500_web_cases()


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture(scope="module")
def web_env(tmp_path_factory):
    orig_cwd = os.getcwd()
    os.chdir(BACKEND_DIR)
    tmp_dir = tmp_path_factory.mktemp("selenium_web")
    with ModuleTestEnv(tmp_dir / "selenium_web.db", seed=True, with_admin_login=True) as env:
        yield env
    os.chdir(orig_cwd)


@pytest.fixture(scope="module")
def optional_selenium_driver(tmp_path_factory):
    """Start headless Chrome + isolated uvicorn subprocess when ENABLE_SELENIUM=1 (CI); otherwise None."""
    if os.getenv("ENABLE_SELENIUM") != "1":
        yield None
        return

    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait

    live_db = tmp_path_factory.mktemp("selenium_live") / "live_selenium.db"
    # Seed isolated SQLite DB cleanly without touching web_env's FastAPI dependency overrides
    seed_standalone_db(live_db)

    port = _find_free_port()
    proc_env = {
        **os.environ,
        "DATABASE_URL": f"sqlite+aiosqlite:///{live_db.as_posix()}",
        "APP_ENV": "testing",
        "DEBUG": "false",
    }
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=str(BACKEND_DIR),
        env=proc_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    deadline = time.time() + 20.0
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                break
        except OSError:
            time.sleep(0.1)

    options = webdriver.ChromeOptions()
    options.page_load_strategy = "eager"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--remote-debugging-port=0")
    options.add_argument("--window-size=1280,720")

    driver = webdriver.Chrome(options=options)
    base_url = f"http://127.0.0.1:{port}"
    try:
        driver.get(f"{base_url}/api/v1/admin/login")
        driver.find_element(By.NAME, "email").send_keys(TEST_ADMIN_EMAIL)
        driver.find_element(By.NAME, "password").send_keys(TEST_PASSWORD)
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        WebDriverWait(driver, 10).until(lambda d: "/api/v1/admin/login" not in d.current_url)
        assert "/api/v1/admin" in driver.current_url
        yield {"driver": driver, "base_url": base_url}
    finally:
        driver.quit()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def _resolve_path(path: str, seeded: Dict[str, Any]) -> str:
    return (
        path.replace("{customer_id}", str(seeded["customer_id"]))
        .replace("{product_id}", str(seeded["product_ids"][0]))
        .replace("{payment_id}", str(seeded["payment_id"]))
    )


@pytest.mark.parametrize("case", WEB_CASES, ids=[c["id"] for c in WEB_CASES])
def test_selenium_web_portal_suite(case: Dict[str, Any], web_env: ModuleTestEnv, optional_selenium_driver):
    """Verify AgriConnect web Admin UI, DOM elements, CSS styling, OpenAPI docs, and auth redirects."""
    client = web_env.client
    seeded = web_env.seeded
    kind = case["kind"]

    if kind == "admin_page":
        path = _resolve_path(case["path"], seeded)
        params = {k: v for k, v in case["params"].items() if k}
        if optional_selenium_driver is not None and case.get("use_selenium"):
            drv = optional_selenium_driver["driver"]
            base_url = optional_selenium_driver["base_url"]
            vw, vh = case["viewport"]
            drv.set_window_size(vw, vh)
            qs = "&".join(f"{k}={v}" for k, v in params.items())
            target_url = f"{base_url}{path}" + (f"?{qs}" if qs else "")
            drv.get(target_url)
            assert "AgriConnect" in drv.title or "AgriConnect" in drv.page_source
            assert drv.execute_script("return document.readyState") in ("interactive", "complete")
        else:
            res = web_env.run(client.get(path, params=params))
            assert res.status_code == 200
            assert "AgriConnect" in res.text
            assert "<!DOCTYPE html>" in res.text or "<html" in res.text

    elif kind == "unauth_redirect":
        from httpx import ASGITransport, AsyncClient
        from app.main import app as fastapi_app

        path = _resolve_path(case["path"], seeded) + case["query"]

        async def _anon_get():
            async with AsyncClient(transport=ASGITransport(app=fastapi_app), base_url="http://test") as anon:
                return await anon.get(path, follow_redirects=False)

        res = web_env.run(_anon_get())
        assert res.status_code in (303, 307)
        assert "/api/v1/admin/login" in res.headers.get("location", "")

    elif kind == "dom_asset":
        path = _resolve_path(case["path"], seeded)
        if case["subtype"] == "page" and optional_selenium_driver is not None:
            drv = optional_selenium_driver["driver"]
            base_url = optional_selenium_driver["base_url"]
            vw, vh = case["viewport"]
            drv.set_window_size(vw, vh)
            drv.get(f"{base_url}{path}")
            assert case["expected"] in drv.page_source
        else:
            res = web_env.run(client.get(path))
            assert res.status_code == 200
            if case["subtype"] == "csrf":
                assert re.search(r'name="csrf_token" value="[^"]+"', res.text)
            elif case["subtype"] == "asset":
                assert len(res.text.strip()) > 100
            else:
                assert case["expected"] in res.text
