import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Boolean, Text, Numeric, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid as UUID
from app.database import Base


class Farmer(Base):
    __tablename__ = "farmers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    mobile: Mapped[str] = mapped_column(String(15), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)

    # Farm details
    farm_name: Mapped[Optional[str]] = mapped_column(String(200))
    farm_address: Mapped[Optional[str]] = mapped_column(Text)
    village: Mapped[Optional[str]] = mapped_column(String(100))
    district: Mapped[Optional[str]] = mapped_column(String(100))
    state: Mapped[Optional[str]] = mapped_column(String(100))
    pincode: Mapped[Optional[str]] = mapped_column(String(10))

    # Geo-location
    latitude: Mapped[Optional[float]] = mapped_column(Numeric(10, 8))
    longitude: Mapped[Optional[float]] = mapped_column(Numeric(11, 8))

    # KYC & Banking
    aadhaar_number: Mapped[Optional[str]] = mapped_column(String(12))
    bank_account: Mapped[Optional[str]] = mapped_column(String(20))
    ifsc_code: Mapped[Optional[str]] = mapped_column(String(11))
    upi_id: Mapped[Optional[str]] = mapped_column(String(100))

    # Status
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)  # activated after OTP

    # Profile
    profile_image: Mapped[Optional[str]] = mapped_column(String(500))
    fcm_token: Mapped[Optional[str]] = mapped_column(String(500))

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    products: Mapped[List["Product"]] = relationship(  # noqa: F821
        "Product", back_populates="farmer", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<Farmer id={self.id} name={self.name}>"
