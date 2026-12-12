import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Text, DateTime, ForeignKey, func, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid as UUID, JSON as JSONB
from app.database import Base
import enum


class DeliveryStatus(str, enum.Enum):
    ASSIGNED = "assigned"
    PICKED_UP = "picked_up"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    FAILED = "failed"


class DeliveryAssignment(Base):
    __tablename__ = "delivery_assignments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("orders.id"),
        nullable=False,
        unique=True,
    )
    # Delivery partner info
    delivery_partner_name: Mapped[Optional[str]] = mapped_column(String(100))
    delivery_partner_phone: Mapped[Optional[str]] = mapped_column(String(15))
    vehicle_number: Mapped[Optional[str]] = mapped_column(String(20))

    # Optimized route: list of {lat, lng, order_id, address, customer_name}
    optimized_route: Mapped[Optional[dict]] = mapped_column(JSONB)

    # Timing
    estimated_delivery_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True)
    )
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Status
    status: Mapped[DeliveryStatus] = mapped_column(
        SAEnum(DeliveryStatus, name="delivery_status_enum"),
        default=DeliveryStatus.ASSIGNED,
    )
    failure_reason: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    order: Mapped["Order"] = relationship(  # noqa: F821
        "Order", back_populates="delivery_assignment", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<DeliveryAssignment id={self.id} status={self.status}>"
