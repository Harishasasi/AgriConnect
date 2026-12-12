import uuid
from typing import Optional, List
from datetime import date
from pydantic import BaseModel
from .product import ProductResponse
from .order import OrderItemResponse

class DashboardStatsResponse(BaseModel):
    total_products: int
    active_orders: int
    pending_orders: int
    today_earnings: float
    monthly_earnings: float

class DailyEarningItem(BaseModel):
    date: date
    amount: float

class EarningsDailyResponse(BaseModel):
    days: int
    earnings: List[DailyEarningItem]
    total: float

class MonthlyEarningItem(BaseModel):
    month: date
    amount: float

class EarningsMonthlyResponse(BaseModel):
    months: int
    earnings: List[MonthlyEarningItem]
    total: float

class FarmerProfileUpdate(BaseModel):
    name: Optional[str] = None
    farm_name: Optional[str] = None
    farm_address: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    bank_account: Optional[str] = None
    ifsc_code: Optional[str] = None
    upi_id: Optional[str] = None
    profile_image: Optional[str] = None

class FarmerOrderUpdateStatus(BaseModel):
    status: str
