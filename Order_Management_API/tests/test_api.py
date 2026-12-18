from fastapi.testclient import TestClient

from app.main import app


def test_item_and_order_endpoints():
    with TestClient(app) as client:
        item = client.post("/items", json={"name": "Notebook", "price": 50.0})
        assert item.status_code == 201
        item_id = item.json()["id"]

        order = client.post("/orders", json={"item_id": item_id, "quantity": 2})
        assert order.status_code == 201
        assert order.json()["total"] == 100.0
        assert any(entry["order_id"] == order.json()["order_id"] for entry in client.get("/orders").json())

        invalid = client.post("/orders", json={"item_id": item_id, "quantity": 0})
        assert invalid.status_code == 422
