from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from typing import Optional, List

async def fetch_products_by_ids(db: AsyncSession, product_ids: List[str], lat: float, lng: float):
    if not product_ids:
        return []
        
    placeholders = ", ".join([f"'{pid}'" for pid in product_ids])
    sql = f"""
        SELECT 
            p.id, p.name, p.description, p.image_url, p.is_organic, p.quantity, p.unit, 
            p.price_per_unit, p.stock_available, p.harvest_date, p.expiry_date, 
            p.delivery_radius_km, p.is_active, p.is_approved, p.created_at,
            p.category_id, p.farmer_id,
            f.name as farmer_name, f.village as farm_village, f.district as district, f.profile_image as farmer_profile_image, f.avg_rating as farmer_rating,
            c.name as category_name, c.icon as category_icon, c.slug as category_slug,
            haversine_km(p.latitude, p.longitude, :lat, :lng) as distance_km,
            COALESCE(AVG(r.rating), 0) as avg_rating,
            COUNT(r.id) as review_count
        FROM products p
        JOIN farmers f ON f.id = p.farmer_id
        JOIN categories c ON c.id = p.category_id
        LEFT JOIN reviews r ON r.product_id = p.id
        WHERE p.id IN ({placeholders})
        GROUP BY p.id
    """
    res = await db.execute(text(sql), {"lat": lat, "lng": lng})
    
    # Sort results to match input order
    results_dict = {}
    for row in res.all():
        d = dict(row._mapping)
        results_dict[str(d["id"])] = {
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
        
    return [results_dict[pid] for pid in product_ids if pid in results_dict]

async def get_recommendations(db: AsyncSession, lat: float, lng: float, customer_id: Optional[str] = None, limit: int = 12):
    # Signal 1: Popular nearby products (weight 0.40)
    popular_query = """
        SELECT p.id, COUNT(oi.id) as order_count
        FROM products p
        JOIN order_items oi ON oi.product_id = p.id
        JOIN orders o ON o.id = oi.order_id
        WHERE o.created_at >= date('now', '-30 day')
          AND o.payment_status = 'success'
          AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= 20
        GROUP BY p.id
    """
    pop_res = await db.execute(text(popular_query), {"lat": lat, "lng": lng})
    popular_results = pop_res.all()
    
    # Signal 2: Previously ordered farmers' products (weight 0.30)
    farmer_results = []
    if customer_id:
        farmer_query = """
            SELECT DISTINCT p.id
            FROM products p
            WHERE p.farmer_id IN (
                SELECT DISTINCT oi.farmer_id FROM order_items oi
                JOIN orders o ON o.id = oi.order_id
                WHERE o.customer_id = :customer_id AND o.payment_status = 'success'
            )
            AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= 20
        """
        farm_res = await db.execute(text(farmer_query), {"lat": lat, "lng": lng, "customer_id": customer_id})
        farmer_results = [r[0] for r in farm_res.all()]
        
    # Signal 3: Fresh products (weight 0.20)
    fresh_query = """
        SELECT p.id FROM products p
        WHERE p.harvest_date >= date('now', '-3 day')
          AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= 20
    """
    fresh_res = await db.execute(text(fresh_query), {"lat": lat, "lng": lng})
    fresh_results = [r[0] for r in fresh_res.all()]
    
    # Signal 4: Category preference (weight 0.10)
    category_results = []
    if customer_id:
        category_query = """
            SELECT p.id FROM products p
            WHERE p.category_id IN (
                SELECT p2.category_id FROM order_items oi
                JOIN products p2 ON p2.id = oi.product_id
                JOIN orders o ON o.id = oi.order_id
                WHERE o.customer_id = :customer_id
                GROUP BY p2.category_id ORDER BY COUNT(*) DESC LIMIT 2
            )
            AND haversine_km(p.latitude, p.longitude, :lat, :lng) <= 20
        """
        cat_res = await db.execute(text(category_query), {"lat": lat, "lng": lng, "customer_id": customer_id})
        category_results = [r[0] for r in cat_res.all()]
        
    # Combine scores
    scores = {}
    for r in popular_results:
        pid = str(r[0])
        count = r[1]
        scores[pid] = scores.get(pid, 0) + 0.40 * min(count/10.0, 1.0)
    for r in farmer_results:
        pid = str(r)
        scores[pid] = scores.get(pid, 0) + 0.30
    for r in fresh_results:
        pid = str(r)
        scores[pid] = scores.get(pid, 0) + 0.20
    for r in category_results:
        pid = str(r)
        scores[pid] = scores.get(pid, 0) + 0.10
        
    if not scores:
        return []
        
    top_ids = sorted(scores, key=scores.get, reverse=True)[:limit]
    return await fetch_products_by_ids(db, top_ids, lat, lng)
