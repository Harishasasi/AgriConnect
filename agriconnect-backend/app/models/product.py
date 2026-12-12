import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    String, Boolean, Text, Numeric, DateTime, Integer,
    Date, ForeignKey, func, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid as UUID
from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    icon: Mapped[Optional[str]] = mapped_column(String(10))   # emoji
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    # Relationships
    products: Mapped[List["Product"]] = relationship(
        "Product", back_populates="category", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<Category id={self.id} name={self.name}>"


class Product(Base):
    __tablename__ = "products"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    # Foreign keys
    farmer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False
    )
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("categories.id"), nullable=False
    )

    # Product details
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    image_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_organic: Mapped[bool] = mapped_column(Boolean, default=False)

    # Pricing & inventory
    quantity: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)       # kg, litre, piece
    price_per_unit: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    stock_available: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)

    # Dates
    harvest_date: Mapped[Optional[datetime]] = mapped_column(Date)
    expiry_date: Mapped[Optional[datetime]] = mapped_column(Date)

    # Delivery
    delivery_radius_km: Mapped[int] = mapped_column(Integer, default=20)

    # Geo-location (product/farm location)
    latitude: Mapped[Optional[float]] = mapped_column(Numeric(10, 8))
    longitude: Mapped[Optional[float]] = mapped_column(Numeric(11, 8))

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)

    # Full text search vector - Using Text for SQLite compatibility
    search_vector: Mapped[Optional[str]] = mapped_column(Text)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    farmer: Mapped["Farmer"] = relationship(  # noqa: F821
        "Farmer", back_populates="products", lazy="select"
    )
    category: Mapped["Category"] = relationship(
        "Category", back_populates="products", lazy="select"
    )
    order_items: Mapped[List["OrderItem"]] = relationship(  # noqa: F821
        "OrderItem", back_populates="product", lazy="select"
    )
    reviews: Mapped[List["Review"]] = relationship(  # noqa: F821
        "Review", back_populates="product", lazy="select"
    )
    cart_items: Mapped[List["Cart"]] = relationship(  # noqa: F821
        "Cart", back_populates="product", lazy="select"
    )

    # Indexes
    __table_args__ = (
        Index("idx_products_latlon", "latitude", "longitude"),
        Index("idx_products_farmer", "farmer_id"),
        Index("idx_products_category", "category_id"),
        Index(
            "idx_products_active_approved",
            "is_active",
            "is_approved",
            postgresql_where=(
                # Partial index for active + approved products
                # (evaluated at DDL time — placeholder, handled in migration)
            ),
        ),
    )

    def __repr__(self) -> str:
        return f"<Product id={self.id} name={self.name}>"
