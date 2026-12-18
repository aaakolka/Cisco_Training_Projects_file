import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.repositories.device_repository import device_repository


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def cleanup():
    yield
    device_repository.clear_all()


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_device(client):
    payload = {
        "name": "Router-1",
        "device_type": "router",
        "ip_address": "192.168.1.1",
    }
    response = client.post("/devices", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Router-1"
    assert data["device_type"] == "router"
    assert data["ip_address"] == "192.168.1.1"
    assert data["status"] == "online"
    assert "device_id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_device_invalid_ipv4(client):
    payload = {
        "name": "Device-1",
        "device_type": "switch",
        "ip_address": "invalid-ip",
    }
    response = client.post("/devices", json=payload)
    assert response.status_code == 422


def test_create_device_invalid_device_type(client):
    payload = {
        "name": "Device-1",
        "device_type": "invalid_type",
        "ip_address": "192.168.1.1",
    }
    response = client.post("/devices", json=payload)
    assert response.status_code == 422


def test_create_device_without_ip(client):
    payload = {
        "name": "Server-1",
        "device_type": "server",
    }
    response = client.post("/devices", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["ip_address"] is None
    assert data["status"] == "online"


def test_list_devices(client):
    payload1 = {"name": "Router-1", "device_type": "router"}
    payload2 = {"name": "Switch-1", "device_type": "switch"}

    client.post("/devices", json=payload1)
    client.post("/devices", json=payload2)

    response = client.get("/devices")
    assert response.status_code == 200
    devices = response.json()
    assert len(devices) == 2


def test_get_device(client):
    payload = {"name": "Device-1", "device_type": "router"}
    create_response = client.post("/devices", json=payload)
    device_id = create_response.json()["device_id"]

    response = client.get(f"/devices/{device_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["device_id"] == device_id
    assert data["name"] == "Device-1"


def test_get_device_not_found(client):
    response = client.get("/devices/nonexistent-id")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_update_device_status(client):
    payload = {"name": "Device-1", "device_type": "router"}
    create_response = client.post("/devices", json=payload)
    device_id = create_response.json()["device_id"]

    status_update = {"status": "offline"}
    response = client.put(f"/devices/{device_id}/status", json=status_update)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "offline"


def test_update_device_status_invalid(client):
    payload = {"name": "Device-1", "device_type": "router"}
    create_response = client.post("/devices", json=payload)
    device_id = create_response.json()["device_id"]

    status_update = {"status": "invalid_status"}
    response = client.put(f"/devices/{device_id}/status", json=status_update)
    assert response.status_code == 422


def test_update_device_status_not_found(client):
    status_update = {"status": "offline"}
    response = client.put("/devices/nonexistent-id/status", json=status_update)
    assert response.status_code == 404


def test_delete_device(client):
    payload = {"name": "Device-1", "device_type": "router"}
    create_response = client.post("/devices", json=payload)
    device_id = create_response.json()["device_id"]

    response = client.delete(f"/devices/{device_id}")
    assert response.status_code == 204

    response = client.get(f"/devices/{device_id}")
    assert response.status_code == 404


def test_save_alert(client):
    payload = {"name": "Device-1", "device_type": "router"}
    create_response = client.post("/devices", json=payload)
    device_id = create_response.json()["device_id"]

    alert_payload = {"message": "Device temperature high"}
    response = client.post(f"/devices/{device_id}/alerts", json=alert_payload)
    assert response.status_code == 201
    alert = response.json()
    assert alert["device_id"] == device_id
    assert alert["message"] == "Device temperature high"
    assert "timestamp" in alert


def test_save_alert_device_not_found(client):
    alert_payload = {"message": "Alert message"}
    response = client.post("/devices/nonexistent-id/alerts", json=alert_payload)
    assert response.status_code == 404


def test_list_alerts(client):
    payload = {"name": "Device-1", "device_type": "router"}
    create_response = client.post("/devices", json=payload)
    device_id = create_response.json()["device_id"]

    alert_payload1 = {"message": "Alert 1"}
    alert_payload2 = {"message": "Alert 2"}

    client.post(f"/devices/{device_id}/alerts", json=alert_payload1)
    client.post(f"/devices/{device_id}/alerts", json=alert_payload2)

    response = client.get("/devices/alerts")
    assert response.status_code == 200
    alerts = response.json()
    assert len(alerts) == 2
    assert alerts[0]["message"] == "Alert 1"
    assert alerts[1]["message"] == "Alert 2"


def test_alerts_persist_across_devices(client):
    payload1 = {"name": "Device-1", "device_type": "router"}
    payload2 = {"name": "Device-2", "device_type": "switch"}
    
    device1 = client.post("/devices", json=payload1).json()
    device2 = client.post("/devices", json=payload2).json()

    client.post(f"/devices/{device1['device_id']}/alerts", json={"message": "Alert from Device 1"})
    client.post(f"/devices/{device2['device_id']}/alerts", json={"message": "Alert from Device 2"})

    response = client.get("/devices/alerts")
    alerts = response.json()
    assert len(alerts) == 2
    assert alerts[0]["device_id"] == device1["device_id"]
    assert alerts[1]["device_id"] == device2["device_id"]


