# ChakulaKonnect AI Service

Flask API wrapper for the AI forecasting and recommendation models.

## Setup Instructions

### Step 1: Install Python Dependencies

```bash
cd ai-service
pip install -r requirements.txt
```

### Step 2: Start the Service

```bash
python app.py
```

The service will run on: `http://localhost:8000`

### Step 3: Test the Service

**Health Check:**
```bash
curl http://localhost:8000/health
```

Should return:
```json
{
  "status": "AI service running",
  "version": "1.0.0"
}
```

## Available Endpoints

### 1. Seller Forecast
```
POST http://localhost:8000/api/ai/seller/forecast

Body:
{
  "seller_id": "uuid",
  "sales_data": [
    {
      "sale_date": "2026-01-15",
      "food_id": "food-123",
      "quantity_sold": 50,
      ...
    }
  ],
  "food_data": [
    {
      "food_id": "food-123",
      "seller_id": "uuid",
      "price": 500
    }
  ]
}

Response:
{
  "success": true,
  "data": {
    "seller_id": "uuid",
    "monthly_forecast": 45000.0,
    "monthly_mae": 2500.5,
    "daily_forecast": [1500.2, 1600.3, ...],
    "daily_mae": 125.8
  }
}
```

### 2. Seller Insights
```
POST http://localhost:8000/api/ai/seller/insights

Body: (same as forecast)

Response:
{
  "success": true,
  "data": {
    "seller_id": "uuid",
    "total_revenue": 125000.50,
    "top_products": [
      {"food_id": "food-123", "quantity_sold": 500}
    ],
    "low_demand_products": [
      {"food_id": "food-456", "quantity_sold": 10}
    ]
  }
}
```

### 3. Consumer Recommendations
```
POST http://localhost:8000/api/ai/recommendations

Body:
{
  "budget": 5000,
  "preferences": ["Vegetables", "Grains"],
  "available_foods": [
    {
      "id": "uuid",
      "name": "Rice",
      "category": "Grains",
      "price": 1500,
      "unit": "kg"
    }
  ]
}

Response:
{
  "success": true,
  "data": {
    "recommended_basket": [
      {
        "food_id": "uuid",
        "name": "Rice",
        "category": "Grains",
        "price": 1500,
        "quantity": 1,
        "unit": "kg"
      }
    ],
    "total_cost": 4500,
    "budget": 5000,
    "savings": 500
  }
}
```

## Integration with Node.js Backend

Your Node.js backend should call this service. Add to `.env`:

```
AI_SERVICE_URL=http://localhost:8000/api/ai
```

The Node.js backend will proxy requests to this Python service.

## Deployment

For production, deploy this Python service separately (e.g., on Render, Railway, or Heroku) and update the `AI_SERVICE_URL` environment variable in your Node.js backend.

## Troubleshooting

**Port already in use:**
```bash
# Change port in app.py, line: app.run(host='0.0.0.0', port=8001, debug=True)
```

**Module not found:**
```bash
# Make sure you're in the ai-service directory
cd ai-service
pip install -r requirements.txt
```
