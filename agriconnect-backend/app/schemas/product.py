import uuid
from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel


class CategoryResponse(BaseModel):
    id: int
    name: str
    icon: Optional[str] = None
    slug: str
    product_count: Optional[int] = 0

    model_config = {"from_attributes": True}


class ProductCreate(BaseModel):
    name: str
    category_id: int
    is_organic: bool = False
    quantity: float
    unit: str                       # kg, litre, piece
    price_per_unit: float
    stock_available: float
    harvest_date: Optional[date] = None
    expiry_date: Optional[date] = None
    description: Optional[str] = None
    delivery_radius_km: int = 20
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category_id: Optional[int] = None
    is_organic: Optional[bool] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    price_per_unit: Optional[float] = None
    stock_available: Optional[float] = None
    harvest_date: Optional[date] = None
    expiry_date: Optional[date] = None
    description: Optional[str] = None
    delivery_radius_km: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_active: Optional[bool] = None


class FarmerMiniResponse(BaseModel):
    id: uuid.UUID
    name: str
    farm_name: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    profile_image: Optional[str] = None
    avg_rating: Optional[float] = None  # computed, not a db column

    model_config = {"from_attributes": True}


class ProductResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_organic: bool
    quantity: float
    unit: str
    price_per_unit: float
    stock_available: float
    harvest_date: Optional[date] = None
    expiry_date: Optional[date] = None
    delivery_radius_km: int
    is_active: bool
    is_approved: bool
    category: Optional[CategoryResponse] = None
    farmer: Optional[FarmerMiniResponse] = None
    distance_km: Optional[float] = None
    avg_rating: float = 0.0
    review_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    items: List[ProductResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
