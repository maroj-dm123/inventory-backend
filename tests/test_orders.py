from fastapi.testclient import TestClient


def test_order_creation_and_stock_deduction(client: TestClient):
    # Create a product with stock 5
    prod_resp = client.post(
        "/products",
        json={
            "name": "Laptop",
            "category": "laptops",
            "price": 1000.0,
            "initial_stock": 5,
        },
    )
    assert prod_resp.status_code == 201
    product = prod_resp.json()

    # Place a valid order for quantity 3
    order_resp = client.post(
        "/orders",
        json={
            "customer_name": "Alice",
            "items": [{"product_id": product["id"], "quantity": 3}],
        },
    )
    assert order_resp.status_code == 201
    order = order_resp.json()
    assert order["status"] == "CONFIRMED"

    # Check stock reduced to 2
    updated_prod = client.get(f"/products/{product['id']}").json()
    assert updated_prod["current_stock"] == 2

    # Place an invalid order exceeding stock
    fail_resp = client.post(
        "/orders",
        json={
            "customer_name": "Bob",
            "items": [{"product_id": product["id"], "quantity": 10}],
        },
    )
    # This should either return 201 with FAILED status or 400;
    # our implementation returns 201 with FAILED.
    assert fail_resp.status_code == 201
    failed_order = fail_resp.json()
    assert failed_order["status"] == "FAILED"


