from fastapi.testclient import TestClient


def test_ml_forecast_and_restock_recommendations(client: TestClient):
    # Create a product and a couple of orders to generate history
    prod_resp = client.post(
        "/products",
        json={
            "name": "Headphones",
            "category": "audio",
            "price": 50.0,
            "initial_stock": 100,
        },
    )
    product = prod_resp.json()

    client.post(
        "/orders",
        json={
            "customer_name": "User1",
            "items": [{"product_id": product["id"], "quantity": 5}],
        },
    )
    client.post(
        "/orders",
        json={
            "customer_name": "User2",
            "items": [{"product_id": product["id"], "quantity": 3}],
        },
    )

    # Run forecast
    forecast_resp = client.post("/ml/forecast/run", params={"horizon_days": 7})
    assert forecast_resp.status_code == 200
    forecasts = forecast_resp.json()
    assert isinstance(forecasts, list)

    # Get recommendations
    rec_resp = client.get(
        "/ml/restock/recommendations", params={"horizon_days": 7}
    )
    assert rec_resp.status_code == 200
    recommendations = rec_resp.json()
    assert isinstance(recommendations, list)


