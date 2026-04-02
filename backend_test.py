#!/usr/bin/env python3
"""
Farm-to-Home Platform Backend API Testing
Tests all backend endpoints with proper authentication
"""

import requests
import json
import sys
from datetime import datetime

# Configuration
BASE_URL = "https://farm-fresh-delivery-7.preview.emergentagent.com/api"
ADMIN_TOKEN = "admin_test_session_token_12345"
MOCK_OTP = "123456"
TEST_PHONE = "+919876543210"

class APITester:
    def __init__(self):
        self.session = requests.Session()
        self.user_token = None
        self.test_results = []
        
    def log_test(self, test_name, success, details="", response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        if response_data and not success:
            print(f"   Response: {response_data}")
        print()
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details,
            "response": response_data
        })
    
    def test_auth_otp_send(self):
        """Test OTP send endpoint"""
        try:
            response = self.session.post(f"{BASE_URL}/auth/otp/send?phone={TEST_PHONE}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("mock_otp") == MOCK_OTP:
                    self.log_test("Auth - OTP Send", True, f"Mock OTP returned: {data.get('mock_otp')}")
                else:
                    self.log_test("Auth - OTP Send", False, f"Expected mock OTP {MOCK_OTP}, got {data.get('mock_otp')}", data)
            else:
                self.log_test("Auth - OTP Send", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Auth - OTP Send", False, f"Exception: {str(e)}")
    
    def test_auth_otp_verify(self):
        """Test OTP verify endpoint and get user token"""
        try:
            response = self.session.post(f"{BASE_URL}/auth/otp/verify?phone={TEST_PHONE}&otp={MOCK_OTP}")
            
            if response.status_code == 200:
                data = response.json()
                if "session_token" in data and "user" in data:
                    self.user_token = data["session_token"]
                    user_id = data["user"]["user_id"]
                    self.log_test("Auth - OTP Verify", True, f"Session created for user: {user_id}")
                else:
                    self.log_test("Auth - OTP Verify", False, "Missing session_token or user in response", data)
            else:
                self.log_test("Auth - OTP Verify", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Auth - OTP Verify", False, f"Exception: {str(e)}")
    
    def test_auth_me(self):
        """Test get current user endpoint"""
        if not self.user_token:
            self.log_test("Auth - Get Me", False, "No user token available")
            return
            
        try:
            headers = {"Authorization": f"Bearer {self.user_token}"}
            response = self.session.get(f"{BASE_URL}/auth/me", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if "user_id" in data and "phone" in data:
                    self.log_test("Auth - Get Me", True, f"User data retrieved: {data.get('name', 'Unknown')}")
                else:
                    self.log_test("Auth - Get Me", False, "Invalid user data structure", data)
            else:
                self.log_test("Auth - Get Me", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Auth - Get Me", False, f"Exception: {str(e)}")
    
    def test_subscription_plans_get(self):
        """Test get subscription plans"""
        try:
            response = self.session.get(f"{BASE_URL}/subscription-plans")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 3:
                    plan_names = [plan.get("name") for plan in data]
                    self.log_test("Subscription Plans - Get", True, f"Found {len(data)} plans: {plan_names}")
                else:
                    self.log_test("Subscription Plans - Get", False, f"Expected at least 3 plans, got {len(data) if isinstance(data, list) else 'invalid data'}", data)
            else:
                self.log_test("Subscription Plans - Get", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Subscription Plans - Get", False, f"Exception: {str(e)}")
    
    def test_subscription_plans_post_admin(self):
        """Test create subscription plan (admin only)"""
        try:
            headers = {"Authorization": f"Bearer {ADMIN_TOKEN}"}
            test_plan = {
                "plan_id": f"test_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "name": "Test Plan",
                "description": "Test subscription plan",
                "price": 299.0,
                "frequency": "weekly",
                "items_included": ["Test Item 1", "Test Item 2"],
                "active": True
            }
            
            response = self.session.post(f"{BASE_URL}/subscription-plans", 
                                       headers=headers, json=test_plan)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("name") == test_plan["name"]:
                    self.log_test("Subscription Plans - Create (Admin)", True, f"Created plan: {data.get('name')}")
                else:
                    self.log_test("Subscription Plans - Create (Admin)", False, "Plan data mismatch", data)
            else:
                self.log_test("Subscription Plans - Create (Admin)", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Subscription Plans - Create (Admin)", False, f"Exception: {str(e)}")
    
    def test_products_get_all(self):
        """Test get all products"""
        try:
            response = self.session.get(f"{BASE_URL}/products")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 13:
                    categories = set(product.get("category") for product in data)
                    self.log_test("Products - Get All", True, f"Found {len(data)} products in categories: {list(categories)}")
                else:
                    self.log_test("Products - Get All", False, f"Expected at least 13 products, got {len(data) if isinstance(data, list) else 'invalid data'}", data)
            else:
                self.log_test("Products - Get All", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Products - Get All", False, f"Exception: {str(e)}")
    
    def test_products_get_by_category(self):
        """Test get products by category"""
        categories = ["addon", "vegetable", "fruit"]
        
        for category in categories:
            try:
                response = self.session.get(f"{BASE_URL}/products?category={category}")
                
                if response.status_code == 200:
                    data = response.json()
                    if isinstance(data, list):
                        # Check if all products match the category
                        valid_category = all(product.get("category") == category for product in data)
                        if valid_category:
                            self.log_test(f"Products - Get by Category ({category})", True, f"Found {len(data)} {category} products")
                        else:
                            self.log_test(f"Products - Get by Category ({category})", False, "Some products don't match category filter", data)
                    else:
                        self.log_test(f"Products - Get by Category ({category})", False, "Invalid response format", data)
                else:
                    self.log_test(f"Products - Get by Category ({category})", False, f"Status: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_test(f"Products - Get by Category ({category})", False, f"Exception: {str(e)}")
    
    def test_user_subscriptions(self):
        """Test user subscription endpoints"""
        if not self.user_token:
            self.log_test("User Subscriptions", False, "No user token available")
            return
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        # First get a plan ID
        try:
            plans_response = self.session.get(f"{BASE_URL}/subscription-plans")
            if plans_response.status_code != 200 or not plans_response.json():
                self.log_test("User Subscriptions - Setup", False, "Cannot get subscription plans")
                return
            
            plan_id = plans_response.json()[0]["plan_id"]
            
            # Create subscription
            create_response = self.session.post(f"{BASE_URL}/subscriptions?plan_id={plan_id}", 
                                              headers=headers)
            
            if create_response.status_code == 200:
                subscription_data = create_response.json()
                subscription_id = subscription_data.get("subscription_id")
                self.log_test("User Subscriptions - Create", True, f"Created subscription: {subscription_id}")
                
                # Get user's subscriptions
                get_response = self.session.get(f"{BASE_URL}/subscriptions/my", headers=headers)
                if get_response.status_code == 200:
                    subscriptions = get_response.json()
                    if isinstance(subscriptions, list) and len(subscriptions) > 0:
                        self.log_test("User Subscriptions - Get My", True, f"Found {len(subscriptions)} subscriptions")
                        
                        # Update subscription status
                        if subscription_id:
                            update_response = self.session.patch(
                                f"{BASE_URL}/subscriptions/{subscription_id}/status?status=paused",
                                headers=headers
                            )
                            if update_response.status_code == 200:
                                self.log_test("User Subscriptions - Update Status", True, "Subscription paused successfully")
                            else:
                                self.log_test("User Subscriptions - Update Status", False, f"Status: {update_response.status_code}", update_response.text)
                    else:
                        self.log_test("User Subscriptions - Get My", False, "No subscriptions found", subscriptions)
                else:
                    self.log_test("User Subscriptions - Get My", False, f"Status: {get_response.status_code}", get_response.text)
            else:
                self.log_test("User Subscriptions - Create", False, f"Status: {create_response.status_code}", create_response.text)
                
        except Exception as e:
            self.log_test("User Subscriptions", False, f"Exception: {str(e)}")
    
    def test_orders(self):
        """Test order endpoints"""
        if not self.user_token:
            self.log_test("Orders", False, "No user token available")
            return
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        try:
            # Get products for order
            products_response = self.session.get(f"{BASE_URL}/products")
            if products_response.status_code != 200 or not products_response.json():
                self.log_test("Orders - Setup", False, "Cannot get products")
                return
            
            products = products_response.json()
            vegetables = [p for p in products if p.get("category") == "vegetable"][:2]
            addons = [p for p in products if p.get("category") == "addon"][:1]
            
            if not vegetables:
                self.log_test("Orders - Setup", False, "No vegetables found for order")
                return
            
            # Create order
            order_items = [{"product_id": p["product_id"], "quantity": 2, "price": p["price"]} for p in vegetables]
            order_addons = [{"product_id": p["product_id"], "quantity": 1, "price": p["price"]} for p in addons]
            
            create_response = self.session.post(f"{BASE_URL}/orders", 
                                              headers=headers, 
                                              json={"items": order_items, "addons": order_addons})
            
            if create_response.status_code == 200:
                order_data = create_response.json()
                order_id = order_data.get("order_id")
                total_amount = order_data.get("total_amount")
                self.log_test("Orders - Create", True, f"Created order: {order_id}, Total: ₹{total_amount}")
                
                # Get user's orders
                get_response = self.session.get(f"{BASE_URL}/orders/my", headers=headers)
                if get_response.status_code == 200:
                    orders = get_response.json()
                    if isinstance(orders, list) and len(orders) > 0:
                        self.log_test("Orders - Get My", True, f"Found {len(orders)} orders")
                    else:
                        self.log_test("Orders - Get My", False, "No orders found", orders)
                else:
                    self.log_test("Orders - Get My", False, f"Status: {get_response.status_code}", get_response.text)
            else:
                self.log_test("Orders - Create", False, f"Status: {create_response.status_code}", create_response.text)
                
        except Exception as e:
            self.log_test("Orders", False, f"Exception: {str(e)}")
    
    def test_weekly_harvest(self):
        """Test weekly harvest endpoint"""
        try:
            response = self.session.get(f"{BASE_URL}/weekly-harvest/current")
            
            if response.status_code == 200:
                data = response.json()
                if "products" in data and isinstance(data["products"], list):
                    if len(data["products"]) >= 6:
                        self.log_test("Weekly Harvest - Current", True, f"Found harvest with {len(data['products'])} products")
                    else:
                        self.log_test("Weekly Harvest - Current", True, f"Found harvest with {len(data['products'])} products (expected 6+)")
                elif "message" in data:
                    self.log_test("Weekly Harvest - Current", True, f"No harvest planned: {data['message']}")
                else:
                    self.log_test("Weekly Harvest - Current", False, "Invalid harvest data structure", data)
            else:
                self.log_test("Weekly Harvest - Current", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Weekly Harvest - Current", False, f"Exception: {str(e)}")
    
    def test_farmers(self):
        """Test farmers endpoint"""
        try:
            response = self.session.get(f"{BASE_URL}/farmers")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 3:
                    farmer_names = [farmer.get("name") for farmer in data]
                    self.log_test("Farmers - Get", True, f"Found {len(data)} farmers: {farmer_names}")
                else:
                    self.log_test("Farmers - Get", False, f"Expected at least 3 farmers, got {len(data) if isinstance(data, list) else 'invalid data'}", data)
            else:
                self.log_test("Farmers - Get", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Farmers - Get", False, f"Exception: {str(e)}")
    
    def test_admin_dashboard(self):
        """Test admin dashboard endpoints"""
        headers = {"Authorization": f"Bearer {ADMIN_TOKEN}"}
        
        # Test admin stats
        try:
            response = self.session.get(f"{BASE_URL}/admin/stats", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ["total_users", "total_subscriptions", "total_orders", "total_revenue"]
                if all(field in data for field in required_fields):
                    self.log_test("Admin - Dashboard Stats", True, 
                                f"Users: {data['total_users']}, Subscriptions: {data['total_subscriptions']}, Orders: {data['total_orders']}, Revenue: ₹{data['total_revenue']}")
                else:
                    self.log_test("Admin - Dashboard Stats", False, "Missing required fields", data)
            else:
                self.log_test("Admin - Dashboard Stats", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Admin - Dashboard Stats", False, f"Exception: {str(e)}")
        
        # Test admin users
        try:
            response = self.session.get(f"{BASE_URL}/admin/users", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Admin - Get Users", True, f"Found {len(data)} customer users")
                else:
                    self.log_test("Admin - Get Users", False, "Invalid users data format", data)
            else:
                self.log_test("Admin - Get Users", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Admin - Get Users", False, f"Exception: {str(e)}")
        
        # Test admin orders
        try:
            response = self.session.get(f"{BASE_URL}/admin/orders", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Admin - Get Orders", True, f"Found {len(data)} total orders")
                else:
                    self.log_test("Admin - Get Orders", False, "Invalid orders data format", data)
            else:
                self.log_test("Admin - Get Orders", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Admin - Get Orders", False, f"Exception: {str(e)}")
    
    def test_ai_demand_forecasting(self):
        """Test AI demand forecasting endpoint"""
        headers = {"Authorization": f"Bearer {ADMIN_TOKEN}"}
        
        try:
            response = self.session.post(f"{BASE_URL}/ai/forecast-demand", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if "forecast" in data and "data_analyzed" in data:
                    analyzed = data["data_analyzed"]
                    self.log_test("AI - Demand Forecasting", True, 
                                f"Forecast generated. Analyzed {analyzed.get('orders', 0)} orders and {analyzed.get('subscriptions', 0)} subscriptions")
                else:
                    self.log_test("AI - Demand Forecasting", False, "Missing forecast or data_analyzed fields", data)
            else:
                self.log_test("AI - Demand Forecasting", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("AI - Demand Forecasting", False, f"Exception: {str(e)}")
    
    def test_auth_validation(self):
        """Test authentication validation"""
        # Test unauthenticated access to protected endpoint
        try:
            response = self.session.get(f"{BASE_URL}/subscriptions/my")
            if response.status_code == 401:
                self.log_test("Auth Validation - Unauthenticated", True, "Correctly rejected unauthenticated request")
            else:
                self.log_test("Auth Validation - Unauthenticated", False, f"Expected 401, got {response.status_code}")
        except Exception as e:
            self.log_test("Auth Validation - Unauthenticated", False, f"Exception: {str(e)}")
        
        # Test non-admin access to admin endpoint
        if self.user_token:
            try:
                headers = {"Authorization": f"Bearer {self.user_token}"}
                response = self.session.get(f"{BASE_URL}/admin/stats", headers=headers)
                if response.status_code == 403:
                    self.log_test("Auth Validation - Non-Admin", True, "Correctly rejected non-admin request")
                else:
                    self.log_test("Auth Validation - Non-Admin", False, f"Expected 403, got {response.status_code}")
            except Exception as e:
                self.log_test("Auth Validation - Non-Admin", False, f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Farm-to-Home Platform Backend API Tests")
        print(f"📍 Base URL: {BASE_URL}")
        print(f"🔑 Admin Token: {ADMIN_TOKEN}")
        print(f"📱 Test Phone: {TEST_PHONE}")
        print("=" * 60)
        
        # Authentication flow
        print("🔐 AUTHENTICATION TESTS")
        self.test_auth_otp_send()
        self.test_auth_otp_verify()
        self.test_auth_me()
        
        # Public endpoints
        print("🌐 PUBLIC ENDPOINTS")
        self.test_subscription_plans_get()
        self.test_products_get_all()
        self.test_products_get_by_category()
        self.test_weekly_harvest()
        self.test_farmers()
        
        # User-authenticated endpoints
        print("👤 USER AUTHENTICATED ENDPOINTS")
        self.test_user_subscriptions()
        self.test_orders()
        
        # Admin endpoints
        print("👑 ADMIN ENDPOINTS")
        self.test_subscription_plans_post_admin()
        self.test_admin_dashboard()
        self.test_ai_demand_forecasting()
        
        # Auth validation
        print("🛡️ AUTHENTICATION VALIDATION")
        self.test_auth_validation()
        
        # Summary
        print("=" * 60)
        print("📊 TEST SUMMARY")
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"   ❌ {result['test']}: {result['details']}")
        
        return failed_tests == 0

if __name__ == "__main__":
    tester = APITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)