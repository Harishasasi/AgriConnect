from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func
import uuid

from app.database import get_db
from app.dependencies import get_current_user
from app.models.notification import Notification

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("")
async def get_notifications(
    is_read: bool = None,
    page: int = 1,
    page_size: int = 20,
    current: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = current["user"].id
    stmt = select(Notification).where(Notification.user_id == user_id)
    if is_read is not None:
        stmt = stmt.where(Notification.is_read == is_read)
    
    stmt = stmt.order_by(Notification.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    res = await db.execute(stmt)
    notifications = res.scalars().all()
    
    return [{
        "id": n.id,
        "title": n.title,
        "message": n.message,
        "type": n.type,
        "is_read": n.is_read,
        "created_at": n.created_at
    } for n in notifications]

@router.put("/{notification_id}/read")
async def mark_read(
    notification_id: uuid.UUID,
    current: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = current["user"].id
    stmt = update(Notification).where(Notification.id == notification_id, Notification.user_id == user_id).values(is_read=True)
    await db.execute(stmt)
    await db.commit()
    return {"message": "Notification marked as read"}

@router.put("/read-all")
async def mark_all_read(
    current: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = current["user"].id
    stmt = update(Notification).where(Notification.user_id == user_id, Notification.is_read == False).values(is_read=True)
    await db.execute(stmt)
    await db.commit()
    return {"message": "All notifications marked as read"}

@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: uuid.UUID,
    current: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = current["user"].id
    stmt = delete(Notification).where(Notification.id == notification_id, Notification.user_id == user_id)
    await db.execute(stmt)
    await db.commit()
    return {"message": "Notification deleted"}

@router.get("/unread-count")
async def get_unread_count(
    current: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = current["user"].id
    stmt = select(func.count(Notification.id)).where(Notification.user_id == user_id, Notification.is_read == False)
    count = (await db.execute(stmt)).scalar() or 0
    return {"count": count}
