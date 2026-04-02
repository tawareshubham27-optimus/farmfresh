from fastapi import FastAPI, APIRouter, HTTPException, Depends, Cookie, Response, Header
from fastapi.security import HTTPBearer
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import requests
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")
security = HTTPBearer(auto_error=False)

# ============= MODELS =============
class User(BaseModel):
    user_id: str
    email: str
    name: str
    picture: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    delivery_zone: Optional[str] = None
    preferences: Optional[dict] = {}
    role: str = "customer"  # customer, farmer, admin
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SubscriptionPlan(BaseModel):
    plan_id: str
    name: str
    description: str
    price: float
    frequency: str  # weekly, monthly
    items_included: List[str]
    active: bool = True

class Product(BaseModel):
    product_id: str
    name: str
    category: str  # vegetable, fruit, addon
    unit: str
    price: float
    image: Optional[str] = None
    in_season: bool = True
    stock: int = 0

class WeeklyHarvest(BaseModel):
    harvest_id: str
    week_start: datetime
    week_end: datetime
    products: List[dict]  # {product_id, quantity, farm_name}
    status: str = "planning"  # planning, harvesting, packed, delivered
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Subscription(BaseModel):
    subscription_id: str
    user_id: str
    plan_id: str
    status: str = "active"  # active, paused, cancelled
    start_date: datetime
    next_delivery: Optional[datetime] = None
    payment_status: str = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Order(BaseModel):
    order_id: str
    user_id: str
    subscription_id: Optional[str] = None
    items: List[dict]  # {product_id, name, quantity, price, unit}
    addons: List[dict] = []
    total_amount: float
    delivery_date: datetime
    delivery_address: Optional[str] = None
    phone: Optional[str] = None
    payment_method: Optional[str] = None
    delivery_status: str = "pending"  # pending, harvesting, packed, out_for_delivery, delivered
    payment_status: str = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Farmer(BaseModel):
    farmer_id: str
    name: str
    email: str
    phone: str
    farm_name: str
    farm_location: str
    farming_practices: str
    products: List[str] = []
    image: Optional[str] = None
    active: bool = True

class OTPSendRequest(BaseModel):
    phone: str

class OTPVerifyRequest(BaseModel):
    phone: str
    otp: str

# ============= AUTHENTICATION =============
async def get_current_user(authorization: Optional[str] = Header(None), session_token: Optional[str] = Cookie(None)) -> dict:
    """Validate session and return user data"""
    token = session_token or (authorization.split(' ')[1] if authorization and ' ' in authorization else None)
    
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Check session in database
    session_doc = await db.user_sessions.find_one({"session_token": token}, {"_id": 0})
    if not session_doc:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    # Check expiry
    expires_at = session_doc["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired")
    
    # Get user
    user_doc = await db.users.find_one({"user_id": session_doc["user_id"]}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user_doc

async def get_admin_user(current_user: dict = Depends(get_current_user)) -> dict:
    """Check if user is admin"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# ============= AUTH ROUTES =============
@api_router.post("/auth/google/session")
async def create_session(session_id: str):
    """Exchange session_id for user data and create session"""
    # Call Emergent Auth API
    try:
        response = requests.get(
            "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
            headers={"X-Session-ID": session_id}
        )
        response.raise_for_status()
        oauth_data = response.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to verify session: {str(e)}")
    
    # Check if user exists, create or update
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    existing_user = await db.users.find_one({"email": oauth_data["email"]}, {"_id": 0})
    
    if existing_user:
        user_id = existing_user["user_id"]
        # Update user data
        await db.users.update_one(
            {"user_id": user_id},
            {"$set": {
                "name": oauth_data["name"],
                "picture": oauth_data.get("picture")
            }}
        )
    else:
        # Create new user
        new_user = {
            "user_id": user_id,
            "email": oauth_data["email"],
            "name": oauth_data["name"],
            "picture": oauth_data.get("picture"),
            "role": "customer",
            "created_at": datetime.now(timezone.utc)
        }
        await db.users.insert_one(new_user)
    
    # Create session
    session_token = oauth_data["session_token"]
    await db.user_sessions.insert_one({
        "user_id": user_id,
        "session_token": session_token,
        "expires_at": datetime.now(timezone.utc) + timedelta(days=7),
        "created_at": datetime.now(timezone.utc)
    })
    
    user_data = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    return {"user": user_data, "session_token": session_token}

@api_router.post("/auth/otp/send")
async def send_otp(request: OTPSendRequest):
    """Mock OTP send - will be replaced with real SMS service"""
    phone = request.phone
    # Generate mock OTP
    otp = "123456"  # Mock OTP for testing
    
    # Store OTP in database with 5 min expiry
    await db.otp_codes.update_one(
        {"phone": phone},
        {"$set": {
            "otp": otp,
            "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5),
            "created_at": datetime.now(timezone.utc)
        }},
        upsert=True
    )
    
    return {"message": "OTP sent", "mock_otp": otp}

@api_router.post("/auth/otp/verify")
async def verify_otp(request: OTPVerifyRequest):
    """Verify OTP and create session"""
    phone = request.phone
    otp = request.otp
    
    # Check OTP
    otp_doc = await db.otp_codes.find_one({"phone": phone})
    if not otp_doc or otp_doc["otp"] != otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    # Check expiry
    expires_at = otp_doc["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="OTP expired")
    
    # Find or create user
    user_doc = await db.users.find_one({"phone": phone}, {"_id": 0})
    
    if not user_doc:
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        new_user = {
            "user_id": user_id,
            "phone": phone,
            "name": "User",
            "email": f"{phone}@farmfresh.com",
            "role": "customer",
            "created_at": datetime.now(timezone.utc)
        }
        await db.users.insert_one(new_user)
        # Fetch the user again to ensure we get clean data without _id
        user_doc = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    
    # Create session
    session_token = f"session_{uuid.uuid4().hex}"
    await db.user_sessions.insert_one({
        "user_id": user_doc["user_id"],
        "session_token": session_token,
        "expires_at": datetime.now(timezone.utc) + timedelta(days=7),
        "created_at": datetime.now(timezone.utc)
    })
    
    # Delete used OTP
    await db.otp_codes.delete_one({"phone": phone})
    
    return {"user": user_doc, "session_token": session_token}

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user"""
    return current_user

@api_router.patch("/users/profile")
async def update_profile(
    name: Optional[str] = None,
    phone: Optional[str] = None,
    address: Optional[str] = None,
    delivery_zone: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Update user profile"""
    update_data = {}
    if name:
        update_data["name"] = name
    if phone:
        update_data["phone"] = phone
    if address:
        update_data["address"] = address
    if delivery_zone:
        update_data["delivery_zone"] = delivery_zone
    
    if update_data:
        await db.users.update_one(
            {"user_id": current_user["user_id"]},
            {"$set": update_data}
        )
    
    # Return updated user
    updated_user = await db.users.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    return updated_user

@api_router.post("/auth/logout")
async def logout(session_token: Optional[str] = Cookie(None)):
    """Logout user"""
    if session_token:
        await db.user_sessions.delete_one({"session_token": session_token})
    return {"message": "Logged out"}

@api_router.get("/auth-callback")
async def auth_callback():
    """OAuth callback endpoint for mobile apps"""
    return {"message": "OAuth callback received"}

@api_router.get("/auth-callback")
async def auth_callback():
    """OAuth callback endpoint for mobile apps"""
    return {"message": "OAuth callback received"}

# ============= SUBSCRIPTION PLANS =============
@api_router.get("/subscription-plans", response_model=List[SubscriptionPlan])
async def get_subscription_plans():
    """Get all active subscription plans"""
    plans = await db.subscription_plans.find({"active": True}, {"_id": 0}).to_list(100)
    return plans

@api_router.post("/subscription-plans", response_model=SubscriptionPlan)
async def create_subscription_plan(plan: SubscriptionPlan, admin: dict = Depends(get_admin_user)):
    """Create subscription plan (admin only)"""
    await db.subscription_plans.insert_one(plan.dict())
    return plan

# ============= PRODUCTS =============
@api_router.get("/products", response_model=List[Product])
async def get_products(category: Optional[str] = None):
    """Get all products"""
    query = {}
    if category:
        query["category"] = category
    products = await db.products.find(query, {"_id": 0}).to_list(100)
    return products

@api_router.post("/products", response_model=Product)
async def create_product(product: Product, admin: dict = Depends(get_admin_user)):
    """Create product (admin only)"""
    await db.products.insert_one(product.dict())
    return product

# ============= SUBSCRIPTIONS =============
@api_router.post("/subscriptions")
async def create_subscription(plan_id: str, current_user: dict = Depends(get_current_user)):
    """Create subscription for current user"""
    subscription_id = f"sub_{uuid.uuid4().hex[:12]}"
    
    subscription = {
        "subscription_id": subscription_id,
        "user_id": current_user["user_id"],
        "plan_id": plan_id,
        "status": "active",
        "start_date": datetime.now(timezone.utc),
        "next_delivery": datetime.now(timezone.utc) + timedelta(days=7),
        "payment_status": "pending",
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.subscriptions.insert_one(subscription)
    # Fetch the subscription again to ensure clean data without _id
    created_subscription = await db.subscriptions.find_one({"subscription_id": subscription_id}, {"_id": 0})
    return created_subscription

@api_router.get("/subscriptions/my")
async def get_my_subscriptions(current_user: dict = Depends(get_current_user)):
    """Get current user's subscriptions"""
    subscriptions = await db.subscriptions.find(
        {"user_id": current_user["user_id"]},
        {"_id": 0}
    ).to_list(100)
    return subscriptions

@api_router.patch("/subscriptions/{subscription_id}/status")
async def update_subscription_status(subscription_id: str, status: str, current_user: dict = Depends(get_current_user)):
    """Update subscription status (pause, cancel, reactivate)"""
    result = await db.subscriptions.update_one(
        {"subscription_id": subscription_id, "user_id": current_user["user_id"]},
        {"$set": {"status": status}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    return {"message": "Subscription updated"}

# ============= ORDERS =============
@api_router.post("/orders")
async def create_order(items: List[dict], addons: List[dict], current_user: dict = Depends(get_current_user)):
    """Create order"""
    order_id = f"order_{uuid.uuid4().hex[:12]}"
    
    # Calculate total
    total = sum(item.get("price", 0) * item.get("quantity", 1) for item in items + addons)
    
    order = {
        "order_id": order_id,
        "user_id": current_user["user_id"],
        "items": items,
        "addons": addons,
        "total_amount": total,
        "delivery_date": datetime.now(timezone.utc) + timedelta(days=7),
        "delivery_status": "pending",
        "payment_status": "pending",
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.orders.insert_one(order)
    # Fetch the order again to ensure clean data without _id
    created_order = await db.orders.find_one({"order_id": order_id}, {"_id": 0})
    return created_order

@api_router.get("/orders/my")
async def get_my_orders(current_user: dict = Depends(get_current_user)):
    """Get current user's orders"""
    orders = await db.orders.find(
        {"user_id": current_user["user_id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(100)
    return orders

# ============= WEEKLY HARVEST =============
@api_router.get("/weekly-harvest/current")
async def get_current_harvest():
    """Get current week's harvest"""
    harvest = await db.weekly_harvests.find_one(
        {"week_start": {"$lte": datetime.now(timezone.utc)}, "week_end": {"$gte": datetime.now(timezone.utc)}},
        {"_id": 0}
    )
    return harvest or {"message": "No harvest planned for this week"}

@api_router.post("/weekly-harvest")
async def create_weekly_harvest(products: List[dict], week_start: str, admin: dict = Depends(get_admin_user)):
    """Create weekly harvest plan (admin only)"""
    harvest_id = f"harvest_{uuid.uuid4().hex[:12]}"
    week_start_dt = datetime.fromisoformat(week_start)
    
    harvest = {
        "harvest_id": harvest_id,
        "week_start": week_start_dt,
        "week_end": week_start_dt + timedelta(days=7),
        "products": products,
        "status": "planning",
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.weekly_harvests.insert_one(harvest)
    return harvest

# ============= AI DEMAND FORECASTING =============
@api_router.post("/ai/forecast-demand")
async def forecast_demand(admin: dict = Depends(get_admin_user)):
    """AI-powered demand forecasting"""
    # Get recent orders and subscriptions
    orders = await db.orders.find({}, {"_id": 0}).sort("created_at", -1).limit(100).to_list(100)
    subscriptions = await db.subscriptions.find({"status": "active"}, {"_id": 0}).to_list(1000)
    
    # Prepare data for AI
    order_summary = {}
    for order in orders:
        for item in order.get("items", []):
            product_id = item.get("product_id")
            quantity = item.get("quantity", 1)
            order_summary[product_id] = order_summary.get(product_id, 0) + quantity
    
    prompt = f"""
    Analyze the following farm produce order data and forecast demand for next week:
    
    Active Subscriptions: {len(subscriptions)}
    Recent Orders (last 100): {len(orders)}
    Product Order Summary: {order_summary}
    
    Based on this data, provide:
    1. Estimated demand for each product for next week
    2. Recommended harvest quantities
    3. Any seasonal trends or insights
    
    Format the response as JSON.
    """
    
    try:
        # Use Emergent LLM
        chat = LlmChat(
            api_key=os.getenv("EMERGENT_LLM_KEY"),
            session_id=f"forecast_{uuid.uuid4().hex[:8]}",
            system_message="You are an agricultural AI assistant specializing in demand forecasting for farm produce."
        ).with_model("openai", "gpt-5.2")
        
        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        
        return {"forecast": response, "data_analyzed": {"orders": len(orders), "subscriptions": len(subscriptions)}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Forecasting failed: {str(e)}")

# ============= ADMIN DASHBOARD =============
@api_router.get("/admin/stats")
async def get_admin_stats(admin: dict = Depends(get_admin_user)):
    """Get admin dashboard stats"""
    total_users = await db.users.count_documents({"role": "customer"})
    total_subscriptions = await db.subscriptions.count_documents({"status": "active"})
    total_orders = await db.orders.count_documents({})
    total_farmers = await db.farmers.count_documents({"active": True})
    
    # Revenue calculation - optimized query
    orders = await db.orders.find({}, {"_id": 0, "total_amount": 1}).to_list(1000)
    total_revenue = sum(order.get("total_amount", 0) for order in orders)
    
    return {
        "total_users": total_users,
        "total_subscriptions": total_subscriptions,
        "total_orders": total_orders,
        "total_farmers": total_farmers,
        "total_revenue": total_revenue
    }

@api_router.get("/admin/users")
async def get_all_users(admin: dict = Depends(get_admin_user)):
    """Get all users (admin only)"""
    users = await db.users.find({"role": "customer"}, {"_id": 0}).to_list(1000)
    return users

@api_router.get("/admin/orders")
async def get_all_orders(admin: dict = Depends(get_admin_user)):
    """Get all orders (admin only)"""
    orders = await db.orders.find({}, {"_id": 0}).sort("created_at", -1).to_list(1000)
    return orders

# ============= FARMERS =============
@api_router.get("/farmers", response_model=List[Farmer])
async def get_farmers():
    """Get all active farmers"""
    farmers = await db.farmers.find({"active": True}, {"_id": 0}).to_list(100)
    return farmers

@api_router.post("/farmers", response_model=Farmer)
async def create_farmer(farmer: Farmer, admin: dict = Depends(get_admin_user)):
    """Create farmer profile (admin only)"""
    await db.farmers.insert_one(farmer.dict())
    return farmer

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
