from __future__ import annotations

import asyncio
import os
import time
import uuid
from typing import Any, Dict, List

import pytest

from app.utils.security import create_access_token, decode_token
from tests.e2e_suites.helpers import BACKEND_DIR, ModuleTestEnv


PERF_GET_ROUTES = [
    "/health",
    "/",
    "/api/v1/products/categories",
    "/api/v1/products",
    "/api/v1/products/featured",
    "/api/v1/products?search=Tomato&page=1&page_size=20",
    "/api/v1/products?is_organic=true&sort_by=price_asc",
    "/api/v1/admin/",
    "/api/v1/admin/farmers",
    "/api/v1/admin/customers",
    "/api/v1/admin/products",
    "/api/v1/admin/orders",
    "/api/v1/admin/payments",
    "/api/v1/admin/reports",
]


def _build_500_perf_cases() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []

    # 1) 250 Single-Request Response Time SLA Checks (< 500ms)
    for i in range(250):
        route = PERF_GET_ROUTES[i % len(PERF_GET_ROUTES)]
        cases.append(
            {
                "id": f"PERF-SLA-{i+1:03d}",
                "kind": "latency_sla",
                "route": route,
                "sla_ms": 500.0,
            }
        )

    # 2) 150 Concurrent Async Burst Checks (5 parallel requests per burst)
    for i in range(150):
        route = PERF_GET_ROUTES[i % len(PERF_GET_ROUTES)]
        cases.append(
            {
                "id": f"PERF-BURST-{i+1:03d}",
                "kind": "concurrent_burst",
                "route": route,
                "concurrency": 5,
                "sla_ms": 1500.0,
            }
        )

    # 3) 100 Auth Token & Pagination Stress Throughput Checks
    for i in range(100):
        if i < 50:
            cases.append({"id": f"PERF-JWT-{i+1:03d}", "kind": "jwt_throughput", "batch": 20})
        else:
            cases.append(
                {
                    "id": f"PERF-PAGE-{i+1:03d}",
                    "kind": "pagination_stress",
                    "page": (i % 5) + 1,
                    "page_size": [5, 10, 20, 50][i % 4],
                }
            )

    assert len(cases) == 500
    return cases


PERF_CASES = _build_500_perf_cases()


@pytest.fixture(scope="module")
def perf_env(tmp_path_factory):
    orig_cwd = os.getcwd()
    os.chdir(BACKEND_DIR)
    tmp_dir = tmp_path_factory.mktemp("load_perf")
    with ModuleTestEnv(tmp_dir / "load_perf.db", seed=True, with_admin_login=True) as env:
        yield env
    os.chdir(orig_cwd)


@pytest.mark.parametrize("case", PERF_CASES, ids=[c["id"] for c in PERF_CASES])
def test_load_performance_suite(case: Dict[str, Any], perf_env: ModuleTestEnv):
    """Benchmark API latency SLAs, concurrent async bursts, JWT throughput, and pagination speed."""
    client = perf_env.client
    kind = case["kind"]

    if kind == "latency_sla":
        start = time.perf_counter()
        res = perf_env.run(client.get(case["route"]))
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        assert res.status_code == 200
        assert elapsed_ms < case["sla_ms"]

    elif kind == "concurrent_burst":
        async def _burst():
            return await asyncio.gather(*[client.get(case["route"]) for _ in range(case["concurrency"])])

        start = time.perf_counter()
        responses = perf_env.run(_burst())
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        assert all(r.status_code == 200 for r in responses)
        assert elapsed_ms < case["sla_ms"]

    elif kind == "jwt_throughput":
        start = time.perf_counter()
        uid = str(uuid.uuid4())
        for _ in range(case["batch"]):
            tok = create_access_token({"sub": uid, "role": "customer"})
            dec = decode_token(tok)
            assert dec["sub"] == uid
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        assert elapsed_ms < 500.0

    elif kind == "pagination_stress":
        start = time.perf_counter()
        res = perf_env.run(
            client.get(
                "/api/v1/products",
                params={"page": case["page"], "page_size": case["page_size"]},
            )
        )
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        assert res.status_code == 200
        assert elapsed_ms < 500.0
