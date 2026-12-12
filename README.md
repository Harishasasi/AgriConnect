# AgriConnect 🌾

AgriConnect is a comprehensive Smart E-Commerce Platform bridging the gap between local farmers and customers, eliminating middlemen and empowering agricultural commerce.

## Tech Stack
- **Backend:** FastAPI, Python, SQLAlchemy (async), SQLite (Prototype), Redis (Caching), Uvicorn.
- **Frontend (Android):** Kotlin, Jetpack Compose, Hilt, Retrofit, OSMDroid (Maps).
- **Deployment:** Docker, Cloud Run.

## Setup Instructions

### Backend (Local / Docker)
1. Copy the environment template:
   ```bash
   cp .env.example .env
   ```
2. Make sure you set your required API Keys in `.env`:
   - JWT Secret
   - Razorpay Keys
   - Cloudinary Keys
   - Firebase Admin credentials JSON
   - MSG91 Keys

3. Run the complete backend infrastructure via Docker Compose:
   ```bash
   docker-compose up -d --build
   ```
   *(This boots Redis for caching and Uvicorn running on port 8000 using our embedded `agriconnect.db` SQLite engine for a fully self-contained prototype!)*

4. API Documentation will be accessible at:
   - [Swagger UI](http://localhost:8000/docs)
   - [ReDoc](http://localhost:8000/redoc)

### Android App
1. Open `agriconnect-android` in Android Studio.
2. Update the `BASE_URL` in `NetworkModule.kt` if running on a physical device. (For local emulator, `10.0.2.2:8000` is default).
3. Ensure `google-services.json` is placed in the `app/` directory for Firebase Push Notifications.
4. Add your Razorpay Key ID to the `local.properties` or `BuildConfig`.
5. Run the app on an Emulator or Device (Minimum API 26).

## Features
✓ Complete 3-tier Role System (Admin, Farmer, Customer)
✓ Dynamic Bounding Box Geo-Filtering & Full Text Search 
✓ 4-Factor Smart Recommendation Algorithm
✓ Race-Condition Safe Atomic Stock Locking 
✓ Premium Glassmorphism UI (Jetpack Compose)
✓ 100% Free Maps Integration (OSMDroid)

---
*Built with ❤️ by Antigravity*
