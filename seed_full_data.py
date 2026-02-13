import pandas as pd
import random
from datetime import datetime, timedelta

# 1. Generate 50 Unique Products
categories = ["Phones", "Laptops", "Accessories", "Tablets", "Wearables"]
product_names = {
    "Phones": ["iPhone", "Samsung Galaxy", "Google Pixel", "OnePlus", "Xiaomi"],
    "Laptops": ["MacBook", "Dell XPS", "HP Spectre", "Lenovo ThinkPad", "ASUS Zenbook"],
    "Accessories": ["Charger", "Phone Case", "USB-C Cable", "HDMI Adapter", "Laptop Sleeve"],
    "Tablets": ["iPad", "Samsung Tab", "Surface Pro", "Kindle", "Lenovo Tab"],
    "Wearables": ["Apple Watch", "Fitbit", "Garmin", "Sony Headphones", "Galaxy Buds"]
}

full_products = []
counter = 1
for cat in categories:
    for name in product_names[cat]:
        for version in [" Pro", " Air", " Ultra", " Plus", " Mini"]:
            full_products.append({
                "id": counter,
                "name": f"{name}{version}",
                "category": cat,
                "price": round(random.uniform(20.0, 1500.0), 2),
                "initial_stock": random.randint(50, 200)
            })
            counter += 1
            if counter > 50: break
    if counter > 50: break

# 2. Generate 500 Historical Sales over 90 days
order_data = []
start_date = datetime.now() - timedelta(days=90)

for i in range(500):
    product = random.choice(full_products)
    # This logic creates a "Trend": newer dates have higher chances of more quantity
    days_since_start = random.randint(0, 90)
    order_date = start_date + timedelta(days=days_since_start)
    
    # Simulate a growth trend: more quantity sold as time passes
    base_qty = random.randint(1, 2)
    trend_boost = (days_since_start // 30) * random.randint(1, 2) 
    quantity = base_qty + trend_boost

    order_data.append({
        "order_id": i + 1,
        "product_id": product["id"],
        "quantity": quantity,
        "price": product["price"],
        "date": order_date.strftime("%Y-%m-%d %H:%M:%S"),
        "status": "CONFIRMED" # Crucial for your ML model!
    })

# 3. Save to CSVs
pd.DataFrame(full_products).to_csv("products_seed.csv", index=False)
pd.DataFrame(order_data).to_csv("sales_history_seed.csv", index=False)

print(f"✅ Generated 50 products and 500 sales entries!")