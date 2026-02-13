import streamlit as st
import requests
import pandas as pd

# The address of your "Waiter" (FastAPI)
API_URL = "http://localhost:8000"

st.set_page_config(page_title="Retail Store Manager", layout="wide")
st.title("📱 Electronics Store Manager")

# Sidebar for Navigation
menu = ["Inventory", "Place Order", "Demand Forecast"]
choice = st.sidebar.selectbox("Select Action", menu)

if choice == "Inventory":
    st.header("Current Inventory")
    # Ask the API for products
    response = requests.get(f"{API_URL}/products")
    if response.status_code == 200:
        df = pd.DataFrame(response.json())
        st.table(df[['id', 'name', 'category', 'price', 'current_stock']])
    
    # Low Stock Alert
    st.subheader("⚠️ Low Stock Alerts")
    low_stock = requests.get(f"{API_URL}/products/reports/low-stock?threshold=5")
    st.write(low_stock.json())

elif choice == "Place Order":
    st.header("Create New Order")
    with st.form("order_form"):
        prod_id = st.number_input("Product ID", min_value=1)
        qty = st.number_input("Quantity", min_value=1)
        customer = st.text_input("Customer Name")
        submit = st.form_submit_button("Submit Order")
        
        if submit:
            payload = {"customer_name": customer, "items": [{"product_id": prod_id, "quantity": qty}]}
            res = requests.post(f"{API_URL}/orders", json=payload)
            if res.status_code == 201:
                st.success("Order Placed!")
            else:
                st.error(f"Failed: {res.json().get('detail')}")

elif choice == "Demand Forecast":
    st.header("🔮 AI Demand Forecast")
    if st.button("Run New Forecast"):
        requests.post(f"{API_URL}/ml/forecast/run")
        st.toast("Forecast updated!")
    
    # Show recommendations
    rec = requests.get(f"{API_URL}/ml/restock/recommendations")
    if rec.status_code == 200:
        st.write("Restock Recommendations:")
        st.dataframe(pd.DataFrame(rec.json()))