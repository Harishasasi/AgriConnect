# AgriConnect — Smart E-Commerce Platform for Local Farmers
## Complete Build Plan & Phase-by-Phase AI Prompts
### Tech Stack: Kotlin (Android) + FastAPI (Python)

---

## 🧭 Project Summary

**AgriConnect** is a native Android marketplace connecting local farmers directly with customers. Three roles — Farmer, Customer, Admin — with geo-location product discovery, pre-orders, real-time order tracking, route-optimized delivery, Razorpay UPI/card payments, FCM push notifications, and analytics dashboards.

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| **Mobile App** | Kotlin + Jetpack Compose (Android) |
| **Architecture** | MVVM + Clean Architecture + Hilt DI |
| **Navigation** | Jetpack Navigation Component |
| **Networking** | Retrofit 2 + OkHttp + Gson |
| **Local DB** | Room Database |
| **State** | StateFlow + ViewModel + LiveData |
| **Backend** | FastAPI (Python 3.12) |
| **ORM** | SQLAlchemy 2.0 (async) |
| **Database** | PostgreSQL 15 |
| **Cache** | Redis 7 |
| **Auth** | JWT (python-jose) + OTP (MSG91/Twilio) |
| **Payments** | Razorpay Android SDK + FastAPI webhook |
| **Maps** | Google Maps SDK for Android |
| **Push** | Firebase Cloud Messaging (FCM) |
| **Images** | Cloudinary + Coil (Android) |
| **Deployment** | Docker + Cloud Run (GCP) |

---

## 📋 Build Phases at a Glance

| Phase | Name | Est. Days |
|---|---|---|
| **1** | Project Setup — Android + FastAPI Scaffold | 2 |
| **2** | Database Design & SQLAlchemy Models | 2 |
| **3** | Authentication Module (JWT + OTP) | 3 |
| **4** | Farmer Module | 4 |
| **5** | Customer Module — Discovery & Search | 3 |
| **6** | Cart, Checkout & Razorpay Payment | 3 |
| **7** | Admin Panel (Web — FastAPI + Jinja2 or separate app) | 3 |
| **8** | Delivery Management & Route Optimization | 2 |
| **9** | Notifications (FCM) + Reviews & Ratings | 2 |
| **10** | Reports & Analytics | 2 |
| **11** | Geo-Location & Smart Algorithms | 2 |
| **12** | Polish, Testing & Deployment | 3 |

**Total: ~31 working days**

---
---

# 🚀 PHASE 1 — Project Setup: Android + FastAPI Scaffold

## Goal
Bootstrap both the Kotlin Android project and FastAPI Python backend with correct folder structures, dependencies, and base architecture wired up.

---

## 📝 Build Prompt — Phase 1

```
You are a senior Android developer (Kotlin + Jetpack Compose) and senior Python backend
developer (FastAPI). 

PROJECT: AgriConnect — Smart E-Commerce Platform for Local Farmers

TASK: Set up the complete project structure for both the Android app and the FastAPI backend.

════════════════════════════════════════════════
PART A — FASTAPI BACKEND
════════════════════════════════════════════════

PROJECT STRUCTURE:
agriconnect-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app entry, CORS, routers
│   ├── config.py                # Settings via pydantic-settings
│   ├── database.py              # Async SQLAlchemy engine + session
│   ├── dependencies.py          # get_db, get_current_user, role deps
│   │
│   ├── models/                  # SQLAlchemy ORM models
│   │   ├── farmer.py
│   │   ├── customer.py
│   │   ├── product.py
│   │   ├── order.py
│   │   ├── payment.py
│   │   ├── delivery.py
│   │   ├── review.py
│   │   └── notification.py
│   │
│   ├── schemas/                 # Pydantic request/response schemas
│   │   ├── auth.py
│   │   ├── farmer.py
│   │   ├── customer.py
│   │   ├── product.py
│   │   ├── order.py
│   │   ├── payment.py
│   │   └── common.py
│   │
│   ├── routers/                 # APIRouter groups
│   │   ├── auth.py
│   │   ├── farmers.py
│   │   ├── customers.py
│   │   ├── products.py
│   │   ├── orders.py
│   │   ├── payments.py
│   │   ├── admin.py
│   │   ├── delivery.py
│   │   ├── notifications.py
│   │   └── reports.py
│   │
│   ├── services/                # Business logic layer
│   │   ├── auth_service.py
│   │   ├── product_service.py
│   │   ├── order_service.py
│   │   ├── payment_service.py
│   │   ├── delivery_service.py
│   │   ├── notification_service.py
│   │   └── geo_service.py
│   │
│   └── utils/
│       ├── security.py          # JWT helpers, password hashing
│       ├── otp.py               # OTP generation + SMS send
│       ├── cloudinary.py        # Image upload helpers
│       └── exceptions.py       # Custom HTTPException subclasses
│
├── alembic/                     # Database migrations
├── tests/
├── .env
├── requirements.txt
├── Dockerfile
└── docker-compose.yml

DEPENDENCIES (requirements.txt):
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlalchemy[asyncio]==2.0.35
asyncpg==0.29.0
alembic==1.13.2
pydantic==2.8.2
pydantic-settings==2.4.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.9
redis[asyncio]==5.0.8
httpx==0.27.0
cloudinary==1.41.0
razorpay==1.4.1
firebase-admin==6.5.0
Pillow==10.4.0
pytest==8.3.2
pytest-asyncio==0.23.8
httpx==0.27.0

IMPLEMENTATION:

1. app/main.py:
   - Create FastAPI app with title, version, description
   - Add CORSMiddleware (allow all origins in dev)
   - Include all routers with prefix /api/v1
   - Add health check endpoint GET /health → { status: "ok", version: "1.0.0" }
   - Add global exception handler for HTTPException and generic Exception
   - Lifespan context manager for startup (DB check) and shutdown

2. app/config.py:
   - Use pydantic BaseSettings
   - Fields: DATABASE_URL, REDIS_URL, SECRET_KEY, ALGORITHM="HS256",
     ACCESS_TOKEN_EXPIRE_MINUTES=10080 (7 days), RAZORPAY_KEY_ID,
     RAZORPAY_KEY_SECRET, CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY,
     CLOUDINARY_API_SECRET, GOOGLE_MAPS_API_KEY, FIREBASE_CREDENTIALS_JSON

3. app/database.py:
   - AsyncEngine with create_async_engine
   - AsyncSessionLocal factory
   - Base = declarative_base()
   - async get_db() dependency

4. All routers: stub every endpoint returning {"message": "endpoint stub"} for now

════════════════════════════════════════════════
PART B — KOTLIN ANDROID APP
════════════════════════════════════════════════

PROJECT STRUCTURE (inside Android Studio):
app/
├── src/main/
│   ├── java/com/agriconnect/
│   │   ├── AgriConnectApp.kt          # Application class (Hilt)
│   │   │
│   │   ├── data/
│   │   │   ├── local/
│   │   │   │   ├── AgriConnectDatabase.kt   # Room DB
│   │   │   │   ├── dao/
│   │   │   │   │   ├── ProductDao.kt
│   │   │   │   │   ├── CartDao.kt
│   │   │   │   │   └── NotificationDao.kt
│   │   │   │   └── entities/
│   │   │   │       ├── ProductEntity.kt
│   │   │   │       ├── CartEntity.kt
│   │   │   │       └── NotificationEntity.kt
│   │   │   │
│   │   │   ├── remote/
│   │   │   │   ├── ApiService.kt          # Retrofit interface
│   │   │   │   ├── ApiClient.kt           # OkHttp + Retrofit setup
│   │   │   │   └── dto/                   # Data Transfer Objects
│   │   │   │       ├── AuthDto.kt
│   │   │   │       ├── ProductDto.kt
│   │   │   │       ├── OrderDto.kt
│   │   │   │       └── CommonDto.kt
│   │   │   │
│   │   │   └── repository/
│   │   │       ├── AuthRepository.kt
│   │   │       ├── ProductRepository.kt
│   │   │       ├── OrderRepository.kt
│   │   │       ├── CartRepository.kt
│   │   │       └── NotificationRepository.kt
│   │   │
│   │   ├── domain/
│   │   │   ├── model/                    # Clean domain models
│   │   │   │   ├── User.kt
│   │   │   │   ├── Product.kt
│   │   │   │   ├── Order.kt
│   │   │   │   └── Cart.kt
│   │   │   └── usecase/
│   │   │       ├── LoginUseCase.kt
│   │   │       ├── GetProductsUseCase.kt
│   │   │       ├── PlaceOrderUseCase.kt
│   │   │       └── GetRecommendationsUseCase.kt
│   │   │
│   │   ├── presentation/
│   │   │   ├── theme/
│   │   │   │   ├── Color.kt
│   │   │   │   ├── Type.kt
│   │   │   │   ├── Shape.kt
│   │   │   │   └── Theme.kt
│   │   │   │
│   │   │   ├── navigation/
│   │   │   │   └── NavGraph.kt
│   │   │   │
│   │   │   ├── common/                   # Shared Composables
│   │   │   │   ├── AgriButton.kt
│   │   │   │   ├── AgriTextField.kt
│   │   │   │   ├── AgriCard.kt
│   │   │   │   ├── LoadingScreen.kt
│   │   │   │   ├── ErrorScreen.kt
│   │   │   │   ├── BottomNavBar.kt
│   │   │   │   └── TopAppBar.kt
│   │   │   │
│   │   │   ├── splash/
│   │   │   ├── auth/
│   │   │   ├── farmer/
│   │   │   ├── customer/
│   │   │   ├── cart/
│   │   │   ├── order/
│   │   │   └── admin/
│   │   │
│   │   └── di/
│   │       ├── AppModule.kt
│   │       ├── NetworkModule.kt
│   │       ├── DatabaseModule.kt
│   │       └── RepositoryModule.kt
│   │
│   └── res/
│       ├── drawable/       # vector assets, icons
│       ├── font/           # Poppins, Nunito
│       └── values/
│           ├── strings.xml
│           └── themes.xml

GRADLE DEPENDENCIES (app/build.gradle.kts):
// Compose
implementation("androidx.compose.ui:ui:1.6.8")
implementation("androidx.compose.material3:material3:1.2.1")
implementation("androidx.compose.ui:ui-tooling-preview:1.6.8")
implementation("androidx.activity:activity-compose:1.9.0")

// Navigation
implementation("androidx.navigation:navigation-compose:2.7.7")

// Hilt
implementation("com.google.dagger:hilt-android:2.51.1")
implementation("androidx.hilt:hilt-navigation-compose:1.2.0")
kapt("com.google.dagger:hilt-compiler:2.51.1")

// ViewModel + Lifecycle
implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.3")
implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.3")

// Retrofit + Networking
implementation("com.squareup.retrofit2:retrofit:2.11.0")
implementation("com.squareup.retrofit2:converter-gson:2.11.0")
implementation("com.squareup.okhttp3:okhttp:4.12.0")
implementation("com.squareup.okhttp3:logging-interceptor:4.12.0")

// Room
implementation("androidx.room:room-runtime:2.6.1")
implementation("androidx.room:room-ktx:2.6.1")
kapt("androidx.room:room-compiler:2.6.1")

// Coil (image loading)
implementation("io.coil-kt:coil-compose:2.6.0")

// Google Maps
implementation("com.google.maps.android:maps-compose:4.4.1")
implementation("com.google.android.gms:play-services-maps:19.0.0")
implementation("com.google.android.gms:play-services-location:21.3.0")

// Firebase
implementation(platform("com.google.firebase:firebase-bom:33.1.2"))
implementation("com.google.firebase:firebase-messaging-ktx")
implementation("com.google.firebase:firebase-analytics-ktx")

// Razorpay
implementation("com.razorpay:checkout:1.6.40")

// DataStore (token storage)
implementation("androidx.datastore:datastore-preferences:1.1.1")

// Coroutines
implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.1")

DESIGN THEME (Color.kt):
val FarmerGreen = Color(0xFF2E7D32)
val FarmerGreenLight = Color(0xFF4CAF50)
val FarmerGreenDark = Color(0xFF1B5E20)
val HarvestGold = Color(0xFFFF8F00)
val HarvestGoldLight = Color(0xFFFFB300)
val SkyAccent = Color(0xFF00ACC1)
val SurfaceWarm = Color(0xFFFAFAF7)
val SurfaceMint = Color(0xFFF1F8E9)
val TextPrimary = Color(0xFF1A2E1A)
val TextSecondary = Color(0xFF4A5E4A)
val TextMuted = Color(0xFF8A9A8A)
val ErrorRed = Color(0xFFD32F2F)
val WarningOrange = Color(0xFFF57C00)
val SuccessGreen = Color(0xFF388E3C)

Typography: Use "Poppins" for headings, "Nunito" for body.
Add fonts to res/font/ and reference in Type.kt.

MATERIAL 3 THEME:
- LightColorScheme using FarmerGreen as primary
- DarkColorScheme support
- Custom shapes: small=8dp, medium=16dp, large=24dp

DELIVERABLES:
- FastAPI backend running on port 8000 with all stub routes
- /docs Swagger UI accessible and showing all endpoints
- Android project compiles with all dependencies resolved
- Hilt DI wired up (AppModule, NetworkModule, DatabaseModule)
- Design theme complete (colors, typography, shapes)
- All base Composable components built (Button, TextField, Card, Loading, Error)
- NavGraph skeleton with all route destinations defined
- Retrofit ApiService interface with all endpoint signatures (stubs)
- Room database with 3 entities (Product, Cart, Notification) and DAOs
```

---
---

# 🗄️ PHASE 2 — Database Design & SQLAlchemy Models

## Goal
Design all PostgreSQL tables and implement full SQLAlchemy async models, Pydantic schemas, and Alembic migrations.

---

## 📝 Build Prompt — Phase 2

```
You are a senior Python backend developer specializing in FastAPI and SQLAlchemy 2.0.

PROJECT: AgriConnect

TASK: Design all database tables, implement SQLAlchemy async ORM models,
Pydantic schemas, and Alembic migrations.

════════════════════════════════════════════════
SQLALCHEMY MODELS
════════════════════════════════════════════════

Use SQLAlchemy 2.0 Mapped[] syntax with async support.
All models inherit from Base (declarative_base).
Use UUID primary keys via uuid.uuid4.

FILE: app/models/farmer.py
class Farmer(Base):
    __tablename__ = "farmers"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100))
    mobile: Mapped[str] = mapped_column(String(15), unique=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String)
    farm_name: Mapped[Optional[str]] = mapped_column(String(200))
    farm_address: Mapped[Optional[str]] = mapped_column(Text)
    village: Mapped[Optional[str]] = mapped_column(String(100))
    district: Mapped[Optional[str]] = mapped_column(String(100))
    state: Mapped[Optional[str]] = mapped_column(String(100))
    pincode: Mapped[Optional[str]] = mapped_column(String(10))
    latitude: Mapped[Optional[float]] = mapped_column(Numeric(10, 8))
    longitude: Mapped[Optional[float]] = mapped_column(Numeric(11, 8))
    aadhaar_number: Mapped[Optional[str]] = mapped_column(String(12))
    bank_account: Mapped[Optional[str]] = mapped_column(String(20))
    ifsc_code: Mapped[Optional[str]] = mapped_column(String(11))
    upi_id: Mapped[Optional[str]] = mapped_column(String(100))
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    profile_image: Mapped[Optional[str]] = mapped_column(String(500))
    fcm_token: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    # relationships
    products: Mapped[List["Product"]] = relationship(back_populates="farmer")

FILE: app/models/customer.py
class Customer(Base):
    __tablename__ = "customers"
    id, name, phone, email, password_hash, address, pincode,
    latitude, longitude, is_active, fcm_token, created_at
    # relationships: orders, cart_items, reviews

FILE: app/models/admin.py
class Admin(Base):
    __tablename__ = "admins"
    id, name, email, password_hash, created_at

FILE: app/models/product.py
class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    icon: Mapped[Optional[str]]  -- emoji or icon url
    slug: Mapped[str] = mapped_column(String(100), unique=True)

class Product(Base):
    __tablename__ = "products"
    id, farmer_id (FK→farmers), category_id (FK→categories),
    name, description, image_url, is_organic (bool),
    quantity (Numeric), unit (kg/litre/piece),
    price_per_unit (Numeric), stock_available (Numeric),
    harvest_date (Date), expiry_date (Date),
    delivery_radius_km (int, default=20),
    latitude (Numeric), longitude (Numeric),
    is_active (bool, default=True), is_approved (bool, default=False),
    search_vector (TSVECTOR — for full text search),
    created_at, updated_at

FILE: app/models/order.py
class Cart(Base):
    __tablename__ = "carts"
    id, customer_id (FK), product_id (FK), quantity (Numeric),
    saved_for_later (bool, default=False), created_at

class Order(Base):
    __tablename__ = "orders"
    id, customer_id (FK), total_amount, delivery_charge,
    gst_amount, discount_amount, final_amount,
    delivery_address (Text), delivery_latitude, delivery_longitude,
    status (Enum: placed/preparing/packed/out_for_delivery/delivered/cancelled),
    payment_status (Enum: pending/success/failed),
    notes (Text), created_at, updated_at

class OrderItem(Base):
    __tablename__ = "order_items"
    id, order_id (FK→orders, CASCADE), product_id (FK),
    farmer_id (FK), quantity, unit_price, subtotal

class PreOrder(Base):
    __tablename__ = "pre_orders"
    id, customer_id, product_id, quantity,
    expected_harvest_date (Date),
    status (pending/confirmed/cancelled/ready),
    created_at

FILE: app/models/payment.py
class Payment(Base):
    __tablename__ = "payments"
    id, order_id (FK), razorpay_order_id (unique),
    razorpay_payment_id, method, amount,
    status (pending/success/failed/refunded),
    paid_at (DateTime), created_at

FILE: app/models/delivery.py
class DeliveryAssignment(Base):
    __tablename__ = "delivery_assignments"
    id, order_id (FK, unique), delivery_partner_name,
    delivery_partner_phone, vehicle_number,
    optimized_route (JSONB),  -- [{lat, lng, order_id, address}]
    estimated_delivery_time (DateTime),
    status (assigned/picked_up/out_for_delivery/delivered/failed),
    delivered_at, failure_reason, created_at

FILE: app/models/review.py
class Review(Base):
    __tablename__ = "reviews"
    id, customer_id, product_id, farmer_id, order_id,
    rating (Integer, check 1-5), review_text (Text), created_at
    UniqueConstraint(customer_id, order_id, product_id)

FILE: app/models/notification.py
class Notification(Base):
    __tablename__ = "notifications"
    id (UUID), user_id (UUID), user_type (farmer/customer/admin),
    title, message, type (order/payment/delivery/general),
    is_read (bool, default=False), created_at

class OTP(Base):
    __tablename__ = "otps"
    id (Serial), mobile, otp (6-char), expires_at, is_used (bool), created_at

════════════════════════════════════════════════
PYDANTIC SCHEMAS
════════════════════════════════════════════════

FILE: app/schemas/auth.py
class FarmerRegisterRequest(BaseModel):
    name, mobile, email, password, confirm_password
    farm_name, farm_address, village, district, state, pincode
    latitude, longitude (Optional)
    aadhaar_number, bank_account, ifsc_code, upi_id (Optional)

class CustomerRegisterRequest(BaseModel):
    name, phone, email, password, confirm_password
    address, pincode, latitude (Optional), longitude (Optional)

class LoginRequest(BaseModel):
    identifier: str  # email or mobile
    password: str
    role: Literal["farmer", "customer", "admin"]

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserInfo

class OTPVerifyRequest(BaseModel):
    user_id: UUID, user_type: str, otp: str

FILE: app/schemas/product.py
class ProductCreate(BaseModel):
    name, category_id, is_organic, quantity, unit, price_per_unit
    stock_available, harvest_date, expiry_date, description
    delivery_radius_km, latitude, longitude

class ProductResponse(BaseModel):
    id, name, category, is_organic, price_per_unit, unit
    stock_available, farmer_name, farm_village, distance_km
    image_url, harvest_date, is_active, is_approved
    avg_rating: float, review_count: int

FILE: app/schemas/order.py
class CartAddRequest(BaseModel):
    product_id: UUID, quantity: float

class OrderCreateRequest(BaseModel):
    delivery_address: str
    delivery_latitude: float, delivery_longitude: float
    notes: Optional[str]

class OrderResponse(BaseModel):
    id, status, payment_status, final_amount
    items: List[OrderItemResponse]
    created_at, delivery_assignment: Optional[DeliveryInfo]

════════════════════════════════════════════════
ALEMBIC MIGRATIONS
════════════════════════════════════════════════

1. Initialize Alembic:
   alembic init alembic
   
2. Configure alembic/env.py to use async engine and import all models

3. Create initial migration:
   alembic revision --autogenerate -m "initial_tables"
   alembic upgrade head

4. Seed data migration (separate):
   alembic revision -m "seed_categories_and_admin"
   -- Insert 6 categories: Vegetables 🥦, Fruits 🍎, Grains 🌾, Dairy 🥛, Flowers 🌸, Herbs 🌿
   -- Insert 1 admin: admin@agriconnect.com / Admin@123
   -- Insert 3 sample farmers (is_approved=True) + 10 sample products

5. Add PostgreSQL function for haversine distance:
   CREATE OR REPLACE FUNCTION haversine_km(lat1 float, lon1 float, lat2 float, lon2 float)
   RETURNS float AS $$
   BEGIN
     RETURN 6371 * acos(
       LEAST(1.0, cos(radians(lat1)) * cos(radians(lat2)) *
       cos(radians(lon2) - radians(lon1)) +
       sin(radians(lat1)) * sin(radians(lat2)))
     );
   END;
   $$ LANGUAGE plpgsql IMMUTABLE;

6. Add GIN index for full-text search on products

DELIVERABLES:
- All 12 SQLAlchemy models complete with relationships
- All Pydantic schemas for request/response
- Alembic migrations running cleanly
- Seed data inserted (categories, admin, sample farmers+products)
- haversine_km PostgreSQL function created
- GIN full-text search index on products
```

---
---

# 🔐 PHASE 3 — Authentication Module

## Goal
Production-grade auth for all 3 roles — JWT tokens, OTP verification, password recovery — on both FastAPI backend and Kotlin Android frontend.

---

## 📝 Build Prompt — Phase 3

```
You are a senior full-stack developer (FastAPI + Kotlin Jetpack Compose).

PROJECT: AgriConnect

TASK: Implement the complete authentication module.

════════════════════════════════════════════════
BACKEND — FastAPI Auth
════════════════════════════════════════════════

FILE: app/utils/security.py
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain: str, hashed: str) -> bool
def get_password_hash(password: str) -> str
def create_access_token(data: dict, expires_delta: Optional[timedelta]) -> str
def decode_token(token: str) -> dict  # raises HTTPException 401 if invalid

FILE: app/utils/otp.py
import random, string
def generate_otp() -> str:
    return ''.join(random.choices(string.digits, k=6))

async def send_otp_sms(mobile: str, otp: str):
    # Integrate MSG91 API (HTTP POST)
    # If no key configured: just print(f"OTP for {mobile}: {otp}")
    pass

FILE: app/routers/auth.py — implement all endpoints:

POST /api/v1/auth/register/farmer
  - Validate fields (email unique, mobile unique, passwords match)
  - Hash password
  - Create farmer record (is_approved=False, is_active=False)
  - Generate 6-digit OTP, store in otps table (expires 10 min)
  - Send SMS via send_otp_sms()
  - Return 201: {user_id, message: "OTP sent to mobile"}

POST /api/v1/auth/register/customer
  - Same flow, customer table, is_active=False until OTP verified

POST /api/v1/auth/verify-otp
  Body: {user_id, user_type, otp}
  - Find OTP record, check not expired, not used
  - Mark otp.is_used = True
  - Set user.is_active = True
  - Create JWT: {sub: str(user_id), role: user_type, name: user.name}
  - Return TokenResponse

POST /api/v1/auth/login
  Body: {identifier, password, role}
  - Find user in correct table (email OR mobile search)
  - verify_password()
  - If farmer: check is_approved (raise 403 "Account pending admin approval")
  - Check is_active
  - Create and return JWT + user info

POST /api/v1/auth/forgot-password
  Body: {mobile, role}
  - Verify user exists → generate + send OTP

POST /api/v1/auth/reset-password
  Body: {mobile, role, otp, new_password}
  - Verify OTP → hash + save new password

POST /api/v1/auth/resend-otp
  Body: {user_id, user_type}

PUT /api/v1/auth/fcm-token
  Protected: update FCM token for push notifications
  Body: {fcm_token: str}

FILE: app/dependencies.py
async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    payload = decode_token(token)
    role = payload.get("role")
    user_id = payload.get("sub")
    # fetch from correct table based on role
    # raise 401 if not found
    return {"user": user_obj, "role": role}

def require_role(*roles):
    def dependency(current_user = Depends(get_current_user)):
        if current_user["role"] not in roles:
            raise HTTPException(403, "Insufficient permissions")
        return current_user
    return Depends(dependency)

════════════════════════════════════════════════
ANDROID — Auth Screens (Jetpack Compose)
════════════════════════════════════════════════

FILE: presentation/auth/AuthViewModel.kt
class AuthViewModel @Inject constructor(
    private val loginUseCase: LoginUseCase,
    private val registerUseCase: RegisterUseCase,
    private val dataStore: DataStore<Preferences>
) : ViewModel() {
    val loginState: StateFlow<UiState<TokenResponse>> = ...
    val registerState: StateFlow<UiState<RegisterResponse>> = ...
    
    fun login(identifier: String, password: String, role: String)
    fun registerFarmer(request: FarmerRegisterRequest)
    fun registerCustomer(request: CustomerRegisterRequest)
    fun verifyOtp(userId: String, userType: String, otp: String)
    fun forgotPassword(mobile: String, role: String)
    fun saveToken(token: String, role: String)  // in DataStore
    fun logout()
}

sealed class UiState<out T> {
    object Idle : UiState<Nothing>()
    object Loading : UiState<Nothing>()
    data class Success<T>(val data: T) : UiState<T>()
    data class Error(val message: String) : UiState<Nothing>()
}

FILE: presentation/splash/SplashScreen.kt
@Composable
fun SplashScreen(navController: NavController) {
    // DREAM UI: Full screen vibrant green gradient background with subtle floating particle animation
    // AgriConnect logo (large text, Poppins Bold, glowing shadow)
    // "Farm Fresh. Direct to You." tagline with fluid slide-up and fade-in animation
    // Logo scale animation (0.8f → 1.0f over 800ms) with bouncy spring effect
    // After 2000ms: check DataStore for token
    //   → if token + role == "farmer" → navigate to FarmerHome, clearBackStack
    //   → if token + role == "customer" → navigate to CustomerHome, clearBackStack
    //   → else → navigate to LandingScreen
}

FILE: presentation/auth/LandingScreen.kt
@Composable
fun LandingScreen(navController: NavController) {
    // DREAM UI: Beautiful hero with full gradient background and parallax scrolling
    // AgriConnect logo + tagline
    // Animated illustration (LottieAnimation or custom Canvas drawing of farm with fluid motion graphics)
    // Feature highlights: 3 Glassmorphism cards (No Middlemen, Fresh Daily, Doorstep Delivery)
    // Two CTA buttons (Floating 3D effect, glowing hover):
    //   "I'm a Farmer" → Register (role=farmer) 
    //   "Shop Fresh Produce" → Register (role=customer)
    // "Already have an account? Login" text button
}

FILE: presentation/auth/LoginScreen.kt
@Composable
fun LoginScreen(navController: NavController, viewModel: AuthViewModel = hiltViewModel()) {
    // DREAM UI: Premium dark mode or clean minimalist surface depending on theme
    // Tab row: Farmer | Customer | Admin (with icon, smooth animated indicator)
    // Glassmorphism form container with soft dynamic shadows
    // Email/Mobile field + Password field with show/hide toggle and fluid label transitions
    // "Forgot Password?" TextButton
    // Primary "Login" button with glowing effect and loading indicator (shimmer/pulse)
    // "Register" link at bottom
    // Collect loginState, show SnackBar on error, navigate on success
}

FILE: presentation/auth/FarmerRegisterScreen.kt
@Composable
fun FarmerRegisterScreen(navController: NavController, viewModel: AuthViewModel = hiltViewModel()) {
    // Multi-step wizard using HorizontalPager + PagerState
    // Step 1 - Personal Info: name, mobile, email, password, confirm_password
    // Step 2 - Farm Details: farm_name, farm_address, village, district, state, pincode
    // Step 3 - Bank & Location: aadhaar, bank_account, ifsc, upi_id
    //          + "Use My GPS Location" button → calls Fused Location API
    // Progress indicator: 3 dots or "Step 1/3" text
    // Back/Next/Submit buttons
    // Inline field validation before advancing steps
}

FILE: presentation/auth/CustomerRegisterScreen.kt
@Composable
fun CustomerRegisterScreen(navController: NavController, viewModel: AuthViewModel = hiltViewModel()) {
    // Single scrollable form:
    // name, phone, email, password, confirm_password, address, pincode
    // "Use My Location" FAB → Fused Location
    // Submit button
}

FILE: presentation/auth/OTPVerificationScreen.kt
@Composable
fun OTPVerificationScreen(navController: NavController, userId: String, userType: String) {
    // DREAM UI: Clean minimalist surface
    // "Verify Your Number" title
    // Subtitle showing masked mobile: "OTP sent to +91 ****1234"
    // 6 OTP input boxes (Sleek 3D indented boxes, auto-focus next on input with micro-bounce animation)
    // Countdown timer (60 seconds) text: "Resend in 45s"
    // After countdown: "Resend OTP" clickable text
    // Animated success checkmark (scale + alpha animation, glowing green) on correct OTP
}

FILE: data/local/UserDataStore.kt
// DataStore<Preferences> for storing:
// - access_token
// - user_role (farmer/customer/admin)
// - user_id
// - user_name
// Suspend functions: saveToken(), getToken(), clearToken()

FILE: data/remote/ApiService.kt — Auth endpoints:
interface ApiService {
    @POST("auth/register/farmer")
    suspend fun registerFarmer(@Body request: FarmerRegisterRequest): Response<RegisterResponse>
    
    @POST("auth/register/customer")
    suspend fun registerCustomer(@Body request: CustomerRegisterRequest): Response<RegisterResponse>
    
    @POST("auth/verify-otp")
    suspend fun verifyOtp(@Body request: OTPVerifyRequest): Response<TokenResponse>
    
    @POST("auth/login")
    suspend fun login(@Body request: LoginRequest): Response<TokenResponse>
    
    @POST("auth/forgot-password")
    suspend fun forgotPassword(@Body request: ForgotPasswordRequest): Response<MessageResponse>
    
    @POST("auth/reset-password")
    suspend fun resetPassword(@Body request: ResetPasswordRequest): Response<MessageResponse>
}

FILE: data/remote/ApiClient.kt
// OkHttp with:
// - Logging interceptor (DEBUG builds only)
// - AuthInterceptor: reads token from DataStore, adds "Authorization: Bearer {token}" header
// - connectTimeout 30s, readTimeout 30s

DELIVERABLES:
- All 7 auth API endpoints working with validation
- JWT creation and verification
- OTP flow (SMS or console fallback)
- SplashScreen with auto-login
- LandingScreen with premium UI
- LoginScreen (3 tabs)
- FarmerRegisterScreen (3-step wizard)
- CustomerRegisterScreen
- OTPVerificationScreen (6-box input)
- DataStore token persistence
- AuthInterceptor adding Bearer token
- Post-login navigation to correct role home
```

---
---

# 🌾 PHASE 4 — Farmer Module

## Goal
Complete Farmer experience: Dashboard with stats & charts, Product CRUD with image upload, Order management, and Earnings.

---

## 📝 Build Prompt — Phase 4

```
You are a senior full-stack developer (FastAPI + Kotlin Jetpack Compose).

PROJECT: AgriConnect

TASK: Build the complete Farmer Module.

════════════════════════════════════════════════
BACKEND — Farmer FastAPI Routes
════════════════════════════════════════════════

FILE: app/routers/farmers.py (all protected with role="farmer")

GET  /api/v1/farmers/profile
PUT  /api/v1/farmers/profile          (update name, address, upi_id, profile_image)
POST /api/v1/farmers/products         (multipart/form-data with image)
GET  /api/v1/farmers/products         (paginated, ?status=active|inactive|all)
GET  /api/v1/farmers/products/{id}
PUT  /api/v1/farmers/products/{id}    (multipart/form-data)
DELETE /api/v1/farmers/products/{id}  (soft delete: is_active=False)
GET  /api/v1/farmers/orders           (?status=all|placed|preparing|packed|delivered, paginated)
PUT  /api/v1/farmers/orders/{order_item_id}/status  (preparing | packed)
GET  /api/v1/farmers/dashboard        (aggregated stats)
GET  /api/v1/farmers/earnings/daily   (?days=7)
GET  /api/v1/farmers/earnings/monthly (?months=12)

Dashboard endpoint SQL aggregations:
SELECT
  (SELECT COUNT(*) FROM products WHERE farmer_id = :id AND is_active) as total_products,
  COUNT(DISTINCT o.id) FILTER (WHERE o.status IN ('placed','preparing','packed')) as active_orders,
  COUNT(DISTINCT o.id) FILTER (WHERE o.status = 'placed') as pending_orders,
  COALESCE(SUM(oi.subtotal) FILTER (WHERE DATE(o.created_at) = CURRENT_DATE
    AND o.payment_status = 'success'), 0) as today_earnings,
  COALESCE(SUM(oi.subtotal) FILTER (WHERE DATE_TRUNC('month', o.created_at) = DATE_TRUNC('month', NOW())
    AND o.payment_status = 'success'), 0) as monthly_earnings
FROM order_items oi
JOIN orders o ON o.id = oi.order_id
WHERE oi.farmer_id = :id

Image upload (POST /farmers/products):
  1. Receive UploadFile via Form data
  2. Upload to Cloudinary: cloudinary.uploader.upload(file.file, folder="agriconnect/products")
  3. Store secure_url in product.image_url

════════════════════════════════════════════════
ANDROID — Farmer Screens
════════════════════════════════════════════════

FILE: presentation/farmer/FarmerNavGraph.kt
Bottom navigation with 4 tabs:
  Home (Dashboard) | Products | Orders | Profile
+ FAB on Products screen for "Add Product"

FILE: presentation/farmer/dashboard/FarmerDashboardScreen.kt
@Composable
fun FarmerDashboardScreen(viewModel: FarmerDashboardViewModel = hiltViewModel()) {
    // DREAM UI: State-of-the-art dashboard featuring glowing neon line charts,
    // sleek glassmorphism panels over a dark background, and smooth gradient effects.
    
    // Scroll column:
    
    // 1. Greeting header: "Good morning, [FarmerName] 🌱"
    //    Subtitle: farm name
    
    // 2. Stats cards row (LazyRow, horizontally scrollable):
    //    Each StatCard(icon, title, value, color) uses Glassmorphism panel styling:
    //    - Total Products (neon green)
    //    - Active Orders (neon orange)
    //    - Pending Orders (neon blue)
    //    - Today's Earnings ₹X (glowing gold)
    //    - Monthly Earnings ₹X (dark glowing green)
    //    Animate value with animateIntAsState / animateFloatAsState on first load
    
    // 3. Sales chart: Line chart for last 7 days
    //    Use glowing neon line charts turning complex data into a beautiful visual experience
    //    X-axis: day labels (Mon, Tue...), Y-axis: ₹ amount
    //    Smooth gradient fill under line
    
    // 4. "Recent Orders" section header + "See All" link
    //    Last 3 orders as compact Glassmorphism OrderRowItem cards
    
    // 5. Quick actions row:
    //    "Add Product" button | "View All Orders" button
}

FILE: presentation/farmer/products/FarmerProductsScreen.kt
@Composable
fun FarmerProductsScreen(navController: NavController, viewModel: FarmerProductsViewModel = hiltViewModel()) {
    Scaffold(
        floatingActionButton = { FAB("Add Product", onClick = { navController.navigate("add_product") }) }
    ) {
        // Filter tabs: All | Active | Inactive | Low Stock
        // LazyVerticalGrid(columns = GridCells.Fixed(2)):
        //   FarmerProductCard:
        //     - Product image (Coil AsyncImage with placeholder)
        //     - Product name + category
        //     - Price + unit
        //     - Stock level bar (progress bar, color-coded)
        //     - Switch toggle (active/inactive)
        //     - Edit icon | Delete icon
        // Swipe-to-delete with confirmation dialog
    }
}

FILE: presentation/farmer/products/AddProductScreen.kt
@Composable
fun AddProductScreen(navController: NavController, viewModel: AddProductViewModel = hiltViewModel()) {
    LazyColumn {
        // Image picker:
        //   Box with dashed border + camera icon
        //   Tapping opens photo picker (ActivityResultContracts.PickVisualMedia)
        //   Preview selected image with Coil
        //   Upload to backend on submit
        
        // Product Name: AgriTextField
        // Category: ExposedDropdownMenuBox with all 6 categories
        // Organic toggle: Switch with label "Organic Product"
        // Quantity & Unit row: NumericTextField + DropdownMenu (kg/litre/piece)
        // Price per unit: NumericTextField with ₹ prefix
        // Stock Available: NumericTextField
        // Harvest Date: DatePickerDialog trigger
        // Expiry Date: DatePickerDialog trigger
        // Description: multiline TextField (5 lines)
        // Delivery Radius: Slider (5..100 km) with label "Deliver within X km"
        // GPS Location: OutlinedButton "Use My Farm Location" → Fused Location
        // Preview card (shows how product will look to customers)
        // "Upload Product" filled button with loading state
    }
}

FILE: presentation/farmer/products/EditProductScreen.kt
// Same as AddProductScreen but pre-filled from product ID
// PUT request on submit

FILE: presentation/farmer/orders/FarmerOrdersScreen.kt
@Composable
fun FarmerOrdersScreen(viewModel: FarmerOrdersViewModel = hiltViewModel()) {
    // Filter chip row: All | Pending | Preparing | Packed | Delivered
    // LazyColumn of OrderCard:
    //   - Order ID (truncated) | Date/Time
    //   - Customer name
    //   - Product name + quantity
    //   - Amount (₹)
    //   - Status badge (colored chip)
    //   - "Update Status" button if status == placed or preparing
    // Clicking "Update Status" shows BottomSheet with status options
    // Tapping card → OrderDetailSheet (modal bottom sheet)
}

FILE: presentation/farmer/earnings/EarningsScreen.kt
@Composable
fun EarningsScreen(viewModel: EarningsViewModel = hiltViewModel()) {
    // Summary tab row: Daily | Monthly
    // Summary KPI cards: Today | This Week | This Month | Total
    // Bar chart (Canvas or MPAndroidChart):
    //   Daily tab: last 7 days
    //   Monthly tab: last 12 months
    // Transactions list: date + ₹amount rows
}

FILE: presentation/farmer/profile/FarmerProfileScreen.kt
// Profile image (upload via camera/gallery)
// Editable fields: name, farm_name, upi_id
// Read-only: mobile, email, aadhaar
// Account status badge (Approved / Pending)
// "Logout" button with confirmation

VIEWMODELS: create FarmerDashboardViewModel, FarmerProductsViewModel,
AddProductViewModel, FarmerOrdersViewModel, EarningsViewModel each with:
- StateFlow<UiState<T>> for data
- Function calls through Repository
- Error handling

DELIVERABLES:
- All 11 Farmer API endpoints with Cloudinary image upload
- Dashboard aggregation SQL queries
- FarmerDashboardScreen with animated stats + chart
- FarmerProductsScreen with grid + filters + stock bars
- AddProductScreen with image picker + all fields + GPS
- EditProductScreen (pre-filled)
- FarmerOrdersScreen with status update BottomSheet
- EarningsScreen with bar chart
- FarmerProfileScreen
- All ViewModels with StateFlow + error handling
```

## Phase 4 Verification Plan

### Automated / Backend Verification
- Use Swagger UI (`/docs`) to test the 11 new Farmer endpoints (with a valid Farmer JWT token).
- Verify the SQL aggregations in `/api/v1/farmers/dashboard` correctly sum up order subtotals and count products.
- Upload a test image to Cloudinary via the POST `/api/v1/farmers/products` endpoint and verify the URL is stored.

### Manual / UI Verification
- Verify the `FarmerDashboardScreen` renders the neon charts and glassmorphism stats cards correctly.
- Add a new product via `AddProductScreen` and verify the camera picker and Cloudinary upload works seamlessly.
- Verify Bottom Navigation switches between Home, Products, Orders, and Profile without losing state.

---
---

# 🛒 PHASE 5 — Customer Module

## Goal
Full customer experience: Home feed, geo-filtered product discovery, search with filters, product detail, and pre-orders.

---

## 📝 Build Prompt — Phase 5

```
You are a senior full-stack developer (FastAPI + Kotlin Jetpack Compose).

PROJECT: AgriConnect

TASK: Build the complete Customer Module (discovery + search + product detail + pre-order).

════════════════════════════════════════════════
BACKEND — Product Discovery APIs
════════════════════════════════════════════════

GET /api/v1/products
Query params: lat, lng, radius_km (default=20), category_id, search,
              min_price, max_price, is_organic, sort_by, page, page_size

SQL (async SQLAlchemy with text()):
  WITH base AS (
    SELECT p.*, f.name as farmer_name, f.village as farm_village,
      c.name as category_name, c.icon as category_icon,
      haversine_km(p.latitude, p.longitude, :lat, :lng) as distance_km,
      COALESCE(AVG(r.rating), 0) as avg_rating,
      COUNT(r.id) as review_count
    FROM products p
    JOIN farmers f ON f.id = p.farmer_id
    JOIN categories c ON c.id = p.category_id
    LEFT JOIN reviews r ON r.product_id = p.id
    WHERE p.is_active AND p.is_approved AND f.is_approved
      -- bounding box pre-filter for performance:
      AND p.latitude BETWEEN :lat - (:radius/111.0) AND :lat + (:radius/111.0)
      AND p.longitude BETWEEN :lng - (:radius/(111.0*cos(radians(:lat)))) 
                            AND :lng + (:radius/(111.0*cos(radians(:lat))))
      AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= p.delivery_radius_km
      -- optional filters:
      AND (:category_id IS NULL OR p.category_id = :category_id)
      AND (:search IS NULL OR p.search_vector @@ plainto_tsquery('english', :search))
      AND (:min_price IS NULL OR p.price_per_unit >= :min_price)
      AND (:max_price IS NULL OR p.price_per_unit <= :max_price)
      AND (:is_organic IS NULL OR p.is_organic = :is_organic)
    GROUP BY p.id, f.name, f.village, c.name, c.icon
  )
  SELECT * FROM base
  WHERE distance_km <= radius_km
  ORDER BY CASE :sort_by
    WHEN 'price_asc' THEN price_per_unit END ASC,
    CASE :sort_by WHEN 'price_desc' THEN price_per_unit END DESC,
    CASE :sort_by WHEN 'distance' THEN distance_km END ASC,
    CASE :sort_by WHEN 'rating' THEN avg_rating END DESC,
    created_at DESC
  LIMIT :page_size OFFSET (:page-1)*:page_size

GET /api/v1/products/{id}
  Full product details + farmer mini-profile + last 10 reviews + avg rating

GET /api/v1/products/categories
  Returns [{id, name, icon, slug, product_count}]

GET /api/v1/products/recommendations
  ?lat=&lng=&customer_id= (optional)
  Returns top 12 recommended products (4-signal scoring, see Phase 11)

GET /api/v1/products/featured
  Products harvested in last 3 days + most ordered this week

POST /api/v1/customers/pre-orders
  Protected (role=customer)
  Body: {product_id, quantity}
  Creates pre_order, returns pre_order object

GET /api/v1/customers/pre-orders
  Protected: customer's pre-orders list

════════════════════════════════════════════════
ANDROID — Customer Screens
════════════════════════════════════════════════

FILE: presentation/customer/CustomerNavGraph.kt
Bottom navigation (5 tabs):
  Home | Search | Cart (badge) | Orders | Profile

FILE: presentation/customer/home/CustomerHomeScreen.kt
@Composable
fun CustomerHomeScreen(viewModel: CustomerHomeViewModel = hiltViewModel()) {
    // DREAM UI: "The Customer Home Feed (Light & Fresh)"
    // Soft dynamic shadows, floating 3D effects on horizontal scrolling cards,
    // and vibrant high-res imagery against a clean, minimalist surface.
    
    LazyColumn {
        // Sticky header: Location bar ("📍 Pune, Maharashtra")
        //   Tapping opens LocationPickerDialog
        
        // Search bar row (non-functional here, tapping navigates to SearchScreen)
        //   Animated placeholder text cycling: "Search tomatoes...", "Find rice..."
        
        // Category horizontal scroll:
        //   LazyRow of CategoryChip(emoji, name)
        //   Tapping filters the product section below
        
        // "Nearby Products" section:
        //   LazyRow of ProductCard (horizontal scroll) with floating 3D effects
        //   Shimmer loading state while fetching
        
        // "Recommended for You" section:
        //   LazyVerticalGrid(2 columns, embedded in column via fixed height or nested scroll)
        
        // "Fresh Today 🌱" banner (products harvested today)
        //   LazyRow of ProductCard with "Harvested Today" badge
        
        // "Special Offers" animated banner (auto-scrolling) with soft dynamic shadows
    }
}

FILE: presentation/customer/home/ProductCard.kt (shared composable)
@Composable
fun ProductCard(product: ProductResponse, onAddToCart: () -> Unit, onClick: () -> Unit) {
    Card(
        modifier = Modifier.clickable(onClick).animateContentSize(),
        elevation = 4.dp, shape = RoundedCornerShape(16.dp)
    ) {
        Column {
            // AsyncImage with Coil (crossfade, placeholder shimmer)
            // Organic badge overlay (top-left green chip if is_organic)
            // Distance chip (top-right: "2.3 km")
            // Product name (Poppins SemiBold)
            // Farmer name + "📍 Village" in muted text
            // StarRating composable (avg_rating)
            // Price row: "₹45 / kg" (bold) + "Add +" button
        }
    }
}

FILE: presentation/customer/search/SearchScreen.kt
@Composable
fun SearchScreen(viewModel: SearchViewModel = hiltViewModel()) {
    Column {
        // Search TextField (auto-focus, keyboard open by default)
        // Debounced search: LaunchedEffect on query change with 400ms delay
        
        // Filter bottom sheet (FilterSheet):
        //   Category multi-select chips
        //   Price range slider (RangeSlider: ₹0 – ₹1000)
        //   Distance slider (1..50 km)
        //   Organic only toggle Switch
        //   Sort by: RadioGroup (Nearest | Price Low-High | Price High-Low | Rating)
        //   "Apply Filters" button
        
        // Results header: "23 products found" + "Filters" icon button
        
        // LazyVerticalGrid(2 columns) of ProductCard
        
        // No results: illustration + "Try different keywords" text
        
        // Recent searches (from DataStore):
        //   Horizontal chip row at top when query is empty
    }
}

FILE: presentation/customer/product/ProductDetailScreen.kt
@Composable
fun ProductDetailScreen(productId: String, navController: NavController,
                         viewModel: ProductDetailViewModel = hiltViewModel()) {
    // DREAM UI: "Product Detail Page (Dark & Futuristic)"
    // Premium dark mode implementation with deep forest greens and glowing gold/neon highlights.
    
    // Collapsing toolbar pattern:
    //   Large parallax scrolling hero image at the top (full width, fluid motion transitions on scroll)
    //   Overlaid: Back button, Share button
    
    LazyColumn {
        // Product name (large, Poppins Bold) with subtle neon glow
        // Organic badge | Harvest date chip | Expiry date chip
        
        // Farmer mini-card (sleek glassmorphism panel):
        //   Avatar (initials circle) | Name | Village | Rating stars
        //   "View Farm" → navigate to farmer profile
        
        // Price + unit (large, glowing gold color): "₹45 / kg"
        
        // Quantity selector row:
        //   "-" button | quantity TextField | "+" button
        //   Stock warning: "⚠️ Only 8 kg left!" if stock < 20%
        
        // Delivery info: "🚚 Estimated delivery in 1-2 days"
        
        // Action buttons row:
        //   [Add to Cart] - Glowing, floating 3D button
        //   [Buy Now]
        //   If stock == 0: [Pre-Order] instead
        //   [Chat with Farmer] (WhatsApp deep link or in-app stub)
        
        // Description section
        
        // "Reviews & Ratings" section:
        //   RatingsSummary: big number + star bar distribution
        //   LazyColumn of ReviewCard (in nested scroll or fixed items)
        //   "See All Reviews" button
        
        // "You May Also Like" horizontal product scroll with 3D floating cards
    }
}

FILE: presentation/customer/preorder/PreOrderScreen.kt
@Composable
fun PreOrderScreen(viewModel: PreOrderViewModel = hiltViewModel()) {
    // List of pre-orders with:
    //   Product image + name
    //   Expected harvest date
    //   Status chip (Pending/Confirmed/Ready/Cancelled)
    //   Quantity + price
    // Empty state: "No pre-orders yet. Browse upcoming harvests!"
}

VIEWMODELS: CustomerHomeViewModel, SearchViewModel (with debounce via Flow.debounce),
ProductDetailViewModel, PreOrderViewModel

DELIVERABLES:
- Geo-filtered products API with all filter/sort/search params
- Product detail endpoint with farmer info + reviews
- Recommendations and featured endpoints
- Pre-order CRUD
- CustomerHomeScreen with category chips + multiple sections
- ProductCard shared composable
- SearchScreen with debounce + filters bottom sheet
- ProductDetailScreen with collapsing toolbar + all actions
- PreOrderScreen
- All ViewModels with proper StateFlow
```

## Phase 5 Verification Plan

### Automated / Backend Verification
- Use Swagger UI (`/docs`) to test `GET /api/v1/products` with different bounding box filters (lat/lng, radius) and ensure raw SQL `haversine_km` returns accurate distance results.
- Verify search functionality uses PostgreSQL `tsvector` or SQLite string matching fallback efficiently.
- Test Customer Pre-Order POST endpoints to ensure records are inserted correctly.

### Manual / UI Verification
- Verify `CustomerHomeScreen` renders the "Light & Fresh" Dream UI components properly.
- Open `ProductDetailScreen` to ensure the dark, futuristic collapsing parallax toolbar works with scroll mechanics.
- Test debounced search input behavior in `SearchScreen` utilizing the filter bottom sheet UI.

---
---

# 💳 PHASE 6 — Cart, Checkout & Razorpay Payment

## Goal
Full shopping cart, multi-address checkout, Razorpay payment integration (Android SDK + webhook), order confirmation, and order tracking.

---

## 📝 Build Prompt — Phase 6

```
You are a senior full-stack developer (FastAPI + Kotlin Jetpack Compose).

PROJECT: AgriConnect

TASK: Build Cart, Checkout, Razorpay Payment, and Order Tracking.

════════════════════════════════════════════════
BACKEND — Cart & Order APIs
════════════════════════════════════════════════

FILE: app/routers/orders.py (protected: role=customer)

POST   /api/v1/cart                      add item (or increment if exists)
GET    /api/v1/cart                      get cart with product details + total
PUT    /api/v1/cart/{item_id}            update quantity
DELETE /api/v1/cart/{item_id}            remove item
DELETE /api/v1/cart                      clear all cart items
PUT    /api/v1/cart/{item_id}/save-later toggle saved_for_later

POST /api/v1/orders
  Body: OrderCreateRequest {delivery_address, delivery_lat, delivery_lng, notes}
  Logic:
    1. Fetch customer's cart items (saved_for_later=False)
    2. BEGIN async transaction
    3. For each item:
       SELECT stock_available FROM products WHERE id = :id FOR UPDATE NOWAIT
       If stock < requested qty → ROLLBACK → return 409 Conflict with {product_name, available_stock}
    4. Calculate:
       subtotal = sum(qty * price)
       delivery_charge = 0 if subtotal >= 500 else 30
       gst = subtotal * 0.05
       final_amount = subtotal + delivery_charge + gst
    5. INSERT order + order_items
    6. UPDATE products SET stock_available = stock_available - qty  (for each)
    7. DELETE from carts WHERE customer_id = :id
    8. COMMIT
    9. Create Razorpay order:
         import razorpay
         client = razorpay.Client(auth=(KEY_ID, KEY_SECRET))
         rz_order = client.order.create({
           "amount": int(final_amount * 100),  # paise
           "currency": "INR",
           "receipt": str(order.id)
         })
    10. Update order with razorpay_order_id (via payments table)
    11. Return: {order_id, razorpay_order_id, amount_paise, key_id, 
                 prefill: {name, email, contact}}

GET  /api/v1/orders/{order_id}           order detail (customer's own)
GET  /api/v1/orders/customer/history     paginated order history
PUT  /api/v1/orders/{order_id}/cancel    cancel if status == 'placed'

POST /api/v1/payments/verify
  Body: {razorpay_order_id, razorpay_payment_id, razorpay_signature}
  Logic:
    1. HMAC SHA256 verification:
       import hmac, hashlib
       generated = hmac.new(
         KEY_SECRET.encode(),
         f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
         hashlib.sha256
       ).hexdigest()
       if generated != razorpay_signature → raise 400 "Invalid signature"
    2. Update payment.status = 'success', payment.paid_at = now()
    3. Update order.payment_status = 'success'
    4. Send notifications (farmer: "New order!", customer: "Payment confirmed!")
    5. Return: {success: True, order_id}

POST /api/v1/payments/{payment_id}/refund   (admin only)
  Call razorpay client.payment.refund(payment_id, {"amount": amount_paise})

════════════════════════════════════════════════
ANDROID — Cart & Payment Screens
════════════════════════════════════════════════

FILE: presentation/cart/CartScreen.kt
@Composable
fun CartScreen(navController: NavController, viewModel: CartViewModel = hiltViewModel()) {
    if (cartItems.isEmpty()) {
        // Empty state: shopping bag illustration + "Your cart is empty"
        // "Start Shopping" button → navigate to CustomerHome
    } else {
        Scaffold(
            bottomBar = {
                // Price summary card:
                // Subtotal | Delivery (Free/₹30) | GST (5%) | TOTAL
                // "Proceed to Checkout" large button
            }
        ) {
            LazyColumn {
                // Cart items:
                items(cartItems, key = { it.id }) { item ->
                    SwipeToDismiss(
                        onDismiss = { viewModel.removeItem(item.id) }
                    ) {
                        CartItemRow(
                            item = item,
                            onQtyIncrease = { viewModel.updateQty(item.id, item.qty+1) },
                            onQtyDecrease = { viewModel.updateQty(item.id, item.qty-1) },
                            onRemove = { viewModel.removeItem(item.id) },
                            onSaveLater = { viewModel.toggleSaveLater(item.id) }
                        )
                    }
                }
                // "Saved for Later" section header
                items(savedItems) { item -> SavedItemRow(item) }
            }
        }
    }
}

FILE: presentation/cart/CheckoutScreen.kt
@Composable
fun CheckoutScreen(navController: NavController, viewModel: CheckoutViewModel = hiltViewModel()) {
    LazyColumn {
        // "Deliver To" section:
        //   Address text field (multiline)
        //   "Use My Current Location" button → Fused Location → reverse geocode
        
        // "Order Summary" section (read-only):
        //   Each item: name, qty, price
        
        // "Notes" optional text field
        
        // "Price Details" card:
        //   Subtotal | Delivery | GST | Total
        
        // "Payment Method" section:
        //   RadioGroup: UPI | Card | Net Banking | Cash on Delivery
        //   (Razorpay SDK handles actual method selection in payment sheet)
        
        // "Place Order" button
        //   On click → POST /orders → get razorpay_order_id
        //   → launch Razorpay checkout
    }
}

Razorpay Android SDK integration:
// In CheckoutViewModel or CheckoutScreen:
fun launchRazorpay(activity: Activity, orderData: RazorpayOrderData) {
    val checkout = Checkout()
    checkout.setKeyID(BuildConfig.RAZORPAY_KEY_ID)
    val options = JSONObject().apply {
        put("name", "AgriConnect")
        put("description", "Fresh Farm Produce")
        put("image", "https://yourlogo.png")
        put("order_id", orderData.razorpayOrderId)
        put("amount", orderData.amountPaise)
        put("currency", "INR")
        put("prefill", JSONObject().apply {
            put("name", orderData.customerName)
            put("email", orderData.customerEmail)
            put("contact", orderData.customerPhone)
        })
        put("theme", JSONObject().put("color", "#2E7D32"))
    }
    checkout.open(activity, options)
}

// Implement PaymentResultListener interface in Activity/Fragment:
override fun onPaymentSuccess(razorpayPaymentId: String, paymentData: PaymentData?) {
    // POST /payments/verify with signature
    viewModel.verifyPayment(paymentData)
}
override fun onPaymentError(code: Int, response: String?) {
    // Show error Snackbar, navigate back to cart
}

FILE: presentation/order/OrderConfirmationScreen.kt
@Composable
fun OrderConfirmationScreen(orderId: String, navController: NavController) {
    // Lottie animation: animated checkmark (success)
    // "Order Confirmed! 🎉"
    // Order ID display
    // Estimated delivery: "Delivery within 1-2 days"
    // Two buttons: "Track Order" | "Continue Shopping"
}

FILE: presentation/order/OrderTrackingScreen.kt
@Composable
fun OrderTrackingScreen(orderId: String, viewModel: OrderTrackingViewModel = hiltViewModel()) {
    LazyColumn {
        // Order status stepper (vertical):
        //   ● Order Placed ✓
        //   ● Preparing ✓
        //   ● Packed
        //   ○ Out for Delivery
        //   ○ Delivered
        // Active step has animated pulse ring (CircularProgressIndicator)
        // Connecting lines between steps (animated fill as status advances)
        
        // Delivery partner card (shown when assigned):
        //   Avatar | Name | Phone
        //   "Call" button → phone intent
        
        // Order items summary
        // Price breakdown
        
        // Auto-refresh: LaunchedEffect → poll every 30s
        //   viewModel.refreshStatus(orderId)
    }
}

FILE: presentation/order/OrderHistoryScreen.kt
@Composable
fun OrderHistoryScreen(viewModel: OrderHistoryViewModel = hiltViewModel()) {
    // Filter chips: All | Active | Delivered | Cancelled
    // LazyColumn of OrderHistoryCard:
    //   Order ID | Date | Status badge | Items summary | Total
    //   "Track" button (active orders)
    //   "Re-order" button (delivered)
    //   "Cancel" button (placed orders)
    //   "Review" button (delivered, not yet reviewed)
    // Clicking card → OrderTrackingScreen
}

DELIVERABLES:
- Complete Cart CRUD APIs (add, get, update, delete, save-later)
- Order placement with atomic stock check (SELECT FOR UPDATE NOWAIT)
- Razorpay order creation (test mode)
- HMAC payment signature verification
- Notification dispatch on payment success
- CartScreen with swipe-to-dismiss + price summary
- CheckoutScreen with address + location
- Razorpay SDK integration in Activity
- OrderConfirmationScreen with animation
- OrderTrackingScreen with stepper + polling
- OrderHistoryScreen with filters
```

## Phase 6 Verification Plan

### Automated / Backend Verification
- Use Swagger UI (`/docs`) to test the Cart CRUD endpoints, ensuring multiple products correctly sum to a proper subtotal.
- Test `POST /api/v1/orders` manually to simulate atomic stock reduction logic using SQLite `UPDATE` verification.
- Test `POST /api/v1/payments/verify` with a mocked Razorpay signature to ensure the SHA256 HMAC logic works flawlessly and rejects invalid signatures.

### Manual / UI Verification
- Verify `CartScreen` UI shows swipe-to-dismiss behavior and properly recalculates the sticky bottom bar total when quantities change.
- Verify `CheckoutScreen` displays the Razorpay payment launch successfully in Android.
- Open `OrderTrackingScreen` to verify the vertical stepper UI updates the CircularProgressIndicator for the active shipping status.

---
---

# 🛡️ PHASE 7 — Admin Panel

## Goal
Build the Admin control panel as a **FastAPI + Jinja2 web app** (accessible via browser) for platform management. Admin is accessed from a browser, not the Android app, as it requires extensive data management capabilities.

---

## 📝 Build Prompt — Phase 7

```
You are a senior Python web developer (FastAPI + Jinja2 + Vanilla CSS).

PROJECT: AgriConnect

TASK: Build the Admin Panel as a server-rendered web application using FastAPI + Jinja2.

════════════════════════════════════════════════
ADMIN WEB PANEL — FastAPI + Jinja2
════════════════════════════════════════════════

Add to app/main.py:
  from fastapi.staticfiles import StaticFiles
  from fastapi.templating import Jinja2Templates
  app.mount("/static", StaticFiles(directory="static"), name="static")
  templates = Jinja2Templates(directory="templates")

FOLDER STRUCTURE:
  static/
    css/
      admin.css        # Full admin stylesheet (dark sidebar + green accents)
    js/
      charts.js        # Chart.js CDN + init scripts
      admin.js         # HTMX-style or vanilla JS for dynamic updates
  templates/
    base.html          # Layout with sidebar + topbar
    dashboard.html
    farmers.html
    farmer_detail.html
    customers.html
    products.html
    orders.html
    payments.html
    reports.html

ADMIN ROUTES (in app/routers/admin.py):

Admin Auth:
  GET  /admin/login         → render login page
  POST /admin/login         → verify credentials → set session cookie
  GET  /admin/logout        → clear session → redirect /admin/login

Dashboard:
  GET  /admin/              → render dashboard.html with stats dict
  GET  /admin/api/stats     → JSON stats for AJAX refresh

Farmer Management:
  GET  /admin/farmers                    → render farmers.html
  GET  /admin/farmers/{id}               → render farmer_detail.html
  POST /admin/farmers/{id}/approve       → approve + notify farmer
  POST /admin/farmers/{id}/reject        → reject + notify
  POST /admin/farmers/{id}/deactivate    → soft deactivate

Customer Management:
  GET  /admin/customers                  → render customers.html
  POST /admin/customers/{id}/deactivate  → deactivate

Product Management:
  GET  /admin/products                   → render products.html
  POST /admin/products/{id}/approve      → approve product
  POST /admin/products/{id}/delete       → remove fake product

Order Management:
  GET  /admin/orders                     → render orders.html (filter by status, date)
  GET  /admin/orders/{id}                → order detail modal data (JSON)
  POST /admin/orders/{id}/assign-delivery
    Body: {partner_name, partner_phone, vehicle_number}
    → Creates delivery_assignment record
    → Sends notification to customer

Payment Management:
  GET  /admin/payments                   → render payments.html
  POST /admin/payments/{id}/refund       → Razorpay refund + update status

Reports:
  GET  /admin/reports                    → render reports.html
  GET  /admin/reports/data               → JSON data for charts

════════════════════════════════════════════════
ADMIN UI DESIGN (admin.css)
════════════════════════════════════════════════

Design: Dark sidebar (#1A2E1A) + white content area + green accents (#2E7D32)

Layout:
  body { display: flex; min-height: 100vh; font-family: 'Inter', sans-serif; }
  .sidebar { width: 260px; background: #1A2E1A; position: fixed; height: 100vh; }
  .main { margin-left: 260px; flex: 1; background: #F5F5F0; }
  .topbar { background: white; height: 64px; box-shadow: 0 1px 4px rgba(0,0,0,0.1); }
  .content { padding: 24px; }

KPI Cards:
  .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
  .kpi-card { background: white; border-radius: 12px; padding: 24px;
               border-left: 4px solid var(--color); box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
  Animated counter using JS: countUp(element, targetValue, duration=1500)

Data Tables:
  .data-table { width: 100%; border-collapse: collapse; background: white; border-radius: 12px; }
  .data-table th { background: #F1F8E9; color: #1A2E1A; padding: 12px 16px; text-align: left; }
  .data-table td { padding: 12px 16px; border-bottom: 1px solid #EEE; }
  .data-table tr:hover { background: #F9FBF9; }

Status Badges:
  .badge { padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
  .badge-success { background: #E8F5E9; color: #2E7D32; }
  .badge-warning { background: #FFF3E0; color: #E65100; }
  .badge-danger  { background: #FFEBEE; color: #C62828; }
  .badge-info    { background: #E3F2FD; color: #1565C0; }

Modals:
  .modal-overlay: fixed full-screen semi-transparent
  .modal: centered white card, slide-up animation, max-width 480px

Charts (Chart.js CDN):
  Dashboard: Line chart (last 30 days orders+revenue) + Donut chart (status breakdown)
  Reports: Bar chart (revenue by category) + Area chart (revenue trend)

════════════════════════════════════════════════
ADMIN PAGES DETAIL
════════════════════════════════════════════════

dashboard.html:
  - KPI row: Active Farmers | Total Customers | Today's Orders | Monthly Revenue
  - Line chart: dual Y-axis orders + revenue for last 30 days
  - Donut: order status distribution
  - Alert box: "X farmers awaiting approval" (orange, clickable → farmers page)
  - Recent orders table (last 10)

farmers.html:
  - Tabs: Pending (count badge) | Approved | Rejected
  - Table: Name | Farm | District | Mobile | Registered | Aadhaar | Actions
  - Actions: Approve ✓ | Reject ✗ | View Details
  - Farmer detail modal: all registration fields displayed neatly
  - Bulk select checkboxes + "Approve Selected" button

orders.html:
  - Filters: status dropdown + date range input
  - Table: Order ID | Customer | Amount | Status | Payment | Date | Actions
  - "Assign Delivery" button → modal form:
      Partner Name | Phone | Vehicle Number | submit
  - Order detail modal showing all items

reports.html:
  - Date range picker (from/to inputs with preset buttons: Today / 7D / 30D / 90D)
  - KPI summary row
  - Area chart: Revenue + Orders
  - Bar chart: Revenue by Category
  - Top 10 Products table
  - Top 5 Farmers leaderboard
  - "Export CSV" button (download from /admin/reports/export?format=csv)

DELIVERABLES:
- Full Jinja2 admin web panel
- All admin API routes working
- Farmer approval + notification flow
- Delivery partner assignment
- Razorpay refund from admin
- Chart.js charts on dashboard and reports
- Responsive design (works on desktop/tablet)
- Session-based admin auth (cookie)
- "Export CSV" on reports page
```

## Phase 7 Verification Plan

### Automated / Backend Verification
- Use Postman/Swagger to test `/admin/login` cookie issuance and verify that `/admin/` redirects to login without the cookie.
- Test `GET /admin/api/stats` to verify that the SQLite queries for the AJAX dashboard stats work as intended without errors.
- Test Farmer Approval `POST /admin/farmers/{id}/approve` endpoint and verify the database status update.

### Manual / UI Verification
- Access `http://localhost:8000/admin/login` in the browser and log in with admin credentials.
- Navigate to the Dashboard to verify that Jinja2 renders correctly and the Chart.js graphs execute with dummy/live data.
- Open the Reports page and test the "Export CSV" button functionality.

---
---

# 🚚 PHASE 8 — Delivery Management & Route Optimization

## Goal
Delivery partner assignment, nearest-neighbor route optimization algorithm, real-time status updates, and map visualization.

---

## 📝 Build Prompt — Phase 8

```
You are a senior backend developer and Android developer.

PROJECT: AgriConnect

TASK: Build the Delivery Management system with route optimization.

════════════════════════════════════════════════
BACKEND — Delivery Service
════════════════════════════════════════════════

FILE: app/services/delivery_service.py

import math

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def cluster_deliveries(orders: list[dict], radius_km: float = 3.0) -> list[list[dict]]:
    """
    Group orders into clusters where all orders are within radius_km of each other.
    Uses greedy single-linkage clustering.
    """
    clusters = []
    assigned = set()
    for i, order in enumerate(orders):
        if i in assigned:
            continue
        cluster = [order]
        assigned.add(i)
        for j, other in enumerate(orders):
            if j not in assigned:
                dist = haversine_km(order["lat"], order["lng"], other["lat"], other["lng"])
                if dist <= radius_km:
                    cluster.append(other)
                    assigned.add(j)
        clusters.append(cluster)
    return clusters

def nearest_neighbor_route(points: list[dict]) -> list[dict]:
    """
    Nearest-neighbor TSP heuristic. Returns ordered list of delivery stops.
    Each point: {lat, lng, order_id, address, customer_name}
    """
    if not points:
        return []
    unvisited = list(range(len(points)))
    route = [points[0]]
    unvisited.remove(0)
    while unvisited:
        last = route[-1]
        nearest = min(unvisited,
                      key=lambda i: haversine_km(last["lat"], last["lng"],
                                                  points[i]["lat"], points[i]["lng"]))
        route.append(points[nearest])
        unvisited.remove(nearest)
    return route

FILE: app/routers/delivery.py

POST /api/v1/delivery/optimize
  Protected: admin only
  Body: {date: str (YYYY-MM-DD), area_filter: Optional[str]}
  Logic:
    1. Fetch all orders with status='packed' and payment_status='success' for date
    2. Fetch delivery addresses with lat/lng
    3. cluster_deliveries(orders)
    4. For each cluster: nearest_neighbor_route(cluster_points)
    5. Create DeliveryAssignment records per cluster (one assignment per order)
    6. Store optimized_route JSONB
    7. Return: [{cluster_id, orders, optimized_route, total_km}]

PUT /api/v1/delivery/{assignment_id}/status
  Protected: admin only
  Body: {status: str}  -- assigned|picked_up|out_for_delivery|delivered|failed
  Logic:
    1. Update delivery_assignment.status
    2. Update corresponding order.status
    3. If delivered: set delivered_at = now()
    4. If failed: require failure_reason in body
    5. Send notification to customer with new status
    6. Return updated assignment

GET /api/v1/delivery/track/{order_id}
  Protected: customer (own order only)
  Returns: {order, delivery_assignment, current_status, estimated_time, partner_info}

GET /api/v1/delivery/assignments
  Protected: admin
  Query: ?date=, ?status=
  Returns list of all delivery assignments with order + route info

POST /api/v1/delivery/{assignment_id}/report-failure
  Body: {failure_reason, reattempt_date: Optional[str]}
  Update status=failed, store reason, notify customer with options

════════════════════════════════════════════════
ANDROID — Delivery Tracking
════════════════════════════════════════════════

FILE: presentation/order/OrderTrackingScreen.kt (enhance from Phase 6)

Add to OrderTrackingScreen:
  // Map view section (when status == out_for_delivery):
  //   GoogleMap composable (from maps-compose)
  //   Customer location marker (home icon)
  //   Delivery route polyline
  //   Animated delivery truck marker

  // Delivery partner card (animated slide-in from bottom):
  //   CircularAvatar with initials
  //   Partner name
  //   Vehicle number
  //   "Call" IconButton → Intent(Intent.ACTION_DIAL, "tel:${phone}")

FILE: presentation/common/DeliveryStatusStepper.kt
@Composable
fun DeliveryStatusStepper(currentStatus: OrderStatus) {
    val steps = listOf(
        "Order Placed" to OrderStatus.PLACED,
        "Preparing" to OrderStatus.PREPARING,
        "Packed" to OrderStatus.PACKED,
        "Out for Delivery" to OrderStatus.OUT_FOR_DELIVERY,
        "Delivered" to OrderStatus.DELIVERED
    )
    Column {
        steps.forEachIndexed { index, (label, status) ->
            val isDone = currentStatus.ordinal >= status.ordinal
            val isActive = currentStatus == status
            Row(verticalAlignment = Alignment.CenterVertically) {
                // Step circle: filled green (done) | pulsing green (active) | outlined grey (future)
                Box {
                    if (isActive) {
                        // Infinite pulse animation
                        val infiniteTransition = rememberInfiniteTransition()
                        val scale by infiniteTransition.animateFloat(0.8f, 1.2f, ...)
                        Canvas(Modifier.size(32.dp).scale(scale)) { drawCircle(FarmerGreenLight, alpha = 0.3f) }
                    }
                    Canvas(Modifier.size(24.dp)) {
                        drawCircle(if (isDone) FarmerGreen else Color.LightGray)
                        if (isDone) drawPath(...) // checkmark
                    }
                }
                // Connecting line (animated fill)
                if (index < steps.size - 1) {
                    val progress = if (isDone) 1f else 0f
                    val animatedProgress by animateFloatAsState(progress)
                    Canvas(Modifier.width(2.dp).height(40.dp)) {
                        drawRect(Color.LightGray)
                        drawRect(FarmerGreen, size = Size(2.dp.toPx(), size.height * animatedProgress))
                    }
                }
                // Label text
                Text(label, style = MaterialTheme.typography.bodyMedium,
                     color = if (isDone) TextPrimary else TextMuted)
            }
        }
    }
}

DELIVERABLES:
- cluster_deliveries() grouping algorithm
- nearest_neighbor_route() TSP heuristic
- Route optimization endpoint (admin)
- Delivery status update endpoint with notifications
- Order tracking endpoint for customers
- DeliveryStatusStepper composable with animations
- Google Maps integration in tracking screen
- Delivery partner call intent
- Live status polling (30s interval)
```

## Phase 8 Verification Plan

### Automated / Backend Verification
- Unit test the `haversine_km`, `cluster_deliveries`, and `nearest_neighbor_route` Python logic using simulated lat/lng dictionaries to ensure the TSP routing accurately finds the shortest path through deliveries.
- Test `POST /api/v1/delivery/optimize` using Swagger UI to ensure the clustering pipeline executes without crashing and correctly maps orders to `DeliveryAssignment` models.

### Manual / UI Verification
- Verify the Android `OrderTrackingScreen` dynamically embeds the Google Maps view when the status is `OUT_FOR_DELIVERY`.
- Test the `DeliveryStatusStepper` to ensure the infinite pulsing green animations render natively during active order states.

---
---

# 🔔 PHASE 9 — Notifications, Reviews & Ratings

## Goal
Firebase push notifications for all key events, in-app notification center, and complete review/rating flow.

---

## 📝 Build Prompt — Phase 9

```
You are a senior full-stack developer (FastAPI + Kotlin Jetpack Compose).

PROJECT: AgriConnect

TASK: Build Notifications (FCM) and Reviews & Ratings modules.

════════════════════════════════════════════════
BACKEND — Notification Service
════════════════════════════════════════════════

FILE: app/services/notification_service.py

import firebase_admin
from firebase_admin import credentials, messaging

def init_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_JSON)
        firebase_admin.initialize_app(cred)

async def send_notification(db, user_id, user_type, title, message, notif_type,
                             fcm_token: Optional[str] = None):
    # 1. Store in DB
    notification = Notification(user_id=user_id, user_type=user_type,
                                 title=title, message=message, type=notif_type)
    db.add(notification); await db.commit()
    
    # 2. FCM push (best effort)
    if fcm_token:
        try:
            msg = messaging.Message(
                notification=messaging.Notification(title=title, body=message),
                data={"type": notif_type, "title": title},
                token=fcm_token,
                android=messaging.AndroidConfig(
                    notification=messaging.AndroidNotification(
                        icon="ic_notification",
                        color="#2E7D32",
                        sound="default"
                    )
                )
            )
            messaging.send(msg)
        except Exception as e:
            print(f"FCM send failed: {e}")  # non-blocking

NOTIFICATION EVENTS (call send_notification() at these points):

FARMER notifications:
  - On new order placed: "New Order! 🛒", "You have a new order for {product_name}"
  - On payment received: "Payment Received! 💰", "₹{amount} received for order #{id}"
  - On delivery partner assigned: "Delivery Assigned 🚚", "Partner {name} assigned"
  - On product approved: "Product Approved ✅", "{product_name} is now live"
  - On product rejected: "Product Rejected ❌", "Admin rejected {product_name}"

CUSTOMER notifications:
  - On order confirmed: "Order Confirmed! ✓", "Your order #{id} is confirmed"
  - On payment success: "Payment Successful 💳", "₹{amount} paid successfully"
  - On each status change: "Order Update 📦", "Your order is now {status}"
  - On delivery: "Delivered! 🎉", "Your order has been delivered. Rate your experience"
  - On pre-order ready: "Pre-Order Ready! 🌱", "{product} is now available"

FILE: app/routers/notifications.py

GET    /api/v1/notifications              paginated, ?is_read=false
PUT    /api/v1/notifications/{id}/read    mark single as read
PUT    /api/v1/notifications/read-all     mark all as read
DELETE /api/v1/notifications/{id}         delete single
GET    /api/v1/notifications/unread-count returns {count: int}

════════════════════════════════════════════════
BACKEND — Reviews
════════════════════════════════════════════════

FILE: app/routers/reviews.py (in orders router or separate)

POST /api/v1/reviews
  Protected: role=customer
  Body: {product_id, farmer_id, order_id, rating (1-5), review_text}
  Validation:
    - Verify order belongs to customer + status == 'delivered'
    - Verify product_id is in order items
    - Check no existing review (UniqueConstraint)
    - Rating must be 1-5

GET /api/v1/reviews/product/{product_id}
  Public. Returns paginated reviews with customer name (first name only), rating, text, date
  Also returns: {avg_rating, total_reviews, distribution: {5: 40, 4: 30, 3: 20, 2: 5, 1: 5}}

GET /api/v1/reviews/farmer/{farmer_id}
  Returns farmer aggregate: avg_rating, total_reviews, recent reviews

════════════════════════════════════════════════
ANDROID — Notifications
════════════════════════════════════════════════

FILE: AgriConnectMessagingService.kt
class AgriConnectMessagingService : FirebaseMessagingService() {
    override fun onMessageReceived(message: RemoteMessage) {
        // Show local notification with NotificationCompat.Builder
        // Channel: "agri_channel" (IMPORTANCE_HIGH)
        // Large icon: app icon
        // Color: FarmerGreen
        // PendingIntent: open appropriate screen based on message.data["type"]
        //   - "order" → OrderTrackingScreen
        //   - "payment" → OrderHistoryScreen
        //   - "delivery" → OrderTrackingScreen
    }
    
    override fun onNewToken(token: String) {
        // POST token to /auth/fcm-token via API
        CoroutineScope(Dispatchers.IO).launch {
            apiService.updateFcmToken(FcmTokenRequest(token))
        }
    }
}

FILE: presentation/notification/NotificationScreen.kt
@Composable
fun NotificationScreen(viewModel: NotificationViewModel = hiltViewModel()) {
    LazyColumn {
        // Header: "Notifications" + "Mark all read" TextButton
        
        items(notifications) { notif ->
            NotificationItem(
                icon = when (notif.type) {
                    "order" -> Icons.Default.ShoppingBag
                    "payment" -> Icons.Default.CreditCard
                    "delivery" -> Icons.Default.LocalShipping
                    else -> Icons.Default.Notifications
                },
                title = notif.title,
                message = notif.message,
                timeAgo = notif.createdAt.toTimeAgo(),
                isRead = notif.isRead,
                onClick = {
                    viewModel.markRead(notif.id)
                    // navigate based on type
                }
            )
        }
    }
}

// NotificationBell in TopAppBar:
@Composable
fun NotificationBell(unreadCount: Int, onClick: () -> Unit) {
    BadgedBox(badge = {
        if (unreadCount > 0) Badge { Text(unreadCount.toString()) }
    }) {
        IconButton(onClick) {
            Icon(Icons.Default.Notifications, "Notifications")
            // Shake animation when new notification arrives:
            // InfiniteTransition + rotate(-10f → 10f) for 500ms on new notif
        }
    }
}

════════════════════════════════════════════════
ANDROID — Reviews & Ratings
════════════════════════════════════════════════

FILE: presentation/review/ReviewScreen.kt
@Composable
fun ReviewScreen(productId: String, orderId: String,
                  viewModel: ReviewViewModel = hiltViewModel()) {
    Column {
        // Product name + image (small)
        // "How was your experience?"
        
        // Interactive StarRating composable:
        //   5 stars, tap to select, hover state
        //   Scale animation on selection
        
        // Review text area: "Tell others about the product..."
        // Character count: "120/500"
        
        // "Submit Review" button → POST /reviews
        // Success: navigate back with Snackbar "Review submitted!"
    }
}

FILE: presentation/review/RatingSummaryCard.kt
@Composable
fun RatingSummaryCard(avgRating: Float, totalReviews: Int, distribution: Map<Int, Int>) {
    Card {
        Row {
            // Left: Large rating number (e.g., "4.3") in gold
            //       Stars row
            //       "1,234 reviews" text
            
            // Right: Distribution bars
            //   (5 → 4 → 3 → 2 → 1) each row:
            //     star number | LinearProgressIndicator (fill %) | count
        }
    }
}

FILE: presentation/review/ReviewCard.kt
@Composable
fun ReviewCard(review: ReviewResponse) {
    Card {
        Row {
            // Avatar circle with customer initials
            Column {
                // Customer name (first name) + "Verified Purchase" badge
                // Star rating (small, display only)
                // Review text
                // Date (formatted as "15 Jul 2026")
            }
        }
    }
}

DELIVERABLES:
- Firebase Admin SDK initialized in FastAPI
- send_notification() triggered on all key events
- All 5 notification API endpoints
- Review POST with delivery + no-duplicate validation
- Review GET with distribution data
- AgriConnectMessagingService (FCM handler)
- NotificationScreen with type icons + mark-read
- NotificationBell with unread badge + shake animation
- RatingSummaryCard with distribution bars
- ReviewCard composable
```

## Phase 9 Verification Plan

### Automated / Backend Verification
- Use Swagger to test the `POST /api/v1/reviews` logic by trying to review an order that isn't `delivered` to ensure proper HTTP 400 validations.
- Verify `GET /api/v1/reviews/product/{product_id}` calculates correct aggregated float ratings and correctly maps rating counts into a 5-star distribution dictionary.

### Manual / UI Verification
- Interact with the Android `ReviewScreen` to ensure the interactive 5-star Rating widget updates the internal compose state and triggers scale animations when tapped.
- Verify that `NotificationBell` dynamically renders the unread badge counter.

---

---
---

# 📊 PHASE 10 — Reports & Analytics

## Goal
Farmer and Admin analytics dashboards with charts, date range filtering, and CSV export.

---

## 📝 Build Prompt — Phase 10

```
You are a senior full-stack developer (FastAPI + Kotlin Jetpack Compose).

PROJECT: AgriConnect

TASK: Build the Reports & Analytics module.

════════════════════════════════════════════════
BACKEND — Reports APIs
════════════════════════════════════════════════

FILE: app/routers/reports.py

GET /api/v1/reports/farmer/summary
  Protected: role=farmer
  Query: ?start_date=&end_date= (defaults to last 30 days)
  Returns:
    {
      total_revenue: float,
      total_orders: int,
      units_sold: float,
      best_product: {name, revenue},
      daily_revenue: [{date, revenue, orders}],     ← for line chart
      product_breakdown: [{product_name, revenue, orders, avg_rating}]  ← for bar chart
    }

SQL for daily_revenue:
  SELECT DATE(o.created_at) as date,
         SUM(oi.subtotal) as revenue,
         COUNT(DISTINCT o.id) as orders
  FROM order_items oi
  JOIN orders o ON o.id = oi.order_id
  WHERE oi.farmer_id = :farmer_id
    AND o.payment_status = 'success'
    AND o.created_at BETWEEN :start_date AND :end_date
  GROUP BY DATE(o.created_at)
  ORDER BY date

GET /api/v1/reports/farmer/monthly
  Returns last 12 months aggregated by month

GET /api/v1/reports/admin/overview
  Protected: role=admin (via admin session or JWT)
  Query: ?start_date=&end_date=&preset=today|7d|30d|90d
  Returns:
    {
      total_revenue, total_orders, new_farmers, new_customers,
      daily_data: [{date, revenue, orders}],
      order_status_dist: {placed:X, preparing:Y, delivered:Z, ...},
      revenue_by_category: [{category, revenue}],
      top_products: [{name, farmer, orders, revenue}],
      top_farmers: [{name, village, revenue, orders, rating}]
    }

GET /api/v1/reports/farmer/export-csv
  Protected: role=farmer
  Query: ?start_date=&end_date=
  Returns: StreamingResponse with CSV content
  Headers: Content-Disposition: attachment; filename="farmer_report.csv"

  from fastapi.responses import StreamingResponse
  import csv, io
  def generate_csv(rows):
      output = io.StringIO()
      writer = csv.DictWriter(output, fieldnames=rows[0].keys())
      writer.writeheader()
      writer.writerows(rows)
      output.seek(0)
      return output

════════════════════════════════════════════════
ANDROID — Farmer Reports Screen
════════════════════════════════════════════════

FILE: presentation/farmer/reports/FarmerReportsScreen.kt
@Composable
fun FarmerReportsScreen(viewModel: FarmerReportsViewModel = hiltViewModel()) {
    Column {
        // Date range selector row:
        //   Preset chips: "Today" | "7 Days" | "30 Days" | "3 Months"
        //   Custom range: two DatePicker buttons (From / To)
        
        // KPI summary cards row:
        //   Total Revenue | Orders | Units Sold | Best Product
        //   Animated counter on data load
        
        // "Revenue Trend" card:
        //   Line chart using Canvas (draw manually):
        //   - X axis: date labels
        //   - Y axis: ₹ values
        //   - Smooth bezier curve path
        //   - Gradient fill under curve
        //   - Tap a point to show tooltip (day + ₹amount)
        
        // "Product Performance" card:
        //   Horizontal bar chart per product:
        //   Product name | ████████ ₹ revenue
        //   Animated bar width on load
        
        // "Products Table" (LazyColumn):
        //   Product | Orders | Revenue | Avg Rating | Stock Left
        
        // "Export CSV" button:
        //   GET /reports/farmer/export-csv → download via browser intent
        //   Or use DownloadManager for in-app download
    }
}

════════════════════════════════════════════════
CHARTS IN KOTLIN (Canvas-based, no external lib)
════════════════════════════════════════════════

FILE: presentation/common/charts/LineChart.kt
@Composable
fun LineChart(
    data: List<Pair<String, Float>>,  // (label, value)
    lineColor: Color = FarmerGreen,
    modifier: Modifier = Modifier
) {
    val maxValue = data.maxOfOrNull { it.second } ?: 1f
    Canvas(modifier.padding(16.dp)) {
        val points = data.mapIndexed { i, (_, v) ->
            Offset(i * (size.width / (data.size - 1)), size.height - (v / maxValue * size.height))
        }
        // Draw gradient fill
        val path = Path().apply {
            moveTo(points.first().x, size.height)
            points.forEach { lineTo(it.x, it.y) }
            lineTo(points.last().x, size.height)
            close()
        }
        drawPath(path, brush = Brush.verticalGradient(listOf(lineColor.copy(0.3f), Color.Transparent)))
        // Draw line
        val linePath = Path().apply {
            moveTo(points.first().x, points.first().y)
            points.drop(1).forEach { lineTo(it.x, it.y) }
        }
        drawPath(linePath, color = lineColor, style = Stroke(width = 3.dp.toPx(),
                 cap = StrokeCap.Round, join = StrokeJoin.Round))
        // Draw dots
        points.forEach { drawCircle(lineColor, radius = 5.dp.toPx(), center = it) }
    }
    // X-axis labels row below Canvas
}

FILE: presentation/common/charts/BarChart.kt
@Composable
fun BarChart(
    data: List<Pair<String, Float>>,
    barColor: Color = FarmerGreen,
    modifier: Modifier = Modifier
) {
    // Animated bars using animateFloatAsState
    // Each bar: Box with height = (value/max * maxHeight).dp
    // Labels below each bar
    // Value above each bar
}

DELIVERABLES:
- Farmer summary API with daily data for chart
- Monthly earnings API
- Admin overview API with all aggregations
- CSV export endpoint (StreamingResponse)
- FarmerReportsScreen with date range presets
- LineChart composable (Canvas, no external lib)
- BarChart composable (Canvas)
- Animated KPI counters
- CSV download via DownloadManager
```

## Phase 10 Verification Plan

### Automated / Backend Verification
- Hit `GET /api/v1/reports/farmer/summary` via Swagger to verify the custom grouping SQL functions calculate correct aggregated date arrays and map missing days properly.
- Call `GET /api/v1/reports/farmer/export-csv` and ensure the `Content-Disposition` header successfully streams `text/csv` formatted data.

### Manual / UI Verification
- Interact with the Android `FarmerReportsScreen` and test the date preset chips (Today/7d/30d) to ensure the UI states trigger new API requests.
- Visually verify that `LineChart.kt` perfectly draws the bezier curve by executing `Path().lineTo()` inside the custom Canvas view without clipping constraints.

---
---

# 🧠 PHASE 11 — Geo-Location & Smart Algorithms

## Goal
Implement all intelligent algorithms: geo-location filtering (optimized), product recommendations, full-text search, and stock verification with row locking.

---

## 📝 Build Prompt — Phase 11

```
You are a senior backend engineer specializing in geospatial queries, search algorithms,
and PostgreSQL performance tuning.

PROJECT: AgriConnect

TASK: Implement all smart algorithms with production-grade performance.

════════════════════════════════════════════════
ALGORITHM 1: Optimized Geo-Location Filtering
════════════════════════════════════════════════

In Alembic migration, add:
  -- Indexes for geo queries
  CREATE INDEX CONCURRENTLY idx_products_latlon ON products (latitude, longitude);
  CREATE INDEX CONCURRENTLY idx_products_active_approved 
    ON products (is_active, is_approved) WHERE is_active AND is_approved;
  CREATE INDEX CONCURRENTLY idx_farmers_approved ON farmers (is_approved) WHERE is_approved;

PostgreSQL custom function (already added in Phase 2):
  CREATE OR REPLACE FUNCTION haversine_km(lat1 float, lon1 float, lat2 float, lon2 float)
  RETURNS float AS $$ ... $$ LANGUAGE plpgsql IMMUTABLE STRICT;

Bounding box pre-filter query pattern (use in all geo queries):
  -- 1 degree latitude ≈ 111 km
  -- 1 degree longitude ≈ 111 * cos(lat) km
  latitude  BETWEEN :lat - (:radius / 111.0)  AND :lat + (:radius / 111.0)
  AND longitude BETWEEN :lng - (:radius / (111.0 * COS(RADIANS(:lat))))
                       AND :lng + (:radius / (111.0 * COS(RADIANS(:lat))))
  AND haversine_km(latitude, longitude, :lat, :lng) <= :radius

Android — useLocation:
FILE: data/location/LocationManager.kt
class LocationManager @Inject constructor(@ApplicationContext private val context: Context) {
    private val fusedClient = LocationServices.getFusedLocationProviderClient(context)
    
    suspend fun getCurrentLocation(): LatLng? {
        return suspendCancellableCoroutine { cont ->
            val request = CurrentLocationRequest.Builder()
                .setPriority(Priority.PRIORITY_HIGH_ACCURACY)
                .build()
            fusedClient.getCurrentLocation(request, null).addOnSuccessListener { loc ->
                cont.resume(loc?.let { LatLng(it.latitude, it.longitude) })
            }.addOnFailureListener { cont.resume(null) }
        }
    }
    
    fun startLocationUpdates(callback: (LatLng) -> Unit): LocationCallback {
        // For tracking screens
    }
}

════════════════════════════════════════════════
ALGORITHM 2: Product Recommendation Engine
════════════════════════════════════════════════

FILE: app/services/geo_service.py (expand with recommendation logic)

GET /api/v1/products/recommendations?lat=&lng=&customer_id= (optional)

Logic (4-signal weighted scoring):

async def get_recommendations(db, lat, lng, customer_id=None, limit=12):
    
    # Signal 1: Popular nearby products (weight 0.40)
    # Most ordered in last 30 days, within 20km
    popular_query = """
        SELECT p.id, COUNT(oi.id) as order_count
        FROM products p
        JOIN order_items oi ON oi.product_id = p.id
        JOIN orders o ON o.id = oi.order_id
        WHERE o.created_at >= NOW() - INTERVAL '30 days'
          AND o.payment_status = 'success'
          AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= 20
        GROUP BY p.id
    """
    
    # Signal 2: Previously ordered farmers' products (weight 0.30)
    # (if customer_id provided)
    farmer_query = """
        SELECT DISTINCT p.id
        FROM products p
        WHERE p.farmer_id IN (
            SELECT DISTINCT oi.farmer_id FROM order_items oi
            JOIN orders o ON o.id = oi.order_id
            WHERE o.customer_id = :customer_id AND o.payment_status = 'success'
        )
        AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= 20
    """
    
    # Signal 3: Fresh products (weight 0.20)
    # Harvested in last 3 days
    fresh_query = """
        SELECT p.id FROM products p
        WHERE p.harvest_date >= CURRENT_DATE - INTERVAL '3 days'
          AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= 20
    """
    
    # Signal 4: Category preference (weight 0.10)
    # Customer's most ordered categories
    category_query = """
        SELECT p.id FROM products p
        WHERE p.category_id IN (
            SELECT p2.category_id FROM order_items oi
            JOIN products p2 ON p2.id = oi.product_id
            JOIN orders o ON o.id = oi.order_id
            WHERE o.customer_id = :customer_id
            GROUP BY p2.category_id ORDER BY COUNT(*) DESC LIMIT 2
        )
        AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= 20
    """
    
    # Combine scores in Python dict
    scores = {}  # product_id → score
    for pid, count in popular_results:
        scores[pid] = scores.get(pid, 0) + 0.40 * min(count/10, 1)
    for pid in farmer_results:
        scores[pid] = scores.get(pid, 0) + 0.30
    for pid in fresh_results:
        scores[pid] = scores.get(pid, 0) + 0.20
    for pid in category_results:
        scores[pid] = scores.get(pid, 0) + 0.10
    
    top_ids = sorted(scores, key=scores.get, reverse=True)[:limit]
    # Fetch full product details for top_ids
    return await fetch_products_by_ids(db, top_ids, lat, lng)

════════════════════════════════════════════════
ALGORITHM 3: Full-Text Search
════════════════════════════════════════════════

In Alembic migration:
  -- Add tsvector column
  ALTER TABLE products ADD COLUMN search_vector tsvector;
  
  -- GIN index for fast FTS
  CREATE INDEX idx_products_fts ON products USING GIN(search_vector);
  
  -- Auto-update trigger
  CREATE OR REPLACE FUNCTION update_products_search()
  RETURNS trigger AS $$
  BEGIN
    NEW.search_vector = to_tsvector('english',
      COALESCE(NEW.name, '') || ' ' ||
      COALESCE(NEW.description, '') || ' ' ||
      COALESCE((SELECT name FROM categories WHERE id = NEW.category_id), '') || ' ' ||
      COALESCE((SELECT name || ' ' || village FROM farmers WHERE id = NEW.farmer_id), '')
    );
    RETURN NEW;
  END;
  $$ LANGUAGE plpgsql;
  
  CREATE TRIGGER products_search_update
    BEFORE INSERT OR UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_products_search();
  
  -- Update existing rows
  UPDATE products SET search_vector = to_tsvector('english',
    COALESCE(name,'') || ' ' || COALESCE(description,''));

In search query (FastAPI):
  WHERE (:search IS NULL OR 
         search_vector @@ plainto_tsquery('english', :search))
  ORDER BY ts_rank(search_vector, plainto_tsquery('english', :search)) DESC

════════════════════════════════════════════════
ALGORITHM 4: Stock Verification (Race Condition Safe)
════════════════════════════════════════════════

In app/services/order_service.py (already in Phase 6 but formalize here):

async def place_order_with_stock_lock(db: AsyncSession, customer_id, cart_items, delivery_info):
    async with db.begin():  # transaction
        order_details = []
        for item in cart_items:
            # Row-level lock prevents concurrent depletion
            result = await db.execute(
                text("SELECT id, name, stock_available, price_per_unit FROM products "
                     "WHERE id = :id FOR UPDATE NOWAIT"),
                {"id": str(item.product_id)}
            )
            product = result.fetchone()
            if not product:
                raise HTTPException(404, f"Product not found: {item.product_id}")
            if product.stock_available < item.quantity:
                raise HTTPException(409, {
                    "error": "insufficient_stock",
                    "product_name": product.name,
                    "requested": item.quantity,
                    "available": float(product.stock_available)
                })
            order_details.append({...})
        
        # Create order + items within same transaction
        order = await create_order_records(db, order_details, delivery_info)
        
        # Deduct stock (still within locked transaction)
        for item in cart_items:
            await db.execute(
                text("UPDATE products SET stock_available = stock_available - :qty "
                     "WHERE id = :id"),
                {"qty": item.quantity, "id": str(item.product_id)}
            )
        
        # Transaction commits automatically on exit
        return order

Android — handle 409 Conflict response:
  In CartViewModel / CheckoutViewModel:
  when (response.code()) {
      409 -> {
          val error = gson.fromJson(response.errorBody()?.string(), StockError::class.java)
          _uiState.value = UiState.Error(
              "Only ${error.available} ${error.unit} of '${error.product_name}' available"
          )
      }
  }

════════════════════════════════════════════════
ALGORITHM 5: Search Autocomplete
════════════════════════════════════════════════

GET /api/v1/products/autocomplete?q=tom&lat=&lng=
  Returns top 5 matching product names + category for search suggestions

SQL:
  SELECT DISTINCT p.name, c.name as category
  FROM products p JOIN categories c ON c.id = p.category_id
  WHERE p.search_vector @@ to_tsquery('english', :q || ':*')
    AND p.is_active AND p.is_approved
  ORDER BY ts_rank(p.search_vector, to_tsquery('english', :q || ':*')) DESC
  LIMIT 5

Android — in SearchScreen:
  LaunchedEffect(query) {
      delay(300)  // debounce
      if (query.length >= 2) viewModel.getAutocomplete(query)
  }
  // Show autocomplete dropdown below search bar
  // Tapping suggestion: sets query and triggers full search

DELIVERABLES:
- Bounding box + haversine optimized geo query
- GIN index + tsvector trigger for FTS
- 4-signal recommendation engine
- SELECT FOR UPDATE NOWAIT stock locking
- LocationManager with Fused Location Provider
- All algorithms integrated into their respective API endpoints
```

## Phase 11 Verification Plan

> [!WARNING]  
> The Phase 11 prompt requests Postgres-specific features (`tsvector`/`GIN` indexes and `FOR UPDATE NOWAIT`). Since we are currently running on **SQLite** for the prototype, I will implement **SQLite FTS5** (Full Text Search) for the search logic and standard transaction locking (without `NOWAIT`) for the stock verification to keep the algorithms functional without crashing the DB engine.

### Automated / Backend Verification
- Use Swagger to hit `GET /api/v1/products/recommendations` with different `lat/lng` bounds to ensure the 4-signal ranking algorithm effectively weights and filters the mocked dataset.
- Trigger parallel `POST /api/v1/orders` requests to ensure transaction locking properly deducts stock sequentially without racing.

### Manual / UI Verification
- Interact with the Android `SearchScreen` and type 2 characters to verify the 300ms debounce successfully fires the autocomplete payload.
- Verify `LocationManager` properly retrieves the `FusedLocationProviderClient` coordinate pair on emulator/device when permissions are granted.

---

---
---

# ✅ PHASE 12 — Polish, Testing & Deployment

## Goal
Final UI polish, error/loading states, unit + integration tests, and Docker + Cloud Run deployment.

---

## 📝 Build Prompt — Phase 12

```
You are a senior full-stack developer and DevOps engineer.

PROJECT: AgriConnect

TASK: Final polish, testing, and deployment to production.

════════════════════════════════════════════════
ANDROID — UI POLISH
════════════════════════════════════════════════

1. Loading States (Shimmer Effect):
FILE: presentation/common/ShimmerBox.kt
@Composable
fun ShimmerBox(modifier: Modifier) {
    val shimmerColors = listOf(Color(0xFFE0E0E0), Color(0xFFF5F5F5), Color(0xFFE0E0E0))
    val transition = rememberInfiniteTransition()
    val translateAnim by transition.animateFloat(
        0f, 1000f,
        animationSpec = infiniteRepeatable(tween(1200, easing = LinearEasing))
    )
    Box(modifier.background(
        brush = Brush.linearGradient(shimmerColors,
            start = Offset(translateAnim - 1000f, 0f),
            end = Offset(translateAnim, 0f))
    ))
}

Use ShimmerBox in ProductCard skeleton, DashboardCard skeleton, OrderRow skeleton.

2. Empty States:
FILE: presentation/common/EmptyState.kt
@Composable
fun EmptyState(
    icon: ImageVector,
    title: String,
    subtitle: String,
    actionLabel: String? = null,
    onAction: (() -> Unit)? = null
) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        // Large icon in faded green circle
        Icon(icon, contentDescription = null, modifier = Modifier.size(80.dp), tint = FarmerGreenLight.copy(0.5f))
        Spacer(16.dp)
        Text(title, style = MaterialTheme.typography.titleLarge)
        Text(subtitle, style = MaterialTheme.typography.bodyMedium, color = TextMuted)
        if (actionLabel != null) {
            Spacer(24.dp)
            Button(onAction!!) { Text(actionLabel) }
        }
    }
}
// Use for: Empty Cart | No Orders | No Products | No Notifications | No Results

3. Micro-Animations:
- ProductCard enter animation: LazyColumn items with animateItemPlacement()
- Button click: scale down to 0.96f on press (interactionSource + Indication)
- FAB: animated visibility (AnimatedVisibility with slideInVertically)
- Stats cards: staggered entrance (LaunchedEffect index-based delay)
- Cart badge: AnimatedContent on count change
- Pull-to-refresh: SwipeRefresh from accompanist

4. Error Handling:
- Network errors: Snackbar with "Retry" action
- Auth errors (401): auto-navigate to login, clear token
- 409 Stock conflict: dialog showing available quantity
- Generic errors: ErrorScreen composable with retry button

5. Accessibility:
- contentDescription on all Icon and Image composables
- semantics { heading() } on section titles
- Minimum touch target: 48.dp
- High contrast colors (WCAG AA compliance confirmed)

════════════════════════════════════════════════
BACKEND — POLISH
════════════════════════════════════════════════

1. Redis Caching:
FILE: app/utils/cache.py
import redis.asyncio as redis
from app.config import settings

redis_client = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)

async def cache_get(key: str): return await redis_client.get(key)
async def cache_set(key: str, value: str, ttl: int = 300): 
    await redis_client.setex(key, ttl, value)
async def cache_delete(key: str): await redis_client.delete(key)

Cache these endpoints:
  GET /products → cache key: "products:{lat}:{lng}:{radius}:{category}:{sort}:{page}"   TTL: 300s
  GET /products/categories → "categories"   TTL: 3600s
  GET /products/{id} → "product:{id}"   TTL: 600s
  Invalidate on: product create/update/delete, farmer approval

2. Rate Limiting:
  pip install slowapi
  from slowapi import Limiter
  limiter = Limiter(key_func=get_remote_address)
  @app.state.limiter = limiter
  
  Apply to auth routes: @limiter.limit("5/minute")
  Apply to public routes: @limiter.limit("100/minute")

3. Request Validation:
  Pydantic validators for all input (already done in schemas)
  Add custom validators:
    @field_validator('mobile')
    def validate_mobile(cls, v):
        if not re.match(r'^[6-9]\d{9}$', v):
            raise ValueError('Invalid Indian mobile number')
        return v

════════════════════════════════════════════════
TESTING
════════════════════════════════════════════════

Backend (pytest + pytest-asyncio):
FILE: tests/test_auth.py
@pytest.mark.asyncio
async def test_register_farmer(client: AsyncClient, test_db):
    response = await client.post("/api/v1/auth/register/farmer", json={
        "name": "Test Farmer", "mobile": "9876543210", "email": "farmer@test.com",
        "password": "Test@123", "confirm_password": "Test@123",
        "farm_name": "Test Farm", "village": "Pune", ...
    })
    assert response.status_code == 201
    assert "user_id" in response.json()

@pytest.mark.asyncio  
async def test_login_unapproved_farmer_fails(client, test_db, farmer_fixture):
    response = await client.post("/api/v1/auth/login", json={
        "identifier": "farmer@test.com", "password": "Test@123", "role": "farmer"
    })
    assert response.status_code == 403

Write tests for:
  - auth: register, OTP, login (all 3 roles), forgot password
  - products: CRUD, geo-filter, search, recommendations
  - orders: place (success + stock failure), payment verify, cancel
  - admin: approve farmer, assign delivery, refund

Android (JUnit + MockK):
FILE: FarmerProductsViewModelTest.kt
@Test
fun `loadProducts updates state correctly`() = runTest {
    val mockRepo = mockk<ProductRepository>()
    coEvery { mockRepo.getFarmerProducts() } returns Result.success(fakeProducts)
    val vm = FarmerProductsViewModel(mockRepo)
    vm.loadProducts()
    assert(vm.productsState.value is UiState.Success)
}

════════════════════════════════════════════════
DEPLOYMENT
════════════════════════════════════════════════

FILE: backend/Dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]

FILE: docker-compose.yml
version: '3.9'
services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: agriconnect
      POSTGRES_USER: agriuser
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U agriuser"]
      interval: 10s
  
  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
  
  backend:
    build: ./backend
    depends_on:
      postgres: { condition: service_healthy }
      redis: { condition: service_started }
    env_file: ./backend/.env
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://agriuser:${POSTGRES_PASSWORD}@postgres:5432/agriconnect
      REDIS_URL: redis://redis:6379

volumes:
  postgres_data:
  redis_data:

Cloud Run deployment:
  # Build and push
  docker build -t gcr.io/{PROJECT_ID}/agriconnect-backend .
  docker push gcr.io/{PROJECT_ID}/agriconnect-backend
  
  # Deploy via gcloud or cloudrun MCP tool
  gcloud run deploy agriconnect-backend \
    --image gcr.io/{PROJECT_ID}/agriconnect-backend \
    --region asia-south1 \
    --platform managed \
    --allow-unauthenticated \
    --set-env-vars "DATABASE_URL=..." \
    --min-instances 1 \
    --max-instances 10 \
    --memory 1Gi

Android APK:
  # Release build
  ./gradlew assembleRelease
  # Sign with keystore
  # Upload to Google Play Console (internal testing track first)

FILE: README.md
# AgriConnect
## Setup Instructions
### Backend
  1. cp .env.example .env  (fill all values)
  2. docker-compose up -d postgres redis
  3. alembic upgrade head
  4. uvicorn app.main:app --reload
  5. Visit http://localhost:8000/docs

### Android
  1. Open in Android Studio
  2. Update BASE_URL in NetworkModule.kt
  3. Add google-services.json to app/
  4. Add razorpay_key to BuildConfig
  5. Run on emulator or device (API 26+)

FINAL CHECKLIST:
  ✓ All 12 modules working end-to-end
  ✓ Farmer register → OTP → admin approve → add product → customer order → payment → delivery
  ✓ Shimmer loading on all list screens
  ✓ Empty states on all screens
  ✓ FCM push notifications firing
  ✓ Reviews only allowed after delivery
  ✓ Stock lock preventing race conditions
  ✓ Geo-filter returning correct nearby products
  ✓ Docker build succeeds
  ✓ Cloud Run deployed + health check passing
  ✓ Android APK builds in release mode
  ✓ Backend tests passing (pytest)
  ✓ Android unit tests passing
  ✓ README complete
```

---

## 📦 Full Dependency Summary

### FastAPI Backend
```
fastapi, uvicorn[standard], sqlalchemy[asyncio], asyncpg, alembic
pydantic, pydantic-settings, python-jose[cryptography], passlib[bcrypt]
python-multipart, redis[asyncio], cloudinary, razorpay, firebase-admin
slowapi, httpx, Pillow, pytest, pytest-asyncio
```

### Android (Kotlin)
```
Jetpack Compose, Material3, Navigation Compose
Hilt, Retrofit2, OkHttp3, Room, Coil
Google Maps SDK, Play Services Location
Firebase BOM (Messaging, Analytics)
Razorpay Checkout SDK
DataStore Preferences, Coroutines, Lifecycle
```

---

## 🔑 Environment Variables

```env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/agriconnect
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-super-secret-jwt-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

RAZORPAY_KEY_ID=rzp_test_xxxx
RAZORPAY_KEY_SECRET=xxxx

CLOUDINARY_CLOUD_NAME=xxxx
CLOUDINARY_API_KEY=xxxx
CLOUDINARY_API_SECRET=xxxx

GOOGLE_MAPS_API_KEY=xxxx

FIREBASE_CREDENTIALS_JSON=/path/to/serviceAccountKey.json
# or as inline JSON string for Cloud Run

MSG91_API_KEY=xxxx          # for SMS OTP
MSG91_TEMPLATE_ID=xxxx
```

## Phase 12 Verification Plan

> [!TIP]
> **User Request Addressed:** 
> 1. **SQLite Deployment:** We will configure the Dockerfile to simply bundle the local `agriconnect.db` file so the Cloud Run instance boots instantly with all our test data, without needing a costly Cloud SQL Postgres instance.
> 2. **Free Maps:** I will replace the `com.google.maps.android:maps-compose` dependency with `osmdroid` (OpenStreetMap). This provides a completely **free** map rendering engine on Android, avoiding any Google Maps API billing!

### Automated / Backend Verification
- Ensure the Docker container builds successfully via `docker build` and the `uvicorn` server binds correctly to `0.0.0.0:8000` exposing the SQLite database.
- Hit `GET /api/v1/products` and verify the Redis caching layer (or memory fallback) wraps the response.

### Manual / UI Verification
- Interact with the Android app to ensure `ShimmerBox` placeholders display gracefully while loading data.
- Open the location/tracking screens and verify OpenStreetMap (OSMDroid) renders the map tiles correctly without requiring a Google API Key.

---
