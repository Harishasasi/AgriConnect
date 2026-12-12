from typing import Optional
import uuid
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.utils.security import decode_token
from app.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Decode JWT, look up user in the correct table, return user dict.
    Raises HTTP 401 if token is invalid or user not found.
    """
    payload = decode_token(token)
    user_id_str: str = payload.get("sub")
    role: str = payload.get("role")
    name: str = payload.get("name", "")

    if not user_id_str or not role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Convert string ID from JWT to uuid.UUID so SQLAlchemy UUID(as_uuid=True) doesn't crash
    try:
        user_uuid = uuid.UUID(user_id_str)
    except (ValueError, AttributeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: malformed user ID",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Lazy import to avoid circular imports
    user_obj = None
    if role == "farmer":
        from app.models.farmer import Farmer
        result = await db.execute(select(Farmer).where(Farmer.id == user_uuid))
        user_obj = result.scalar_one_or_none()
    elif role == "customer":
        from app.models.customer import Customer
        result = await db.execute(select(Customer).where(Customer.id == user_uuid))
        user_obj = result.scalar_one_or_none()
    elif role == "admin":
        from app.models.notification import Admin
        result = await db.execute(select(Admin).where(Admin.id == user_uuid))
        user_obj = result.scalar_one_or_none()

    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {"user": user_obj, "role": role, "user_id": user_id_str}


def require_role(*roles: str):
    """
    Dependency factory that restricts access to specific roles.
    Usage: Depends(require_role("farmer")) or Depends(require_role("admin", "farmer"))
    """
    async def _dependency(
        current: dict = Depends(get_current_user),
    ) -> dict:
        if current["role"] not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role(s): {', '.join(roles)}",
            )
        return current
    return _dependency


# Convenience dependency shortcuts
require_farmer = require_role("farmer")
require_customer = require_role("customer")
require_admin = require_role("admin")
require_farmer_or_admin = require_role("farmer", "admin")
