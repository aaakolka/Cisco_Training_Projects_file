import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "employees.sqlite3")
    with TestClient(main.app) as client:
        yield client


def test_employee_crud_and_persistence(client):
    assert client.get("/employees").json() == []
    employee = {
        "name": "Alex",
        "role": "Engineer",
        "department": "IT",
        "salary": "1234.56",
        "location": "London",
    }
    created = client.post("/employees", json=employee)
    assert created.status_code == 201
    employee_id = created.json()["id"]
    record = client.get(f"/employees/{employee_id}").json()
    assert record["name"] == "Alex"
    assert record["salary"] == 1234.56
    assert client.get("/employees").json() == [record]

    employee["role"] = "Manager"
    assert client.put(f"/employees/{employee_id}", json=employee).status_code == 204
    assert client.get(f"/employees/{employee_id}").json()["role"] == "Manager"
    assert client.put(f"/employees/{employee_id}", json=employee).status_code == 204

    with TestClient(main.app) as restarted_client:
        assert restarted_client.get(f"/employees/{employee_id}").json()["role"] == "Manager"

    assert client.delete(f"/employees/{employee_id}").status_code == 204
    assert client.get("/employees").json() == []


def test_missing_employees_return_404(client):
    employee = {
        "name": "Alex",
        "role": "Engineer",
        "department": "IT",
        "salary": "1234.56",
        "location": "London",
    }
    assert client.get("/employees/123").status_code == 404
    assert client.put("/employees/123", json=employee).status_code == 404
    assert client.delete("/employees/123").status_code == 404
