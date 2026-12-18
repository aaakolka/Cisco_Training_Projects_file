import sqlite3
from contextlib import asynccontextmanager, closing
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


DATABASE_PATH = Path(__file__).with_name("employees.sqlite3")


def connect_to_database():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    with closing(connect_to_database()) as connection, connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                department TEXT NOT NULL,
                salary TEXT NOT NULL,
                location TEXT NOT NULL
            )
            """
        )
    yield


app = FastAPI(title="Employee Management API", lifespan=lifespan)


def employee_response(row: sqlite3.Row):
    employee = dict(row)
    employee["salary"] = Decimal(employee["salary"])
    return employee


@app.get("/employees")
def get_employees():
    with closing(connect_to_database()) as connection:
        rows = connection.execute("SELECT * FROM employees ORDER BY id").fetchall()
        return [employee_response(row) for row in rows]


class NewEmployee(BaseModel):
    name: str
    role: str
    department: str
    salary: Decimal
    location: str


@app.post("/employees", status_code=201)
def add_employee(employee: NewEmployee):
    with closing(connect_to_database()) as connection, connection:
        cursor = connection.execute(
            """
            INSERT INTO employees (name, role, department, salary, location)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                employee.name,
                employee.role,
                employee.department,
                str(employee.salary),
                employee.location,
            ),
        )
        return {"id": cursor.lastrowid}


@app.get("/employees/{employee_id}")
def get_employee(employee_id: int):
    with closing(connect_to_database()) as connection:
        employee = connection.execute(
            "SELECT * FROM employees WHERE id = ?", (employee_id,)
        ).fetchone()
        if employee is None:
            raise HTTPException(404, "Employee not found.")
        return employee_response(employee)


@app.put("/employees/{employee_id}", status_code=204)
def update_employee(employee_id: int, employee: NewEmployee):
    with closing(connect_to_database()) as connection, connection:
        cursor = connection.execute(
            """
            UPDATE employees SET name = ?, role = ?, department = ?,
                salary = ?, location = ? WHERE id = ?
            """,
            (
                employee.name,
                employee.role,
                employee.department,
                str(employee.salary),
                employee.location,
                employee_id,
            ),
        )
        if cursor.rowcount == 0:
            raise HTTPException(404, "Employee not found.")


@app.delete("/employees/{employee_id}", status_code=204)
def delete_employee(employee_id: int):
    with closing(connect_to_database()) as connection, connection:
        cursor = connection.execute("DELETE FROM employees WHERE id = ?", (employee_id,))
        if cursor.rowcount == 0:
            raise HTTPException(404, "Employee not found.")
