"""
Test script for ChakulaKonnect AI Service
Run this after starting the Flask app to verify it works
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    print("🧪 Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    return response.status_code == 200

def test_recommendations():
    print("🧪 Testing recommendations endpoint...")
    
    data = {
        "budget": 5000,
        "preferences": ["Vegetables", "Grains"],
        "available_foods": [
            {"id": "1", "name": "Rice", "category": "Grains", "price": 1500, "unit": "kg"},
            {"id": "2", "name": "Tomatoes", "category": "Vegetables", "price": 500, "unit": "kg"},
            {"id": "3", "name": "Beans", "category": "Legumes", "price": 800, "unit": "kg"},
            {"id": "4", "name": "Onions", "category": "Vegetables", "price": 300, "unit": "kg"}
        ]
    }
    
    response = requests.post(f"{BASE_URL}/api/ai/recommendations", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    return response.status_code == 200

def test_seller_forecast():
    print("🧪 Testing seller forecast endpoint...")
    
    data = {
        "seller_id": "seller-123",
        "sales_data": [
            {"sale_date": "2026-01-15", "food_id": "food-1", "quantity_sold": 50, "seller_id": "seller-123"},
            {"sale_date": "2026-01-16", "food_id": "food-1", "quantity_sold": 60, "seller_id": "seller-123"},
            {"sale_date": "2026-01-17", "food_id": "food-2", "quantity_sold": 40, "seller_id": "seller-123"},
        ],
        "food_data": [
            {"food_id": "food-1", "seller_id": "seller-123", "price": 500},
            {"food_id": "food-2", "seller_id": "seller-123", "price": 300}
        ]
    }
    
    response = requests.post(f"{BASE_URL}/api/ai/seller/forecast", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    return response.status_code == 200

if __name__ == "__main__":
    print("=" * 50)
    print("ChakulaKonnect AI Service Test Suite")
    print("=" * 50 + "\n")
    
    try:
        results = {
            "Health": test_health(),
            "Recommendations": test_recommendations(),
            "Seller Forecast": test_seller_forecast()
        }
        
        print("=" * 50)
        print("Test Results:")
        print("=" * 50)
        for test_name, passed in results.items():
            status = "✅ PASSED" if passed else "❌ FAILED"
            print(f"{test_name}: {status}")
        
        if all(results.values()):
            print("\n🎉 All tests passed! AI service is working correctly.")
        else:
            print("\n⚠️ Some tests failed. Check the output above.")
            
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Could not connect to AI service.")
        print("Make sure the Flask app is running on http://localhost:8000")
        print("\nTo start the service, run:")
        print("  cd ai-service")
        print("  python app.py")
