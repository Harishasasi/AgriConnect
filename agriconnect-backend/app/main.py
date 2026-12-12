from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.exceptions import HTTPException, RequestValidationError
import logging

logger = logging.getLogger(__name__)
from app.config import settings
from app.database import engine
from app.utils.cloudinary import init_cloudinary

# Import all routers
from app.routers import (
    auth,
    farmers,
    customers,
    products,
    orders,
    payments,
    admin,
    delivery,
    notifications,
    reports,
)


# ─── Lifespan (startup / shutdown) ───────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("AgriConnect API starting up...")
    init_cloudinary()

    # Test DB connection
    try:
        async with engine.begin() as conn:
            from sqlalchemy import text
            await conn.execute(text("SELECT 1"))
        print("Database connected successfully")
    except Exception as e:
        print(f"Database connection failed: {e}")
        print("   Start PostgreSQL or update DATABASE_URL in .env")

    yield

    # Shutdown
    await engine.dispose()
    print("AgriConnect API shutting down...")


from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# ─── Rate Limiter ─────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)

# ─── App instance ─────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AgriConnect — Smart E-Commerce Platform for Local Farmers.\n\n"
        "Connects farmers directly with customers, eliminating middlemen.\n\n"
        "**Roles:** Farmer | Customer | Admin"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    sanitized_errors = [
        {k: v for k, v in err.items() if k != "input"}
        for err in exc.errors()
    ]
    logger.warning(
        "Validation error on %s %s (%d field errors)",
        request.method,
        request.url.path,
        len(sanitized_errors),
    )
    return JSONResponse(
        status_code=422,
        content={"detail": jsonable_encoder(sanitized_errors)},
    )


# Mount static files and templates for Admin Panel
if not os.path.exists("static"):
    os.makedirs("static/css", exist_ok=True)
    os.makedirs("static/js", exist_ok=True)
if not os.path.exists("templates"):
    os.makedirs("templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ─── CORS ─────────────────────────────────────────────────────────────────────
if settings.APP_ENV == "development":
    _cors_origins = settings.cors_origins_list or [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:3000",
    ]
else:
    _cors_origins = [origin for origin in settings.cors_origins_list if origin != "*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


# ─── Global exception handlers ────────────────────────────────────────────────
@app.exception_handler(admin.AdminAuthRedirect)
async def admin_auth_redirect_handler(request: Request, exc: admin.AdminAuthRedirect):
    return RedirectResponse(url=exc.url, status_code=status.HTTP_303_SEE_OTHER)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if 300 <= exc.status_code < 400 and exc.headers and "Location" in exc.headers:
        return RedirectResponse(url=exc.headers["Location"], status_code=exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status_code": exc.status_code},
        headers=exc.headers,
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    if settings.DEBUG:
        import traceback
        detail = traceback.format_exc()
    else:
        detail = "An internal server error occurred"
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": detail, "status_code": 500},
    )


# ─── Health check ─────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
    }


# ─── Include all routers ──────────────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(farmers.router, prefix=API_PREFIX)
app.include_router(customers.router, prefix=API_PREFIX)
app.include_router(products.router, prefix=API_PREFIX)
app.include_router(orders.router, prefix=API_PREFIX)
app.include_router(payments.router, prefix=API_PREFIX)
app.include_router(admin.router, prefix=API_PREFIX)
app.include_router(delivery.router, prefix=API_PREFIX)
app.include_router(notifications.router, prefix=API_PREFIX)
app.include_router(reports.router, prefix=API_PREFIX)

from app.routers import reviews
app.include_router(reviews.router, prefix=API_PREFIX)


# ─── Root ─────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "🌱 Welcome to AgriConnect API",
        "docs": "/docs",
        "health": "/health",
        "version": settings.APP_VERSION,
    }
