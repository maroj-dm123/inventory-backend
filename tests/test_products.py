from fastapi.testclient import TestClient


def test_create_and_list_products(client: TestClient):
    payload = {
        "name": "Test Phone",
        "category": "phones",
        "price": 499.99,
        "initial_stock": 10,
    }
    resp = client.post("/products", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Test Phone"
    assert data["current_stock"] == 10

    list_resp = client.get("/products")
    assert list_resp.status_code == 200
    products = list_resp.json()
    assert any(p["name"] == "Test Phone" for p in products)


