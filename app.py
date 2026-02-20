from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import sys

# Import the dashboard functions
from chakula_dashboard_ready import (
    prepare_sales_data,
    prepare_ml_data,
    forecast_all_sellers,
    get_seller_forecast,
    forecast_endpoint_example
)

app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'AI service running',
        'version': '1.0.0'
    })

@app.route('/api/ai/seller/forecast', methods=['POST'])
def seller_forecast():
    """
    Get sales forecast for a seller
    
    Request body:
    {
        "seller_id": "uuid",
        "sales_data": [{sale_date, food_id, quantity_sold, ...}],
        "food_data": [{food_id, seller_id, price, ...}]
    }
    """
    try:
        data = request.json
        seller_id = data.get('seller_id')
        
        if not seller_id:
            return jsonify({
                'success': False,
                'error': 'seller_id is required'
            }), 400
        
        # Convert to DataFrames
        df_sales = pd.DataFrame(data.get('sales_data', []))
        df_food = pd.DataFrame(data.get('food_data', []))
        
        if df_sales.empty:
            return jsonify({
                'success': False,
                'error': 'No sales data provided'
            }), 400
        
        if df_food.empty:
            return jsonify({
                'success': False,
                'error': 'No food data provided'
            }), 400
        
        # Prepare sales data
        sales_with_price = prepare_sales_data(df_sales, df_food)
        
        # Get forecast
        forecast_result = forecast_endpoint_example(seller_id, sales_with_price)
        
        if 'error' in forecast_result:
            return jsonify({
                'success': False,
                'error': forecast_result['error']
            }), 404
        
        return jsonify({
            'success': True,
            'data': {
                'seller_id': seller_id,
                'monthly_forecast': float(forecast_result['monthly_forecast'][0]) if forecast_result['monthly_forecast'] else 0,
                'monthly_mae': float(forecast_result['monthly_mae']) if forecast_result['monthly_mae'] else None,
                'daily_forecast': [float(x) for x in forecast_result['daily_forecast']] if forecast_result['daily_forecast'] else [],
                'daily_mae': float(forecast_result['daily_mae']) if forecast_result['daily_mae'] else None
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/seller/insights', methods=['POST'])
def seller_insights():
    """
    Get seller insights (revenue, top products, etc.)
    """
    try:
        data = request.json
        seller_id = data.get('seller_id')
        
        df_sales = pd.DataFrame(data.get('sales_data', []))
        df_food = pd.DataFrame(data.get('food_data', []))
        
        if df_sales.empty:
            return jsonify({
                'success': True,
                'data': {
                    'seller_id': seller_id,
                    'total_revenue': 0,
                    'top_products': [],
                    'low_demand_products': []
                }
            })
        
        sales_with_price = prepare_sales_data(df_sales, df_food)
        seller_sales = sales_with_price[sales_with_price['seller_id'] == seller_id]
        
        total_revenue = float(seller_sales['total_price'].sum())
        
        top_prods = seller_sales.groupby('food_id')['quantity_sold'].sum().sort_values(ascending=False).head(5)
        low_prods = seller_sales.groupby('food_id')['quantity_sold'].sum().sort_values(ascending=True).head(3)
        
        return jsonify({
            'success': True,
            'data': {
                'seller_id': seller_id,
                'total_revenue': total_revenue,
                'top_products': [
                    {'food_id': str(k), 'quantity_sold': int(v)}
                    for k, v in top_prods.items()
                ],
                'low_demand_products': [
                    {'food_id': str(k), 'quantity_sold': int(v)}
                    for k, v in low_prods.items()
                ]
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/recommendations', methods=['POST'])
def get_recommendations():
    """
    Get budget-based food recommendations for consumers
    
    Request body:
    {
        "budget": 5000,
        "preferences": ["Vegetables", "Grains"],
        "available_foods": [{id, name, category, price, unit, ...}]
    }
    """
    try:
        data = request.json
        budget = data.get('budget', 0)
        preferences = data.get('preferences', [])
        foods = data.get('available_foods', [])
        
        if budget <= 0:
            return jsonify({
                'success': False,
                'error': 'Valid budget is required'
            }), 400
        
        df_foods = pd.DataFrame(foods)
        
        if df_foods.empty:
            return jsonify({
                'success': True,
                'data': {
                    'recommended_basket': [],
                    'total_cost': 0,
                    'budget': budget,
                    'message': 'No foods available'
                }
            })
        
        # Filter by preferences if provided
        if preferences:
            df_filtered = df_foods[df_foods['category'].isin(preferences)]
            if df_filtered.empty:
                df_filtered = df_foods
        else:
            df_filtered = df_foods
        
        # Sort by price to maximize variety within budget
        df_filtered = df_filtered.sort_values('price')
        
        basket = []
        total_cost = 0
        categories_used = set()
        
        for _, food in df_filtered.iterrows():
            food_price = float(food['price'])
            
            if total_cost + food_price <= budget:
                # Prioritize category diversity
                if food['category'] not in categories_used or len(basket) < 3:
                    basket.append({
                        'food_id': str(food['id']),
                        'name': food['name'],
                        'category': food['category'],
                        'price': food_price,
                        'quantity': 1,
                        'unit': food['unit']
                    })
                    total_cost += food_price
                    categories_used.add(food['category'])
                
                # Stop when we've used ~90% of budget
                if total_cost >= budget * 0.9:
                    break
        
        return jsonify({
            'success': True,
            'data': {
                'recommended_basket': basket,
                'total_cost': float(total_cost),
                'budget': float(budget),
                'savings': float(budget - total_cost),
                'categories_included': list(categories_used)
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("🚀 Starting ChakulaKonnect AI Service...")
    print("📍 Running on http://localhost:8000")
    print("🏥 Health check: http://localhost:8000/health")
    app.run(host='0.0.0.0', port=8000, debug=True)
