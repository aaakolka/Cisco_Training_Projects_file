# CommerceHub - Quick Reference Card

## 🎯 Three Questions Answered

### Question 1: WHERE DOES HTTP HANDLING OCCUR?
**Answer:** `app/main.py` - LAYER 1

| Endpoint | File | Lines | Status | Purpose |
|----------|------|-------|--------|---------|
| `GET /health` | main.py | 20-23 | 200 OK | Health check |
| `POST /orders` | main.py | 39-46 | 201 Created | Create order with total calculation |
| `GET /orders` | main.py | 49-53 | 200 OK | List all orders with totals |

**Key Methods:**
- `@app.get()` and `@app.post()` decorators
- Pydantic validation (automatic)
- Exception handling (ValueError → HTTPException)
- JSON response conversion (automatic)

---

### Question 2: WHERE DOES ORDER-TOTAL CALCULATION OCCUR?
**Answer:** `app/service.py` - LAYER 2

**Formula:** `total = round(quantity × item.price, 2)`

**Two Calculation Methods:**

#### 1. `OrderService.create_order()` (Lines 36-62)
```python
# Step 1: Get item from repository
item = self._item_repository.get_by_id(order_create.item_id)

# Step 2: Calculate total
total = round(order_create.quantity * item.price, 2)

# Step 3: Return with calculated total
return OrderResponse(total=total, ...)
```

#### 2. `OrderService.list_orders()` (Lines 64-80)
```python
# For each stored order:
for order in orders:
    item = self._item_repository.get_by_id(order.item_id)
    # Recalculate total
    total = round(order.quantity * item.price, 2)
    # Return with recalculated total
    order_responses.append(OrderResponse(total=total, ...))
```

**Example:** 
- Quantity: 1, Price: 120.0
- Total: round(1 × 120.0, 2) = **120.0**

---

### Question 3: WHERE IS IN-MEMORY STORAGE?
**Answer:** `app/repository.py` - LAYER 3

**ItemRepository:**
- **Storage:** `self._items: dict[int, Item] = {}`
- **Example:** `{1: Item(id=1, name="Laptop", price=120.0), ...}`
- **ID Counter:** `self._id_counter` (starts at 1)

**OrderRepository:**
- **Storage:** `self._orders: List[Order] = []`
- **Example:** `[Order(order_id=1, item_id=1, qty=1), ...]`
- **ID Counter:** `self._order_id_counter` (starts at 1)

**Shared Instances (main.py:13-16):**
```python
item_repository = ItemRepository()      # Created once
order_repository = OrderRepository()    # Created once
```

---

## 🏗️ Three Layers at a Glance

### LAYER 1: API Routes (`app/main.py`)
```
Receives HTTP → Validates → Calls Service → Handles Errors → Returns JSON
```
**Knows:** HTTP verbs, status codes, request/response models  
**Doesn't Know:** Business logic, calculations, storage

### LAYER 2: Business Logic (`app/service.py`)
```
Validates Rules → ⭐ Calculates Total ⭐ → Calls Repository → Returns Domain Object
```
**Knows:** Business domains, validation, calculations  
**Doesn't Know:** HTTP, storage mechanism

### LAYER 3: Data Access (`app/repository.py`)
```
Stores Data → Assigns IDs → Retrieves Data → Returns Entities
```
**Knows:** Storage structure, ID management  
**Doesn't Know:** Business logic, HTTP, calculations

---

## 📡 Request/Response Flows

### GET /health
```
Request:  GET /health
↓
LAYER 1:  Direct response (no service/storage call)
↓
Response: HTTP 200 OK
          {"status": "ok"}
```

### POST /orders
```
Request:  POST /orders
          {"item_id": 1, "quantity": 1}
↓
LAYER 1:  Validate & call service
↓
LAYER 2:  OrderService.create_order()
          • Get item price (120.0)
          • Calculate: total = 1 × 120.0 = 120.0 ⭐
↓
LAYER 3:  Save order, assign order_id=1
↓
Response: HTTP 201 Created
          {
            "order_id": 1,
            "item_id": 1,
            "quantity": 1,
            "total": 120.0,     ← CALCULATED ⭐
            "created_at": "..."
          }
```

### GET /orders
```
Request:  GET /orders
↓
LAYER 1:  Call service
↓
LAYER 2:  OrderService.list_orders()
          For each order:
          • Get stored order
          • Look up item price
          • Recalculate: total = qty × price ⭐
          • Build OrderResponse with total
↓
LAYER 3:  Retrieve all orders from storage
↓
Response: HTTP 200 OK
          [
            {
              "order_id": 1,
              "total": 120.0,     ← RECALCULATED ⭐
              ...
            }
          ]
```

---

## 🔄 Data Flow: "POST /orders" Example

```
HTTP Request
    ↓
[LAYER 1] main.py: create_order() route
├─ Pydantic validates: quantity > 0 ✓
├─ Call order_service.create_order(order)
    ↓
[LAYER 2] service.py: OrderService.create_order()
├─ Get item: item = item_repository.get_by_id(1)
├─ Validate: item exists ✓
├─ Validate: quantity > 0 ✓
├─ Call repository: order = order_repository.save(order_create)
│   ↓
│   [LAYER 3] repository.py: OrderRepository.save()
│   ├─ Create: Order(order_id=1, item_id=1, qty=1)
│   ├─ Store: append to self._orders list
│   ├─ Increment counter: _order_id_counter = 2
│   └─ Return: Order object
│   ↑
├─ ⭐ Calculate: total = round(1 × 120.0, 2) = 120.0
├─ Build: OrderResponse(total=120.0, ...)
├─ Return: OrderResponse to route
    ↓
[LAYER 1] main.py: create_order() route (continued)
├─ No exception thrown
├─ Convert to JSON
├─ Return: HTTP 201 Created with OrderResponse body
    ↓
HTTP Response
```

---

## 🧪 Testing Quick Commands

### Health Check
```bash
curl http://127.0.0.1:8000/health
# Response: {"status":"ok"}
```

### Create Item
```bash
curl -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Laptop","price":120.0}'
# Response: {"id":1,"name":"Laptop","price":120.0,...}
```

### Create Order
```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"item_id":1,"quantity":1}'
# Response: {"order_id":1,"item_id":1,"quantity":1,"total":120.0,...}
```

### List Orders
```bash
curl http://127.0.0.1:8000/orders
# Response: [{"order_id":1,"total":120.0,...}]
```

### Test Invalid Quantity (422)
```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"item_id":1,"quantity":0}'
# Response: HTTP 422 - Validation Error
```

---

## 📁 File Structure

```
app/
├── __init__.py          (empty package initializer)
├── main.py              (LAYER 1 - HTTP routes)
├── service.py           (LAYER 2 - business logic & calculations)
├── repository.py        (LAYER 3 - in-memory storage)
└── models.py            (Pydantic models for validation)

requirements.txt         (fastapi, uvicorn, pydantic)
```

---

## 🎓 Key Concepts

| Concept | Location | Purpose |
|---------|----------|---------|
| **HTTP Handling** | main.py (LAYER 1) | Listen, validate, respond |
| **Calculation** | service.py (LAYER 2) | `total = qty × price` |
| **Storage** | repository.py (LAYER 3) | Dict + List in RAM |
| **Validation** | models.py + service.py | Pydantic + business rules |
| **Dependency Injection** | main.py:13-16 | Repositories injected into services |
| **Separation of Concerns** | All 3 layers | Each layer has one job |

---

## ✅ Verification Checklist

- [x] HTTP handling in main.py (LAYER 1)
- [x] Order-total calculation in service.py (LAYER 2)  
- [x] In-memory storage in repository.py (LAYER 3)
- [x] Three distinct layers with clear responsibilities
- [x] GET /health returns HTTP 200
- [x] POST /orders returns HTTP 201 with total=120.0
- [x] GET /orders returns HTTP 200 with orders and totals
- [x] Quantity 0 returns HTTP 422 (Pydantic validation)

---

**Server Status:** ✅ Running at http://127.0.0.1:8000  
**Swagger UI:** http://127.0.0.1:8000/docs  
**Documents:** VERIFICATION_CHECKLIST.md, CODE_INSPECTION_REPORT.md
