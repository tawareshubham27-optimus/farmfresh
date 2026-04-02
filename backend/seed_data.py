import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone, timedelta
import uuid
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

async def seed_data():
    print("Starting database seeding...")
    
    # Create admin user
    admin_user_id = f"user_{uuid.uuid4().hex[:12]}"
    admin_user = {
        "user_id": admin_user_id,
        "email": "admin@farmfresh.com",
        "name": "Admin User",
        "role": "admin",
        "created_at": datetime.now(timezone.utc)
    }
    
    # Check if admin exists
    existing_admin = await db.users.find_one({"email": "admin@farmfresh.com"})
    if not existing_admin:
        await db.users.insert_one(admin_user)
        print(f"✅ Created admin user: admin@farmfresh.com")
        
        # Create admin session for testing
        admin_session_token = "admin_test_session_token_12345"
        await db.user_sessions.insert_one({
            "user_id": admin_user_id,
            "session_token": admin_session_token,
            "expires_at": datetime.now(timezone.utc) + timedelta(days=365),
            "created_at": datetime.now(timezone.utc)
        })
        print(f"✅ Created admin session token: {admin_session_token}")
    else:
        admin_user_id = existing_admin["user_id"]
        print("ℹ️  Admin user already exists")
    
    # Create subscription plans
    plans = [
        {
            "plan_id": f"plan_{uuid.uuid4().hex[:12]}",
            "name": "Basic Farm Box",
            "description": "Perfect for small families - fresh vegetables weekly",
            "price": 499,
            "frequency": "weekly",
            "items_included": ["5kg Mixed Vegetables", "2kg Seasonal Fruits", "1 bunch Leafy Greens"],
            "active": True
        },
        {
            "plan_id": f"plan_{uuid.uuid4().hex[:12]}",
            "name": "Premium Farm Box",
            "description": "Complete nutrition for your family",
            "price": 799,
            "frequency": "weekly",
            "items_included": [
                "8kg Mixed Vegetables",
                "3kg Seasonal Fruits",
                "2 bunch Leafy Greens",
                "500g Fresh Herbs"
            ],
            "active": True
        },
        {
            "plan_id": f"plan_{uuid.uuid4().hex[:12]}",
            "name": "Family Farm Box",
            "description": "Best value for large families",
            "price": 1199,
            "frequency": "weekly",
            "items_included": [
                "12kg Mixed Vegetables",
                "5kg Seasonal Fruits",
                "3 bunch Leafy Greens",
                "1kg Fresh Herbs",
                "2kg Root Vegetables"
            ],
            "active": True
        }
    ]
    
    # Clear existing plans
    await db.subscription_plans.delete_many({})
    await db.subscription_plans.insert_many(plans)
    print(f"✅ Created {len(plans)} subscription plans")
    
    # Create products with real images
    products = [
        # Vegetables with images
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Fresh Tomatoes", "category": "vegetable", "unit": "kg", "price": 40, "image": "https://images.unsplash.com/photo-1592924802543-809bfeee53fb?w=400", "in_season": True, "stock": 100, "description": "Juicy red tomatoes, freshly harvested"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Organic Potatoes", "category": "vegetable", "unit": "kg", "price": 30, "image": "https://images.unsplash.com/photo-1579113800032-c38bd7635818?w=400", "in_season": True, "stock": 150, "description": "Farm-fresh organic potatoes"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Fresh Onions", "category": "vegetable", "unit": "kg", "price": 35, "image": "https://images.unsplash.com/photo-1609126986933-e3c84f19d49c?w=400", "in_season": True, "stock": 120, "description": "Crisp and fresh onions"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Carrots", "category": "vegetable", "unit": "kg", "price": 45, "image": "https://images.pexels.com/photos/5792479/pexels-photo-5792479.jpeg?w=400", "in_season": True, "stock": 80, "description": "Sweet orange carrots"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Fresh Spinach", "category": "vegetable", "unit": "bunch", "price": 25, "image": "https://images.unsplash.com/photo-1579113800032-c38bd7635818?w=400", "in_season": True, "stock": 60, "description": "Leafy green spinach"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Cauliflower", "category": "vegetable", "unit": "pc", "price": 50, "image": "https://images.unsplash.com/photo-1592924802543-809bfeee53fb?w=400", "in_season": True, "stock": 40, "description": "Fresh white cauliflower"},
        
        # Fruits with images
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Fresh Apples", "category": "fruit", "unit": "kg", "price": 120, "image": "https://images.unsplash.com/photo-1592558480962-903b06077406?w=400", "in_season": True, "stock": 70, "description": "Crisp sweet apples"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Ripe Bananas", "category": "fruit", "unit": "dozen", "price": 60, "image": "https://images.unsplash.com/photo-1610832958506-aa56368176cf?w=400", "in_season": True, "stock": 100, "description": "Fresh ripe bananas"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Juicy Oranges", "category": "fruit", "unit": "kg", "price": 80, "image": "https://images.unsplash.com/photo-1498579397066-22750a3cb424?w=400", "in_season": True, "stock": 90, "description": "Sweet juicy oranges"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Mixed Berries", "category": "fruit", "unit": "pack", "price": 150, "image": "https://images.pexels.com/photos/5864750/pexels-photo-5864750.jpeg?w=400", "in_season": True, "stock": 40, "description": "Fresh mixed berries"},
        
        # Add-ons with images
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Farm Fresh Eggs", "category": "addon", "unit": "dozen", "price": 90, "image": "https://images.unsplash.com/photo-1581259987148-bfedae0a55bc?w=400", "in_season": True, "stock": 50, "description": "Free-range farm eggs"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "A2 Cow Milk", "category": "addon", "unit": "liter", "price": 70, "image": "https://images.unsplash.com/photo-1675850412834-48d406410728?w=400", "in_season": True, "stock": 30, "description": "Pure A2 cow milk"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Organic Honey", "category": "addon", "unit": "500g", "price": 350, "image": "https://images.unsplash.com/photo-1646834107441-507129033287?w=400", "in_season": True, "stock": 20, "description": "Pure organic honey"},
        {"product_id": f"prod_{uuid.uuid4().hex[:12]}", "name": "Fresh Flowers", "category": "addon", "unit": "bunch", "price": 100, "image": "https://images.pexels.com/photos/8964258/pexels-photo-8964258.jpeg?w=400", "in_season": True, "stock": 25, "description": "Beautiful fresh flowers"},
    ]
    
    # Clear existing products
    await db.products.delete_many({})
    await db.products.insert_many(products)
    print(f"✅ Created {len(products)} products")
    
    # Create farmers
    farmers = [
        {
            "farmer_id": f"farmer_{uuid.uuid4().hex[:12]}",
            "name": "Ramesh Patil",
            "email": "ramesh@farmfresh.com",
            "phone": "+919876543210",
            "farm_name": "Green Valley Farm",
            "farm_location": "Pune, Maharashtra",
            "farming_practices": "100% Organic, Chemical-free farming using traditional methods",
            "products": ["Tomatoes", "Potatoes", "Onions"],
            "active": True
        },
        {
            "farmer_id": f"farmer_{uuid.uuid4().hex[:12]}",
            "name": "Sunita Deshmukh",
            "email": "sunita@farmfresh.com",
            "phone": "+919876543211",
            "farm_name": "Organic Harvest",
            "farm_location": "Pune, Maharashtra",
            "farming_practices": "Certified organic farming, uses natural fertilizers and pest control",
            "products": ["Spinach", "Cauliflower", "Carrots"],
            "active": True
        },
        {
            "farmer_id": f"farmer_{uuid.uuid4().hex[:12]}",
            "name": "Vijay Jadhav",
            "email": "vijay@farmfresh.com",
            "phone": "+919876543212",
            "farm_name": "Fresh Fruits Farm",
            "farm_location": "Pune, Maharashtra",
            "farming_practices": "Sustainable fruit cultivation with minimal chemical use",
            "products": ["Apples", "Oranges", "Bananas"],
            "active": True
        }
    ]
    
    # Clear existing farmers
    await db.farmers.delete_many({})
    await db.farmers.insert_many(farmers)
    print(f"✅ Created {len(farmers)} farmers")
    
    # Create a weekly harvest
    harvest_products = [
        {"product_id": products[0]["product_id"], "name": "Tomatoes", "quantity": 50, "farm_name": "Green Valley Farm"},
        {"product_id": products[1]["product_id"], "name": "Potatoes", "quantity": 75, "farm_name": "Green Valley Farm"},
        {"product_id": products[4]["product_id"], "name": "Spinach", "quantity": 30, "farm_name": "Organic Harvest"},
        {"product_id": products[5]["product_id"], "name": "Cauliflower", "quantity": 20, "farm_name": "Organic Harvest"},
        {"product_id": products[6]["product_id"], "name": "Apples", "quantity": 35, "farm_name": "Fresh Fruits Farm"},
        {"product_id": products[7]["product_id"], "name": "Bananas", "quantity": 50, "farm_name": "Fresh Fruits Farm"},
    ]
    
    weekly_harvest = {
        "harvest_id": f"harvest_{uuid.uuid4().hex[:12]}",
        "week_start": datetime.now(timezone.utc) - timedelta(days=datetime.now(timezone.utc).weekday()),
        "week_end": datetime.now(timezone.utc) + timedelta(days=7 - datetime.now(timezone.utc).weekday()),
        "products": harvest_products,
        "status": "harvesting",
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.weekly_harvests.insert_one(weekly_harvest)
    print(f"✅ Created weekly harvest with {len(harvest_products)} products")
    
    print("\n" + "="*50)
    print("Database seeding completed successfully!")
    print("="*50)
    print(f"\nAdmin credentials:")
    print(f"Email: admin@farmfresh.com")
    print(f"Session Token: admin_test_session_token_12345")
    print(f"\nUse this token for testing admin APIs")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(seed_data())
    client.close()
