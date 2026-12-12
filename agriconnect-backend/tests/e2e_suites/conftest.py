import pytest

import app.routers.auth as auth_router
import app.services.notification_service as notif_service
import app.utils.cache as cache_utils


async def _noop_async(*args, **kwargs):
    return None


@pytest.fixture(scope="session", autouse=True)
def fast_isolated_ci_runtime():
    """Disable missing local Redis waits, simulated OTP sleep, and rate caps across the e2e_suites session."""
    mp = pytest.MonkeyPatch()
    mp.setattr(cache_utils, "USE_REDIS", False)
    cache_utils._memory_cache.clear()
    mp.setattr(auth_router, "send_otp_sms", _noop_async)
    mp.setattr(notif_service, "send_notification", _noop_async)
    mp.setattr(auth_router.limiter, "enabled", False)
    yield
    cache_utils._memory_cache.clear()
    mp.undo()
