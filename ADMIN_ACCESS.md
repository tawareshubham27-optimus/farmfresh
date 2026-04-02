# 🔐 Farm Fresh Admin Access Guide

## Admin Dashboard Access

The Farm Fresh platform has comprehensive admin APIs for managing the entire platform. Currently, these are REST APIs that can be accessed via tools like Postman, curl, or a custom admin interface.

### Admin Credentials

**Admin Session Token**: `admin_test_session_token_12345`
**Valid Until**: 365 days from creation

## Admin API Endpoints

Base URL: `https://farm-fresh-delivery-7.preview.emergentagent.com/api`

### 1. Dashboard Statistics

**GET** `/admin/stats`

Get overview statistics for the platform.

```bash
curl -X GET "https://farm-fresh-delivery-7.preview.emergentagent.com/api/admin/stats" \
  -H "Authorization: Bearer admin_test_session_token_12345"
```

**Response:**
```json
{
  "total_users": 15,
  "total_subscriptions": 8,
  "total_orders": 23,
  "total_farmers": 3,
  "total_revenue": 15750.00
}
```

---

### 2. User Management

**GET** `/admin/users`

Get all customer users.

```bash
curl -X GET "https://farm-fresh-delivery-7.preview.emergentagent.com/api/admin/users" \
  -H "Authorization: Bearer admin_test_session_token_12345"
```

---

### 3. Order Management

**GET** `/admin/orders`

Get all orders with details.

```bash
curl -X GET "https://farm-fresh-delivery-7.preview.emergentagent.com/api/admin/orders" \
  -H "Authorization: Bearer admin_test_session_token_12345"
```

---

### 4. Subscription Plan Management

**POST** `/subscription-plans`

Create new subscription plan (admin only).

```bash
curl -X POST "https://farm-fresh-delivery-7.preview.emergentagent.com/api/subscription-plans" \
  -H "Authorization: Bearer admin_test_session_token_12345" \
  -H "Content-Type: application/json" \
  -d '{
    "plan_id": "plan_custom123",
    "name": "Custom Plan",
    "description": "Special custom plan",
    "price": 999,
    "frequency": "weekly",
    "items_included": ["Item 1", "Item 2"],
    "active": true
  }'
```

---

### 5. Product Management

**POST** `/products`

Add new products (admin only).

```bash
curl -X POST "https://farm-fresh-delivery-7.preview.emergentagent.com/api/products" \
  -H "Authorization: Bearer admin_test_session_token_12345" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": "prod_custom123",
    "name": "New Product",
    "category": "vegetable",
    "unit": "kg",
    "price": 50,
    "image": "https://example.com/image.jpg",
    "description": "Fresh new product",
    "in_season": true,
    "stock": 100
  }'
```

---

### 6. Weekly Harvest Planning

**POST** `/weekly-harvest`

Create weekly harvest plan (admin only).

```bash
curl -X POST "https://farm-fresh-delivery-7.preview.emergentagent.com/api/weekly-harvest" \
  -H "Authorization: Bearer admin_test_session_token_12345" \
  -H "Content-Type: application/json" \
  -d '{
    "week_start": "2025-02-03T00:00:00Z",
    "products": [
      {
        "product_id": "prod_123",
        "name": "Tomatoes",
        "quantity": 100,
        "farm_name": "Green Valley Farm"
      }
    ]
  }'
```

---

### 7. AI Demand Forecasting

**POST** `/ai/forecast-demand`

Get AI-powered demand forecast (admin only).

```bash
curl -X POST "https://farm-fresh-delivery-7.preview.emergentagent.com/api/ai/forecast-demand" \
  -H "Authorization: Bearer admin_test_session_token_12345"
```

**Response:**
```json
{
  "forecast": "AI analysis response from GPT-5.2",
  "data_analyzed": {
    "orders": 23,
    "subscriptions": 8
  }
}
```

---

### 8. Farmer Management

**POST** `/farmers`

Add farmer profile (admin only).

```bash
curl -X POST "https://farm-fresh-delivery-7.preview.emergentagent.com/api/farmers" \
  -H "Authorization: Bearer admin_test_session_token_12345" \
  -H "Content-Type: application/json" \
  -d '{
    "farmer_id": "farmer_custom123",
    "name": "Farmer Name",
    "email": "farmer@example.com",
    "phone": "+919876543210",
    "farm_name": "New Farm",
    "farm_location": "Pune, Maharashtra",
    "farming_practices": "Organic farming",
    "products": ["Tomatoes", "Potatoes"],
    "active": true
  }'
```

---

## Common Operations

### View All Subscription Plans
```bash
curl -X GET "https://farm-fresh-delivery-7.preview.emergentagent.com/api/subscription-plans"
```

### View All Products
```bash
curl -X GET "https://farm-fresh-delivery-7.preview.emergentagent.com/api/products"
```

### View Current Week's Harvest
```bash
curl -X GET "https://farm-fresh-delivery-7.preview.emergentagent.com/api/weekly-harvest/current"
```

### View All Farmers
```bash
curl -X GET "https://farm-fresh-delivery-7.preview.emergentagent.com/api/farmers"
```

---

## Building a Custom Admin Web Interface

You can build a custom admin dashboard using any frontend framework:

### React Admin Dashboard Example

```javascript
const API_URL = 'https://farm-fresh-delivery-7.preview.emergentagent.com/api';
const ADMIN_TOKEN = 'admin_test_session_token_12345';

// Fetch admin stats
async function getStats() {
  const response = await fetch(`${API_URL}/admin/stats`, {
    headers: {
      'Authorization': `Bearer ${ADMIN_TOKEN}`
    }
  });
  return await response.json();
}

// Fetch all orders
async function getOrders() {
  const response = await fetch(`${API_URL}/admin/orders`, {
    headers: {
      'Authorization': `Bearer ${ADMIN_TOKEN}`
    }
  });
  return await response.json();
}
```

---

## Quick Testing with Postman

1. **Import Collection**: Create a new Postman collection
2. **Set Base URL**: `https://farm-fresh-delivery-7.preview.emergentagent.com/api`
3. **Add Header**: 
   - Key: `Authorization`
   - Value: `Bearer admin_test_session_token_12345`
4. **Test Endpoints**: Start with `/admin/stats`

---

## Security Notes

⚠️ **Important**: 
- The current admin token is for development/testing
- In production, implement proper admin authentication
- Add role-based access control
- Use secure session management
- Implement API rate limiting

---

## Future Admin Features (Roadmap)

- [ ] Web-based admin dashboard UI
- [ ] Real-time order tracking
- [ ] Farmer payout management
- [ ] Customer analytics and insights
- [ ] Delivery route optimization
- [ ] Inventory management system
- [ ] Automated harvest planning
- [ ] Push notification management

---

## Support

For admin access issues or custom requirements, contact the development team.
