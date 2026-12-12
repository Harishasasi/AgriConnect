"""
Comprehensive seed script: approves farmers, fixes product lat/lng,
creates demo farmer+customer accounts with real products.
"""
import asyncio
import sys
import os
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.database import AsyncSessionLocal
from app.utils.security import get_password_hash


# Demo data for Pune, Maharashtra region
DEMO_FARMERS = [
    {
        "name": "Ramesh Patil",
        "mobile": "9876501111",
        "email": "ramesh.patil@demo.com",
        "password": "password123",
        "farm_name": "Patil Organic Farm",
        "farm_address": "Plot 12, Khed Road",
        "village": "Khed",
        "district": "Pune",
        "state": "Maharashtra",
        "pincode": "410501",
        "latitude": 18.6600,
        "longitude": 73.9200,
    },
    {
        "name": "Sunita Desai",
        "mobile": "9876502222",
        "email": "sunita.desai@demo.com",
        "password": "password123",
        "farm_name": "Desai Fresh Farms",
        "farm_address": "Survey No. 45, Mulshi",
        "village": "Mulshi",
        "district": "Pune",
        "state": "Maharashtra",
        "pincode": "412115",
        "latitude": 18.5400,
        "longitude": 73.5300,
    },
    {
        "name": "Balaji Mane",
        "mobile": "9876503333",
        "email": "balaji.mane@demo.com",
        "password": "password123",
        "farm_name": "Mane Agro Estate",
        "farm_address": "Near Pune-Nashik Highway",
        "village": "Shirur",
        "district": "Pune",
        "state": "Maharashtra",
        "pincode": "412210",
        "latitude": 18.8200,
        "longitude": 74.3700,
    },
]

DEMO_PRODUCTS = [
    # Ramesh Patil's products (farmer index 0)
    {
        "farmer_idx": 0,
        "category_slug": "vegetables",
        "name": "Fresh Tomatoes",
        "description": "Sun-ripened organic tomatoes straight from the farm. Perfect for cooking and salads.",
        "is_organic": True,
        "quantity": 500,
        "unit": "kg",
        "price_per_unit": 35,
        "stock_available": 200,
        "delivery_radius_km": 50,
    },
    {
        "farmer_idx": 0,
        "category_slug": "vegetables",
        "name": "Fresh Spinach",
        "description": "Tender spinach leaves, picked daily. Rich in iron and vitamins.",
        "is_organic": True,
        "quantity": 100,
        "unit": "kg",
        "price_per_unit": 28,
        "stock_available": 80,
        "delivery_radius_km": 50,
    },
    {
        "farmer_idx": 0,
        "category_slug": "vegetables",
        "name": "Green Chillies",
        "description": "Fresh hot green chillies from organic farm.",
        "is_organic": False,
        "quantity": 50,
        "unit": "kg",
        "price_per_unit": 60,
        "stock_available": 30,
        "delivery_radius_km": 50,
    },
    # Sunita Desai's products (farmer index 1)
    {
        "farmer_idx": 1,
        "category_slug": "fruits",
        "name": "Alphonso Mangoes",
        "description": "Premium Alphonso mangoes from Ratnagiri. Sweet, juicy and aromatic.",
        "is_organic": True,
        "quantity": 200,
        "unit": "kg",
        "price_per_unit": 350,
        "stock_available": 100,
        "delivery_radius_km": 60,
    },
    {
        "farmer_idx": 1,
        "category_slug": "fruits",
        "name": "Fresh Papaya",
        "description": "Ripe papayas, rich in vitamins. Great for digestion.",
        "is_organic": False,
        "quantity": 150,
        "unit": "kg",
        "price_per_unit": 45,
        "stock_available": 80,
        "delivery_radius_km": 60,
    },
    {
        "farmer_idx": 1,
        "category_slug": "vegetables",
        "name": "Brinjal (Eggplant)",
        "description": "Fresh purple brinjals, great for bharli vangi and curries.",
        "is_organic": True,
        "quantity": 100,
        "unit": "kg",
        "price_per_unit": 40,
        "stock_available": 60,
        "delivery_radius_km": 60,
    },
    # Balaji Mane's products (farmer index 2)
    {
        "farmer_idx": 2,
        "category_slug": "grains",
        "name": "Organic Ragi (Finger Millet)",
        "description": "Freshly harvested ragi from drought-resistant crops. Gluten-free superfood.",
        "is_organic": True,
        "quantity": 1000,
        "unit": "kg",
        "price_per_unit": 55,
        "stock_available": 500,
        "delivery_radius_km": 80,
    },
    {
        "farmer_idx": 2,
        "category_slug": "grains",
        "name": "Jowar (Sorghum)",
        "description": "Traditional jowar grain, perfect for bhakri and porridge.",
        "is_organic": False,
        "quantity": 800,
        "unit": "kg",
        "price_per_unit": 40,
        "stock_available": 400,
        "delivery_radius_km": 80,
    },
    {
        "farmer_idx": 2,
        "category_slug": "vegetables",
        "name": "Onions",
        "description": "Fresh red onions from Pune farms. Sweet and mild.",
        "is_organic": False,
        "quantity": 2000,
        "unit": "kg",
        "price_per_unit": 25,
        "stock_available": 1000,
        "delivery_radius_km": 100,
    },
]

DEMO_CUSTOMERS = [
    {
        "name": "Priya Sharma",
        "phone": "9876601111",
        "email": "priya.sharma@demo.com",
        "password": "password123",
    },
    {
        "name": "Arjun Kumar",
        "phone": "9876602222",
        "email": "arjun.kumar@demo.com",
        "password": "password123",
    },
]


async def run_seed():
    async with AsyncSessionLocal() as db:
        print("\n=== STEP 1: Approve all existing farmers ===")
        await db.execute(text("UPDATE farmers SET is_approved=1, is_active=1"))

        print("\n=== STEP 2: Approve all existing products & fix lat/lng ===")
        # Fix existing products that have NULL lat/lng - set them to Pune coordinates
        await db.execute(text(
            "UPDATE products SET is_approved=1, is_active=1, "
            "latitude=18.5204, longitude=73.8567 "
            "WHERE latitude IS NULL OR longitude IS NULL"
        ))

        print("\n=== STEP 3: Get category IDs ===")
        cats_res = await db.execute(text("SELECT id, slug FROM categories"))
        categories = {row.slug: row.id for row in cats_res.all()}
        print(f"  Categories: {categories}")

        if not categories:
            print("  ERROR: No categories found! Run `python seed.py` first.")
            return

        print("\n=== STEP 4: Create demo farmer accounts ===")
        farmer_ids = []
        for farmer_data in DEMO_FARMERS:
            # Check if already exists
            exists = await db.execute(
                text("SELECT id FROM farmers WHERE mobile=:m"), {"m": farmer_data["mobile"]}
            )
            row = exists.first()
            if row:
                farmer_ids.append(str(row.id))
                print(f"  Farmer {farmer_data['name']} already exists, skipping.")
                continue

            fid = str(uuid.uuid4()).replace("-", "")
            await db.execute(text("""
                INSERT INTO farmers (
                    id, name, mobile, email, password_hash,
                    farm_name, farm_address, village, district, state, pincode,
                    latitude, longitude,
                    is_approved, is_active
                ) VALUES (
                    :id, :name, :mobile, :email, :ph,
                    :farm_name, :farm_addr, :village, :district, :state, :pincode,
                    :lat, :lng,
                    1, 1
                )
            """), {
                "id": fid,
                "name": farmer_data["name"],
                "mobile": farmer_data["mobile"],
                "email": farmer_data["email"],
                "ph": get_password_hash(farmer_data["password"]),
                "farm_name": farmer_data["farm_name"],
                "farm_addr": farmer_data["farm_address"],
                "village": farmer_data["village"],
                "district": farmer_data["district"],
                "state": farmer_data["state"],
                "pincode": farmer_data["pincode"],
                "lat": farmer_data["latitude"],
                "lng": farmer_data["longitude"],
            })
            farmer_ids.append(fid)
            print(f"  Created farmer: {farmer_data['name']} (mobile: {farmer_data['mobile']})")

        print("\n=== STEP 5: Create demo products ===")
        for product_data in DEMO_PRODUCTS:
            farmer_id = farmer_ids[product_data["farmer_idx"]]
            cat_id = categories.get(product_data["category_slug"])
            if not cat_id:
                print(f"  Skipping product '{product_data['name']}' - category not found")
                continue

            # Check if exists
            exists = await db.execute(
                text("SELECT id FROM products WHERE name=:n AND farmer_id=:f"),
                {"n": product_data["name"], "f": farmer_id}
            )
            if exists.first():
                print(f"  Product '{product_data['name']}' already exists, skipping.")
                continue

            # Get farmer lat/lng for product location
            farmer_res = await db.execute(
                text("SELECT latitude, longitude FROM farmers WHERE id=:id"),
                {"id": farmer_id}
            )
            farmer_row = farmer_res.first()
            plat = farmer_row.latitude if farmer_row else 18.5204
            plng = farmer_row.longitude if farmer_row else 73.8567

            pid = str(uuid.uuid4()).replace("-", "")
            await db.execute(text("""
                INSERT INTO products (
                    id, farmer_id, category_id, name, description,
                    is_organic, quantity, unit, price_per_unit, stock_available,
                    delivery_radius_km, latitude, longitude,
                    is_active, is_approved
                ) VALUES (
                    :id, :fid, :cid, :name, :desc,
                    :organic, :qty, :unit, :price, :stock,
                    :radius, :lat, :lng,
                    1, 1
                )
            """), {
                "id": pid,
                "fid": farmer_id,
                "cid": cat_id,
                "name": product_data["name"],
                "desc": product_data["description"],
                "organic": 1 if product_data["is_organic"] else 0,
                "qty": product_data["quantity"],
                "unit": product_data["unit"],
                "price": product_data["price_per_unit"],
                "stock": product_data["stock_available"],
                "radius": product_data["delivery_radius_km"],
                "lat": plat,
                "lng": plng,
            })
            print(f"  Created product: {product_data['name']} by farmer[{product_data['farmer_idx']}]")

        print("\n=== STEP 6: Create demo customer accounts ===")
        for cust in DEMO_CUSTOMERS:
            exists = await db.execute(
                text("SELECT id FROM customers WHERE phone=:p"), {"p": cust["phone"]}
            )
            if exists.first():
                print(f"  Customer {cust['name']} already exists, skipping.")
                continue

            cid = str(uuid.uuid4()).replace("-", "")
            await db.execute(text("""
                INSERT INTO customers (id, name, phone, email, password_hash, is_active)
                VALUES (:id, :name, :phone, :email, :ph, 1)
            """), {
                "id": cid,
                "name": cust["name"],
                "phone": cust["phone"],
                "email": cust["email"],
                "ph": get_password_hash(cust["password"]),
            })
            print(f"  Created customer: {cust['name']} (phone: {cust['phone']}, password: {cust['password']})")

        await db.commit()
        print("\n=== SEEDING COMPLETE ===")
        print("\nDemo Accounts Created:")
        print("\n--- FARMERS (login with mobile + password) ---")
        for f in DEMO_FARMERS:
            print(f"  {f['name']} | Mobile: {f['mobile']} | Password: {f['password']}")
        print("\n--- CUSTOMERS (login with email OR phone + password) ---")
        for c in DEMO_CUSTOMERS:
            print(f"  {c['name']} | Phone: {c['phone']} | Email: {c['email']} | Password: {c['password']}")


if __name__ == "__main__":
    asyncio.run(run_seed())
