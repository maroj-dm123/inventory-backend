import requests
import pandas as pd
import time

API_URL = "http://localhost:8000"

def load_data():
    # 1. Load the CSVs we created
    products_df = pd.read_csv("products_seed.csv")
    sales_df = pd.read_csv("sales_history_seed.csv")

    print("🚀 Starting Grand Opening: Loading 50 Products...")
    
    # 2. Push Products to API
    for _, row in products_df.iterrows():
        payload = {
            "name": row['name'],
            "category": row['category'],
            "price": float(row['price']),
            "initial_stock": int(row['initial_stock'])
        }
        requests.post(f"{API_URL}/products", json=payload)
    
    print("✅ Products Loaded! Now sending 500 historical orders...")

    # 3. Push Sales to API (This simulates real history)
    # We use the /orders endpoint which deducts stock and checks rules
    for _, row in sales_df.iterrows():
        order_payload = {
            "customer_name": "Historical Record",
            "items": [
                {"product_id": int(row['product_id']), "quantity": int(row['quantity'])}
            ]
        }
        # Note: We skip the check for stock here to ensure history is loaded
        requests.post(f"{API_URL}/orders", json=order_payload)
    
    print("🎊 Done! Your store is now full of products and sales history.")

if __name__ == "__main__":
    load_data()