import firebase_admin
from firebase_admin import credentials, messaging
from typing import Optional
from app.config import settings
from app.models.notification import Notification

def init_firebase():
    if not firebase_admin._apps:
        try:
            # Mock initialization if credentials don't exist for local dev
            if getattr(settings, 'FIREBASE_CREDENTIALS_JSON', None):
                cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_JSON)
                firebase_admin.initialize_app(cred)
            else:
                print("Skipping Firebase initialization: no credentials found")
        except Exception as e:
            print(f"Firebase init error: {e}")

async def send_notification(
    db, 
    user_id, 
    user_type, 
    title, 
    message, 
    notif_type, 
    fcm_token: Optional[str] = None
):
    # 1. Store in DB
    notification = Notification(
        user_id=user_id, 
        user_type=user_type,
        title=title, 
        message=message, 
        type=notif_type
    )
    db.add(notification)
    await db.commit()
    
    # 2. FCM push (best effort)
    if fcm_token and firebase_admin._apps:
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
