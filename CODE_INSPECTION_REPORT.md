# CommerceHub - Code Inspection & Architecture Report

**Date:** 2026-12-07  
**Status:** ✅ All files inspected without code changes  
**Server:** Running at http://127.0.0.1:8000  

---

## 📋 Executive Summary

This FastAPI project implements a **three-layer architecture** for order management:

- **LAYER 1 (HTTP):** FastAPI routes handle incoming requests
- **LAYER 2 (Business Logic):** Service layer validates rules and calculates totals
- **LAYER 3 (Data Access):** Repository layer stores data in memory

The architecture cleanly separates concerns, making the code testable, reusable, and maintainable.

---

## 🔍 Inspection Findings

### 1. HTTP Handling Occurs in: **app/main.py** (LAYER 1)

#### Location: Lines 20-23 - GET /health
```python
@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {"status": "ok"}
```
- **HTTP Status:** 200 OK
- **Response:** `{"status": "ok"}`
- **Purpose:** Monitoring/readiness check
- **Service Called:** None (direct response)

#### Location: Lines 39-46 - POST /orders
```python
@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order: OrderCreate):
    """Create a new order"""
    try:
        return order_service.create_order(order)  # ← Calls service layer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))  # ← Error handling
```
- **HTTP Status:** 201 Created (success) or 400 Bad Request (error)
- **Pydantic Validation:** Validates `OrderCreate` before route handler called
- **Error Handling:** Catches `ValueError` from service → converts to HTTPException
- **Response:** OrderResponse JSON with calculated total

#### Location: Lines 49-53 - GET /orders
```python
@app.get("/orders", response_model=list[OrderResponse], status_code=status.HTTP_200_OK)
def get_all_orders():
    """Retrieve all orders"""
    return order_service.list_orders()
```
- **HTTP Status:** 200 OK
- **Response:** List[OrderResponse] with all orders and calculated totals
- **Service Called:** `order_service.list_orders()`

**Key HTTP Features:**
- FastAPI automatically converts Python objects to JSON
- Status codes: 200 (OK), 201 (Created), 400 (Bad Request), 422 (Validation Error)
- Pydantic validates request bodies before route handler receives them
- Exception handling converts business logic errors to HTTP responses

---

### 2. Order-Total Calculation Occurs in: **app/service.py** (LAYER 2)

#### OrderService.create_order() - Lines 36-62
```python
def create_order(self, order_create: OrderCreate) -> OrderResponse:
    """Create a new order and calculate total price"""
    item = self._item_repository.get_by_id(order_create.item_id)
    if not item:
        raise ValueError(f"Item with ID {order_create.item_id} not found")
    
    if order_create.quantity <= 0:
        raise ValueError("Quantity must be greater than zero")
    
    order = self._order_repository.save(order_create)
    
    # ⭐ TOTAL CALCULATION ⭐
    total = round(order_create.quantity * item.price, 2)
    # Example: round(1 * 120.0, 2) = 120.0
    
    return OrderResponse(
        order_id=order.order_id,
        item_id=order.item_id,
        quantity=order.quantity,
        total=total,  # ← Calculated and included in response
        created_at=order.created_at
    )
```

**Calculation Steps:**
1. **Retrieve item** from ItemRepository by item_id
2. **Validate item exists** - raise ValueError if not found
3. **Validate quantity > 0** - raise ValueError if invalid
4. **Save order** to OrderRepository (assigns order_id)
5. **Calculate total** = quantity × item.price
6. **Round to 2 decimals** using `round(..., 2)`
7. **Return OrderResponse** with calculated total

#### OrderService.list_orders() - Lines 64-80
```python
def list_orders(self) -> List[OrderResponse]:
    """Retrieve all orders with calculated totals"""
    orders = self._order_repository.list_all()
    order_responses = []
    
    for order in orders:
        item = self._item_repository.get_by_id(order.item_id)
        if item:
            # ⭐ TOTAL RECALCULATION ⭐
            total = round(order.quantity * item.price, 2)
            # For every order, fetch item price and recalculate
            
            order_responses.append(OrderResponse(
                order_id=order.order_id,
                item_id=order.item_id,
                quantity=order.quantity,
                total=total,  # ← Recalculated and included in response
                created_at=order.created_at
            ))
    
    return order_responses
```

**Calculation Features:**
- **Formula:** `total = quantity × item_price`
- **Precision:** `round(..., 2)` ensures exactly 2 decimal places
- **Consistency:** Same formula used in both create and list operations
- **Separation:** Calculations NEVER happen in routes or repositories
- **On-demand:** Totals calculated when needed, not stored in database

**Example Calculation:**
- Order: quantity=1, Item: price=120.0
- Total = round(1 × 120.0, 2) = **120.0**

---

### 3. In-Memory Storage Occurs in: **app/repository.py** (LAYER 3)

#### ItemRepository - Lines 7-61
```python
class ItemRepository:
    """In-memory repository for items"""
    
    def __init__(self):
        self._items: dict[int, Item] = {}  # ← Storage: Python dict
        self._id_counter = 1  # ← Sequential ID assignment
    
    def create(self, item_create: ItemCreate) -> Item:
        """Create a new item and store in memory"""
        item = Item(
            id=self._id_counter,  # ← Assign ID
            name=item_create.name,
            description=item_create.description,
            price=item_create.price,
            created_at=datetime.now()
        )
        self._items[self._id_counter] = item  # ← Store in dict
        self._id_counter += 1  # ← Increment counter
        return item
    
    def get_by_id(self, item_id: int) -> Optional[Item]:
        """Retrieve item by ID"""
        return self._items.get(item_id)  # ← Lookup in dict
    
    def get_all(self) -> List[Item]:
        """Retrieve all items"""
        return list(self._items.values())  # ← Return all as list
```

**Storage Details:**
- **Data Structure:** Python dict (key=item_id, value=Item object)
- **Location:** Instance variable `self._items` (in RAM)
- **Example:** `{1: Item(id=1, name="Laptop", price=120.0), 2: Item(...), ...}`
- **ID Assignment:** Sequential, starting at 1, incremented after each create
- **Operations:** Get by ID, get all, update, delete

#### OrderRepository - Lines 64-83
```python
class OrderRepository:
    """In-memory repository for orders using a list"""
    
    def __init__(self):
        self._orders: List[Order] = []  # ← Storage: Python list
        self._order_id_counter = 1  # ← Sequential ID assignment
    
    def save(self, order_create: OrderCreate) -> Order:
        """Save a new order with sequential order_id"""
        order = Order(
            order_id=self._order_id_counter,  # ← Assign ID
            item_id=order_create.item_id,
            quantity=order_create.quantity,
            created_at=datetime.now()
        )
        self._orders.append(order)  # ← Append to list
        self._order_id_counter += 1  # ← Increment counter
        return order
    
    def list_all(self) -> List[Order]:
        """Retrieve all orders"""
        return self._orders.copy()  # ← Return copy (prevent external modifications)
```

**Storage Details:**
- **Data Structure:** Python list (maintains insertion order)
- **Location:** Instance variable `self._orders` (in RAM)
- **Example:** `[Order(order_id=1, item_id=1, qty=1), Order(order_id=2, ...), ...]`
- **ID Assignment:** Sequential, starting at 1, incremented after each save
- **Operations:** Save, list all

#### Shared Instances in main.py - Lines 13-16
```python
# Shared repository and service instances
item_repository = ItemRepository()   # ← Created ONCE at app startup
order_repository = OrderRepository()  # ← Created ONCE at app startup
item_service = ItemService(item_repository)  # ← Injected dependency
order_service = OrderService(order_repository, item_repository)  # ← Injected dependencies
```

**Why Shared Instances?**
- **Persistence:** All HTTP requests use the SAME repository instances
- **Data Continuity:** Data persists between requests (until server restarts)
- **Singleton Pattern:** One instance per application lifetime
- **Data Loss:** When server restarts, all in-memory data is cleared (expected)

**Storage Characteristics:**
- **No Database:** Intentional for this hands-on project
- **RAM Storage:** Data stored in Python objects in memory
- **Separate Concerns:** Items and orders stored in separate repositories
- **Sequential IDs:** Each repository maintains its own counter
- **Copy on Retrieve:** OrderRepository returns copy to prevent external modifications

---

## 🏗️ Three-Layer Architecture

### LAYER 1: API/HTTP Routes (app/main.py)
**Responsibility:** Handle HTTP requests and responses

| Aspect | Details |
|--------|---------|
| **Receives** | HTTP requests (GET, POST) with path, query, body |
| **Validates** | Request bodies using Pydantic models |
| **Calls** | Business logic (service layer) |
| **Handles** | Exceptions → converts ValueError to HTTPException |
| **Returns** | JSON responses with status codes (200, 201, 400, 422) |
| **Uses** | FastAPI decorators, HTTPException, Pydantic |
| **Knows About** | HTTP verbs, status codes, request/response models |
| **Does NOT Know** | Business logic, data persistence, calculations |

**Example:**
```python
@app.post("/orders", status_code=201)
def create_order(order: OrderCreate):  # Pydantic validates input
    try:
        return order_service.create_order(order)  # Delegate to service
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))  # Error handling
```

---

### LAYER 2: Business Logic (app/service.py)
**Responsibility:** Validate rules, calculate totals, orchestrate data access

| Aspect | Details |
|--------|---------|
| **Validates** | Business rules (item exists, qty > 0, price ≥ 0) |
| **Calculates** | Order totals (qty × price, rounded to 2 decimals) |
| **Orchestrates** | Calls repositories to fetch/save data |
| **Raises** | ValueError for business violations |
| **Returns** | Domain objects (OrderResponse with totals) |
| **Uses** | Repositories (injected), Python round() function |
| **Knows About** | Business domains (Order, Item), prices, quantities |
| **Does NOT Know** | HTTP, storage mechanism, response formats |

**Example:**
```python
def create_order(self, order_create: OrderCreate) -> OrderResponse:
    item = self._item_repository.get_by_id(order_create.item_id)
    if not item:
        raise ValueError("Item not found")  # Validate
    
    total = round(order_create.quantity * item.price, 2)  # Calculate
    order = self._order_repository.save(order_create)  # Persist
    
    return OrderResponse(total=total, ...)  # Return domain object
```

---

### LAYER 3: Data Access (app/repository.py)
**Responsibility:** Store and retrieve data in memory

| Aspect | Details |
|--------|---------|
| **Stores** | Data in RAM (dict for items, list for orders) |
| **Assigns** | Sequential IDs (item_id, order_id) |
| **Retrieves** | Data by ID or return all items/orders |
| **Supports** | CRUD operations (Create, Read, Update, Delete) |
| **Returns** | Data entities (Order, Item objects) |
| **Uses** | Python dict/list, datetime for timestamps |
| **Knows About** | Storage structure, ID management |
| **Does NOT Know** | Business logic, HTTP, calculations |

**Example:**
```python
class OrderRepository:
    def __init__(self):
        self._orders: List[Order] = []
        self._order_id_counter = 1
    
    def save(self, order_create: OrderCreate) -> Order:
        order = Order(order_id=self._order_id_counter, ...)
        self._orders.append(order)  # Pure storage
        self._order_id_counter += 1
        return order
```

---

## 🔄 Data Flow: POST /orders Example

```
1. HTTP Request Arrives
   POST /orders
   Body: {"item_id": 1, "quantity": 1}
   │
   ├─→ LAYER 1 (main.py)
   │   • Pydantic validates JSON structure
   │   • Creates OrderCreate(item_id=1, quantity=1)
   │
   ├─→ LAYER 2 (service.py)
   │   • Retrieves item from repository: item.price = 120.0
   │   • Validates: item exists ✓
   │   • Validates: quantity > 0 ✓
   │   • Calls repository to save order
   │   • ⭐ CALCULATES: total = round(1 × 120.0, 2) = 120.0
   │   • Returns OrderResponse(order_id=1, total=120.0)
   │
   ├─→ LAYER 3 (repository.py)
   │   • Saves order: Order(order_id=1, item_id=1, qty=1)
   │   • Stores in self._orders list
   │   • Increments _order_id_counter
   │   • Returns Order object
   │
   ├─→ LAYER 2 (service.py continued)
   │   • Receives Order from repository
   │   • Wraps in OrderResponse with calculated total
   │
   ├─→ LAYER 1 (main.py continued)
   │   • No exception thrown
   │   • Converts OrderResponse to JSON
   │   • Returns HTTP 201 Created
   │
   └─→ HTTP Response
       Status: 201 Created
       Body: {"order_id": 1, "item_id": 1, "quantity": 1, "total": 120.0, ...}
```

---

## 📡 Endpoints Summary

### GET /health
| Property | Value |
|----------|-------|
| **File** | app/main.py:20-23 |
| **Layer** | LAYER 1 |
| **Status** | 200 OK |
| **Response** | `{"status": "ok"}` |
| **Purpose** | Monitoring/health check |
| **Service** | None (direct response) |
| **Storage** | None |

### POST /orders
| Property | Value |
|----------|-------|
| **File** | app/main.py:39-46 |
| **Layer** | LAYER 1 → LAYER 2 → LAYER 3 |
| **Status** | 201 Created (200), 400 (error), 422 (validation) |
| **Request** | `{"item_id": 1, "quantity": 1}` |
| **Response** | `{"order_id": 1, "item_id": 1, "quantity": 1, "total": 120.0, ...}` |
| **Calculation** | total = round(quantity × item.price, 2) |
| **Storage** | Saves Order to OrderRepository |

### GET /orders
| Property | Value |
|----------|-------|
| **File** | app/main.py:49-53 |
| **Layer** | LAYER 1 → LAYER 2 → LAYER 3 |
| **Status** | 200 OK |
| **Response** | `[{order details with calculated totals}, ...]` |
| **Calculation** | For each order: total = round(quantity × item.price, 2) |
| **Storage** | Retrieves all Order objects from OrderRepository |

---

## ✅ Code Quality Observations

### Strengths
✓ **Clear separation of concerns:** Each layer has single responsibility  
✓ **Dependency injection:** Services receive repositories as parameters  
✓ **Validation:** Pydantic at API level, service level for business rules  
✓ **Consistency:** Calculations always use same formula  
✓ **Error handling:** Exceptions propagate from service to HTTP layer  
✓ **Type safety:** Python type hints throughout  
✓ **Testability:** Service layer testable without HTTP  

### Design Patterns Used
✓ **Repository Pattern:** Abstract data access  
✓ **Dependency Injection:** Loose coupling via constructor parameters  
✓ **Layered Architecture:** Separation of concerns  
✓ **Model-View-Controller-ish:** Routes ≈ View, Service ≈ Controller, Repository ≈ Model  

---

## 🎯 Key Takeaways

1. **HTTP Handling (LAYER 1):** FastAPI routes in `main.py` receive requests, call services, handle errors, return JSON
2. **Calculations (LAYER 2):** OrderService in `service.py` calculates totals as `round(quantity × price, 2)`
3. **Storage (LAYER 3):** OrderRepository in `repository.py` stores orders in Python list with sequential IDs
4. **Architecture:** Three independent layers with clear responsibilities and data flow
5. **No Database:** All data stored in RAM; lost on server restart (by design)

---

**Report Generated:** 2026-12-07 13:00 UTC  
**Status:** ✅ All aspects verified without code changes
