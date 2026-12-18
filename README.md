# Device Management API

A modular FastAPI application for managing devices with clean separation of concerns.

## Project Structure

```
app/
├── __init__.py
├── main.py              # FastAPI application entry point
├── models.py            # Pydantic data models
├── events.py            # Event bus and event types
├── routes/
│   ├── __init__.py
│   └── devices.py       # API endpoint definitions
├── services/
│   ├── __init__.py
│   └── device_service.py    # Business logic layer
└── repositories/
    ├── __init__.py
    └── device_repository.py # Data access layer (in-memory)
```

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`

   - API documentation: `http://localhost:8000/docs`
   - Alternative docs: `http://localhost:8000/redoc`

## API Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /devices` - Create a new device
- `GET /devices` - List all devices
- `GET /devices/{device_id}` - Get a specific device
- `PUT /devices/{device_id}/status` - Update a device's status
- `DELETE /devices/{device_id}` - Delete a device
- `POST /devices/{device_id}/alerts` - Create an alert
- `GET /devices/alerts` - List all alerts

## Example Usage

Create a device:
```bash
curl -X POST http://localhost:8000/devices \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Router-1",
    "device_type": "router",
    "ip_address": "192.168.1.1"
  }'
```

List all devices:
```bash
curl http://localhost:8000/devices
```

## Testing

Run tests with pytest:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=app
```

## Architecture

- **Routes**: HTTP request handling and validation
- **Services**: Business logic and event publishing
- **Repositories**: Data access layer (currently in-memory)
- **Events**: Event-driven communication between layers
- **Models**: Pydantic schemas for request/response validation

No database, SQLAlchemy, or Docker - just pure Python with FastAPI.

#### 3. **VERIFICATION_CHECKLIST.md** ✅ (COMPREHENSIVE)
- **Length:** 10 minute read
- **Purpose:** Verification of all 6 aspects plus three-layer summary
- **Contains:**
  - Each file explained in detail
  - Request/response examples
  - Layer responsibilities breakdown
  - Endpoint summary table
  - **Best for:** Complete reference and proof of verification

---

## 🎯 Answers to Three Key Questions

### Question 1: WHERE DOES HTTP HANDLING OCCUR?
**Answer:** `app/main.py` - LAYER 1 (API/Routes)

**Three Endpoints:**
- `GET /health` (Lines 20-23) → HTTP 200 OK
- `POST /orders` (Lines 39-46) → HTTP 201 Created
- `GET /orders` (Lines 49-53) → HTTP 200 OK

**Key Features:**
- FastAPI decorators handle HTTP semantics
- Pydantic automatically validates request bodies
- Exception handling converts business errors to HTTP errors
- Response models automatically converted to JSON

---

### Question 2: WHERE DOES ORDER-TOTAL CALCULATION OCCUR?
**Answer:** `app/service.py` - LAYER 2 (Business Logic)

**Formula:** `total = round(quantity × item.price, 2)`

**Two Methods:**
- `create_order()` (Lines 36-62) → Calculates when creating
- `list_orders()` (Lines 64-80) → Recalculates when listing

**Example:** Quantity=1, Price=120.0 → Total=120.0 ✓

---

### Question 3: WHERE IS IN-MEMORY STORAGE?
**Answer:** `app/repository.py` - LAYER 3 (Data Access)

**Two Repositories:**
- **ItemRepository:** Stores items in `dict[int, Item]`
- **OrderRepository:** Stores orders in `List[Order]`

**Shared Instances:** Created once at startup in `main.py:13-16`, used by all requests

---

## 🏗️ Three-Layer Architecture

### LAYER 1: HTTP Routes (app/main.py)
- **Knows:** HTTP verbs, status codes, request/response formats
- **Does:** Listen for requests, validate, call services, handle errors, return JSON
- **Doesn't:** Calculate, store data, access repositories directly

### LAYER 2: Business Logic (app/service.py)
- **Knows:** Business domains, validation rules, prices, quantities
- **Does:** Validate rules, ⭐ **calculate totals**, orchestrate repositories
- **Doesn't:** Know about HTTP, storage mechanisms

### LAYER 3: Data Access (app/repository.py)
- **Knows:** Storage structure, ID management
- **Does:** Store/retrieve data in memory, assign sequential IDs
- **Doesn't:** Calculate, perform business logic, know about HTTP

---

## 📊 Data Flow: POST /orders

```
HTTP Request {item_id: 1, quantity: 1}
    ↓
[LAYER 1] Route validates & calls service
    ↓
[LAYER 2] Service:
├─ Retrieves item (price=120.0)
├─ Validates: item exists, quantity > 0
├─ ⭐ CALCULATES: total = round(1 × 120.0, 2) = 120.0
├─ Calls repository to save
    ↓
    [LAYER 3] Repository:
    ├─ Creates Order(order_id=1, qty=1)
    ├─ Stores in memory
    └─ Returns Order
    ↑
└─ Returns OrderResponse with calculated total
    ↓
[LAYER 1] Route returns HTTP 201 Created with OrderResponse JSON
    ↓
HTTP Response with total=120.0
```

---

## 🔗 Key Relationships

| Concern | Location | Layer |
|---------|----------|-------|
| HTTP handling | main.py | LAYER 1 |
| Validation | service.py + models.py | LAYER 2 + Models |
| **Calculations** | **service.py** | **LAYER 2** |
| **Storage** | **repository.py** | **LAYER 3** |
| Dependency injection | main.py:13-16 | LAYER 1 |
| Models/schemas | models.py | Shared |

---

## 🧪 Quick Test Examples

### Test 1: Health Check
```bash
curl http://127.0.0.1:8000/health
# Response: {"status":"ok"} [HTTP 200]
```

### Test 2: Create Order (with total calculation)
```bash
# First create an item:
curl -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Laptop","price":120.0}'
# Response: item with id=1

# Then create an order:
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"item_id":1,"quantity":1}'
# Response: {"order_id":1,"total":120.0,...} [HTTP 201]
```

### Test 3: List Orders (with recalculated totals)
```bash
curl http://127.0.0.1:8000/orders
# Response: [{"order_id":1,"total":120.0,...}] [HTTP 200]
```

### Test 4: Validation Error (qty=0)
```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"item_id":1,"quantity":0}'
# Response: Validation error [HTTP 422]
```

---

## 📁 File Locations Reference

| File | Lines | Purpose |
|------|-------|---------|
| `main.py` | 1-53 | HTTP routes (GET /health, POST /orders, GET /orders) |
| `main.py` | 13-16 | Shared repository instances |
| `service.py` | 36-62 | OrderService.create_order() with calculation |
| `service.py` | 64-80 | OrderService.list_orders() with recalculation |
| `repository.py` | 7-61 | ItemRepository (dict storage) |
| `repository.py` | 64-83 | OrderRepository (list storage) |
| `models.py` | 1-52 | Pydantic models for validation |

---

## ✅ Verification Status

- [x] HTTP handling identified (main.py, LAYER 1)
- [x] Calculation location identified (service.py, LAYER 2)
- [x] Storage location identified (repository.py, LAYER 3)
- [x] Three layers explained with clear responsibilities
- [x] Three endpoints documented (GET /health, POST /orders, GET /orders)
- [x] Data flows visualized
- [x] No code changes made (inspection only)

---

## 🚀 Server Status

- **Status:** ✅ Running
- **URL:** http://127.0.0.1:8000
- **Swagger UI:** http://127.0.0.1:8000/docs

---

## 📖 Reading Guide

**If you have 2 minutes:**
→ Read [QUICK_REFERENCE.md](./QUICK_REFERENCE.md)

**If you have 10 minutes:**
→ Read [CODE_INSPECTION_REPORT.md](./CODE_INSPECTION_REPORT.md)

**If you need complete reference:**
→ Read [VERIFICATION_CHECKLIST.md](./VERIFICATION_CHECKLIST.md)

**If you want everything:**
→ Read all three documents

---

## 🎓 Key Concepts Covered

- ✅ Layered architecture pattern
- ✅ Separation of concerns principle
- ✅ Dependency injection pattern
- ✅ Repository pattern for data access
- ✅ Pydantic validation
- ✅ FastAPI HTTP handling
- ✅ Exception handling and error responses
- ✅ In-memory storage with sequential IDs
- ✅ Order total calculation with rounding
- ✅ Request/response flow through layers

---

**Generated:** 2026-12-07  
**Status:** ✅ All aspects verified  
**Code Changes:** None (inspection only)
>>>>>>> origin/main
