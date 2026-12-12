from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text, func
import uuid
from typing import Optional, List

from app.database import get_db
from app.models.product import Product, Category
from app.schemas.product import ProductResponse, CategoryResponse, ProductListResponse
from app.config import settings
from app.utils.cache import cache_get, cache_set
import json

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("", response_model=ProductListResponse)
async def list_products(
    lat: Optional[float] = None,
    lng: Optional[float] = None,
    radius_km: int = Query(20, description="Delivery radius filter"),
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    is_organic: Optional[bool] = None,
    sort_by: Optional[str] = "distance", # price_asc, price_desc, distance, rating
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db)
):
    # Phase 12 Caching Layer
    cache_key = f"products:{lat}:{lng}:{radius_km}:{category_id}:{search}:{min_price}:{max_price}:{is_organic}:{sort_by}:{page}:{page_size}"
    cached_data = await cache_get(cache_key)
    if cached_data:
        return json.loads(cached_data)

    # SQLite compatible search fallback
    search_condition = "AND (:search IS NULL OR p.name LIKE :search_like OR p.description LIKE :search_like)"
    
    # We default lat/lng to 0 if not provided, distance will be huge but we handle it via radius check
    _lat = lat if lat is not None else 0.0
    _lng = lng if lng is not None else 0.0
    
    # In SQLite we don't have bounding box optimization easily, so we just calculate haversine
    # We also do LEFT JOIN on reviews to get avg rating.
    # Note: SQLite `AVG()` on empty returns NULL, handled via COALESCE.
    sql_base = f"""
    WITH base AS (
        SELECT 
            p.id, p.name, p.description, p.image_url, p.is_organic, p.quantity, p.unit, 
            p.price_per_unit, p.stock_available, p.harvest_date, p.expiry_date, 
            p.delivery_radius_km, p.is_active, p.is_approved, p.created_at,
            p.category_id, p.farmer_id,
            f.name as farmer_name, f.village as farm_village, f.district as district, f.profile_image as farmer_profile_image, NULL as farmer_rating,
            c.name as category_name, c.icon as category_icon, c.slug as category_slug,
            haversine_km(p.latitude, p.longitude, :lat, :lng) as distance_km,
            COALESCE(AVG(r.rating), 0) as avg_rating,
            COUNT(r.id) as review_count
        FROM products p
        JOIN farmers f ON f.id = p.farmer_id
        JOIN categories c ON c.id = p.category_id
        LEFT JOIN reviews r ON r.product_id = p.id
        WHERE p.is_active = 1 AND p.is_approved = 1 AND f.is_approved = 1
          AND (:category_id IS NULL OR p.category_id = :category_id)
          {search_condition}
          AND (:min_price IS NULL OR p.price_per_unit >= :min_price)
          AND (:max_price IS NULL OR p.price_per_unit <= :max_price)
          AND (:is_organic IS NULL OR p.is_organic = :is_organic)
          -- Bounding Box optimization: if no customer location or product has no location, skip distance check
          AND (
            (:lat = 0.0) OR (p.latitude IS NULL) OR (p.longitude IS NULL) OR (
              p.latitude BETWEEN :lat - (:radius_km / 111.0) AND :lat + (:radius_km / 111.0)
              AND p.longitude BETWEEN :lng - (:radius_km / (111.0 * COS(RADIANS(:lat)))) AND :lng + (:radius_km / (111.0 * COS(RADIANS(:lat))))
              AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= p.delivery_radius_km
            )
          )
        GROUP BY p.id
    )
    SELECT * FROM base
    WHERE distance_km <= :radius_km OR :lat = 0.0 OR distance_km IS NULL
    """
    
    order_clause = ""
    if sort_by == "price_asc": order_clause = "ORDER BY price_per_unit ASC"
    elif sort_by == "price_desc": order_clause = "ORDER BY price_per_unit DESC"
    elif sort_by == "distance": order_clause = "ORDER BY distance_km ASC"
    elif sort_by == "rating": order_clause = "ORDER BY avg_rating DESC"
    else: order_clause = "ORDER BY created_at DESC"
    
    sql_count = f"SELECT COUNT(*) FROM ({sql_base})"
    sql_data = f"{sql_base} {order_clause} LIMIT :limit OFFSET :offset"
    
    params = {
        "lat": _lat, "lng": _lng, "radius_km": radius_km if lat else 999999,
        "category_id": category_id,
        "search": search, "search_like": f"%{search}%" if search else None,
        "min_price": min_price, "max_price": max_price,
        "is_organic": 1 if is_organic else (0 if is_organic is False else None),
        "limit": page_size, "offset": (page - 1) * page_size
    }
    
    # Count total
    count_res = await db.execute(text(sql_count), params)
    total = count_res.scalar_one()
    
    # Fetch data
    res = await db.execute(text(sql_data), params)
    rows = res.all()
    
    items = []
    for row in rows:
        d = dict(row._mapping)
        items.append({
            "id": d["id"],
            "name": d["name"],
            "description": d["description"],
            "image_url": d["image_url"],
            "is_organic": bool(d["is_organic"]),
            "quantity": d["quantity"],
            "unit": d["unit"],
            "price_per_unit": d["price_per_unit"],
            "stock_available": d["stock_available"],
            "harvest_date": d["harvest_date"],
            "expiry_date": d["expiry_date"],
            "delivery_radius_km": d["delivery_radius_km"],
            "is_active": bool(d["is_active"]),
            "is_approved": bool(d["is_approved"]),
            "distance_km": d["distance_km"],
            "avg_rating": d["avg_rating"],
            "review_count": d["review_count"],
            "created_at": d["created_at"],
            "category": {
                "id": d["category_id"],
                "name": d["category_name"],
                "icon": d["category_icon"],
                "slug": d["category_slug"],
                "product_count": 0
            },
            "farmer": {
                "id": d["farmer_id"],
                "name": d["farmer_name"],
                "village": d["farm_village"],
                "district": d["district"],
                "profile_image": d["farmer_profile_image"],
                "avg_rating": d["farmer_rating"]
            }
        })
        
    result = {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }
    
    await cache_set(cache_key, json.dumps(result), ttl=300)
    return result

@router.get("/categories", response_model=List[CategoryResponse])
async def list_categories(db: AsyncSession = Depends(get_db)):
    cached_data = await cache_get("categories")
    if cached_data: return json.loads(cached_data)
    
    stmt = select(Category)
    res = await db.execute(stmt)
    result = res.scalars().all()
    # Pydantic serialization via JSON dumps isn't perfect for raw objects, 
    # but we can return raw dicts for cache
    cat_dicts = [{"id": str(c.id), "name": c.name, "icon": c.icon, "slug": c.slug} for c in result]
    await cache_set("categories", json.dumps(cat_dicts), ttl=3600)
    return result

from app.services.geo_service import get_recommendations as compute_recommendations

@router.get("/recommendations")
async def get_recommendations(
    lat: float = 0.0,
    lng: float = 0.0,
    customer_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    return await compute_recommendations(db, lat, lng, customer_id)

@router.get("/featured")
async def get_featured(
    lat: float = 0.0,
    lng: float = 0.0,
    db: AsyncSession = Depends(get_db)
):
    # Products harvested in last 3 days
    return await _fetch_featured(db, lat, lng, order_by="p.created_at DESC")

async def _fetch_featured(db: AsyncSession, lat: float, lng: float, order_by: str):
    sql = f"""
        SELECT 
            p.id, p.name, p.description, p.image_url, p.is_organic, p.quantity, p.unit, 
            p.price_per_unit, p.stock_available, p.harvest_date, p.expiry_date, 
            p.delivery_radius_km, p.is_active, p.is_approved, p.created_at,
            p.category_id, p.farmer_id,
            f.name as farmer_name, f.village as farm_village, f.district as district, f.profile_image as farmer_profile_image, NULL as farmer_rating,
            c.name as category_name, c.icon as category_icon, c.slug as category_slug,
            haversine_km(p.latitude, p.longitude, :lat, :lng) as distance_km,
            COALESCE(AVG(r.rating), 0) as avg_rating,
            COUNT(r.id) as review_count
        FROM products p
        JOIN farmers f ON f.id = p.farmer_id
        JOIN categories c ON c.id = p.category_id
        LEFT JOIN reviews r ON r.product_id = p.id
        WHERE p.is_active = 1 AND p.is_approved = 1 AND f.is_approved = 1
        GROUP BY p.id
        ORDER BY {order_by} LIMIT 10
    """
    res = await db.execute(text(sql), {"lat": lat, "lng": lng})
    items = []
    for row in res.all():
        d = dict(row._mapping)
        items.append({
            "id": d["id"], "name": d["name"], "description": d["description"],
            "image_url": d["image_url"], "is_organic": bool(d["is_organic"]),
            "quantity": d["quantity"], "unit": d["unit"], "price_per_unit": d["price_per_unit"],
            "stock_available": d["stock_available"], "harvest_date": d["harvest_date"],
            "expiry_date": d["expiry_date"], "delivery_radius_km": d["delivery_radius_km"],
            "is_active": bool(d["is_active"]), "is_approved": bool(d["is_approved"]),
            "distance_km": d["distance_km"], "avg_rating": d["avg_rating"],
            "review_count": d["review_count"], "created_at": d["created_at"],
            "category": {"id": d["category_id"], "name": d["category_name"], "icon": d["category_icon"], "slug": d["category_slug"]},
            "farmer": {"id": d["farmer_id"], "name": d["farmer_name"], "village": d["farm_village"], "district": d["district"], "profile_image": d["farmer_profile_image"], "avg_rating": d["farmer_rating"]}
        })
    return items

@router.get("/autocomplete")
async def autocomplete(q: str = "", lat: float = 0.0, lng: float = 0.0, db: AsyncSession = Depends(get_db)):
    if len(q) < 2:
        return []
    
    # SQLite LIKE fallback since FTS5 requires virtual tables which we don't have
    sql = """
        SELECT DISTINCT p.name, c.name as category
        FROM products p 
        JOIN categories c ON c.id = p.category_id
        WHERE (p.name LIKE :q OR p.description LIKE :q)
          AND p.is_active = 1 AND p.is_approved = 1
        LIMIT 5
    """
    res = await db.execute(text(sql), {"q": f"%{q}%"})
    return [{"name": r[0], "category": r[1]} for r in res.all()]

@router.get("/{product_id}")
async def get_product(
    product_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    sql = """
        SELECT 
            p.id, p.name, p.description, p.image_url, p.is_organic, p.quantity, p.unit, 
            p.price_per_unit, p.stock_available, p.harvest_date, p.expiry_date, 
            p.delivery_radius_km, p.is_active, p.is_approved, p.created_at,
            p.category_id, p.farmer_id,
            f.name as farmer_name, f.village as farm_village, f.district as district, f.profile_image as farmer_profile_image, NULL as farmer_rating,
            c.name as category_name, c.icon as category_icon, c.slug as category_slug,
            0.0 as distance_km,
            COALESCE(AVG(r.rating), 0) as avg_rating,
            COUNT(r.id) as review_count
        FROM products p
        JOIN farmers f ON f.id = p.farmer_id
        JOIN categories c ON c.id = p.category_id
        LEFT JOIN reviews r ON r.product_id = p.id
        WHERE p.id = :id
        GROUP BY p.id
    """
    res = await db.execute(text(sql), {"id": str(product_id).replace("-", "")})
    row = res.first()
    if not row:
        # Fallback to with dashes in case older products used them
        res = await db.execute(text(sql), {"id": str(product_id)})
        row = res.first()
        if not row:
            raise HTTPException(404, "Product not found")
        
    d = dict(row._mapping)
    return {
        "id": d["id"], "name": d["name"], "description": d["description"],
        "image_url": d["image_url"], "is_organic": bool(d["is_organic"]),
        "quantity": d["quantity"], "unit": d["unit"], "price_per_unit": d["price_per_unit"],
        "stock_available": d["stock_available"], "harvest_date": d["harvest_date"],
        "expiry_date": d["expiry_date"], "delivery_radius_km": d["delivery_radius_km"],
        "is_active": bool(d["is_active"]), "is_approved": bool(d["is_approved"]),
        "distance_km": d["distance_km"], "avg_rating": d["avg_rating"],
        "review_count": d["review_count"], "created_at": d["created_at"],
        "category": {"id": d["category_id"], "name": d["category_name"], "icon": d["category_icon"], "slug": d["category_slug"]},
        "farmer": {"id": d["farmer_id"], "name": d["farmer_name"], "village": d["farm_village"], "district": d["district"], "profile_image": d["farmer_profile_image"], "avg_rating": d["farmer_rating"]}
    }
