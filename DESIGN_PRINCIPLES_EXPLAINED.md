# HANDSON 02 - Design Principles & Patterns Explained

## Part 1: SRP, Dependency Inversion & Repository Pattern

### 1. Single Responsibility Principle (SRP)

**Definition:** Each class should have one reason to change. Each layer handles a single responsibility.

#### How it's Applied:

**Layer 1: HTTP Layer (main.py)**
- **Single Responsibility:** Handle HTTP requests/responses
- **What it does:**
  - Receives HTTP requests (POST /orders)
  - Parses JSON into OrderCreate model
  - Calls service layer
  - Returns OrderResponse with HTTP status codes
- **What it does NOT do:**
  - Calculate totals ❌
  - Manage data storage ❌
  - Business logic ❌

```python
@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order: OrderCreate, service: OrderService = Depends(get_order_service)):
    """Create a new order"""
    try:
        return service.create_order(order)  # Delegates to service
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

**Layer 2: Service Layer (service.py)**
- **Single Responsibility:** Implement business logic and calculations
- **What it does:**
  - Validate item existence
  - Calculate order totals (quantity × price)
  - Coordinate between HTTP and Repository layers
  - Transform data (Order → OrderResponse)
- **What it does NOT do:**
  - Handle HTTP requests ❌
  - Store data directly ❌
  - Return HTTP responses ❌

```python
class OrderService:
    def create_order(self, order_create: OrderCreate) -> OrderResponse:
        item = self._item_repository.get_by_id(order_create.item_id)
        if not item:
            raise ValueError(f"Item with ID {order_create.item_id} not found")  # Validation
        
        order = self._order_repository.save(order_create)  # Delegates to repository
        total = self.calculate_total(order_create.quantity, item.price)  # Calculation
        
        return OrderResponse(...)  # Transforms to response model
```

**Layer 3: Repository Layer (repository.py)**
- **Single Responsibility:** Manage data persistence
- **What it does:**
  - Store orders in memory (InMemoryOrderRepository)
  - Generate sequential order IDs
  - Retrieve orders
  - Provide consistent data access interface
- **What it does NOT do:**
  - Calculate anything ❌
  - Handle HTTP requests ❌
  - Apply business rules ❌

```python
class InMemoryOrderRepository:
    def save(self, order_create: OrderCreate) -> Order:
        order = Order(
            order_id=self._order_id_counter,  # Sequential ID
            item_id=order_create.item_id,
            quantity=order_create.quantity,
            created_at=datetime.now()
        )
        self._orders.append(order)
        self._order_id_counter += 1
        return order
```

**Why SRP Matters:**
- ✅ **Easy to change:** Modify calculations without touching HTTP or storage code
- ✅ **Easy to test:** Each layer tested independently
- ✅ **Easy to extend:** Add new storage (database) without changing business logic

---

### 2. Dependency Inversion Principle (DIP)

**Definition:** Depend on abstractions, not concrete implementations.

**Principle:** High-level modules should not depend on low-level modules. Both should depend on abstractions.

#### How it's Applied:

**What NOT to do (Tight Coupling):**
```python
# BAD: Service depends on concrete implementation
class OrderService:
    def __init__(self):
        self._order_repository = InMemoryOrderRepository()  # ❌ Tightly coupled
        self._item_repository = ItemRepository()  # ❌ Tightly coupled
```

**What we DO (Loose Coupling):**
```python
# GOOD: Service depends on abstraction (Protocol)
class OrderService:
    def __init__(self, order_repository: OrderRepository, item_repository: ItemRepository):
        # OrderRepository is a Protocol (interface), not a concrete class
        self._order_repository = order_repository  # ✅ Type is an abstraction
        self._item_repository = item_repository  # ✅ Type is an abstraction
```

**The Protocol (Interface):**
```python
class OrderRepository(Protocol):
    """Protocol (interface) for order repositories"""
    
    def save(self, order_create: OrderCreate) -> Order:
        """Save a new order and return it with assigned order_id"""
        ...
    
    def list_all(self) -> List[Order]:
        """Retrieve all orders"""
        ...
```

**The Concrete Implementation:**
```python
class InMemoryOrderRepository:
    """In-memory repository for orders using a list"""
    
    def save(self, order_create: OrderCreate) -> Order:
        order = Order(order_id=self._order_id_counter, ...)
        self._orders.append(order)
        self._order_id_counter += 1
        return order
    
    def list_all(self) -> List[Order]:
        return self._orders.copy()
```

**Dependency Flow:**
```
OrderService depends on OrderRepository (Protocol/abstraction)
                        ↓
                   (not on)
                        ↓
            InMemoryOrderRepository (concrete)
```

**How Dependencies are Provided:**
```python
# In main.py - Dependency Injection
_order_repository = InMemoryOrderRepository()  # Concrete
_order_service = OrderService(_order_repository, _item_repository)  # Inject abstraction

def get_order_service() -> OrderService:
    return _order_service

@app.post("/orders")
def create_order(order: OrderCreate, service: OrderService = Depends(get_order_service)):
    return service.create_order(order)
```

**Why DIP Matters:**
- ✅ **Easy to swap:** Replace InMemoryOrderRepository with DatabaseOrderRepository without changing OrderService
- ✅ **Easy to test:** Inject mock OrderRepository for testing
- ✅ **Loose coupling:** Service doesn't know or care about implementation details

---

### 3. Repository Pattern

**Definition:** Encapsulates data access logic. Provides a clean interface for data operations, hiding storage details.

#### How it's Applied:

**What it Abstracts:**
- Where data is stored (memory, database, file, cloud)
- How data is stored (list, dictionary, SQL, NoSQL)
- How data is retrieved and manipulated

**Interface (OrderRepository Protocol):**
```python
class OrderRepository(Protocol):
    def save(self, order_create: OrderCreate) -> Order:
        """Persist an order"""
        ...
    
    def list_all(self) -> List[Order]:
        """Retrieve all orders"""
        ...
```

**Concrete Implementation (InMemoryOrderRepository):**
```python
class InMemoryOrderRepository:
    def __init__(self):
        self._orders: List[Order] = []  # Storage mechanism: list
        self._order_id_counter = 1       # ID generation

    def save(self, order_create: OrderCreate) -> Order:
        # Implementation detail: append to list
        order = Order(order_id=self._order_id_counter, ...)
        self._orders.append(order)
        self._order_id_counter += 1
        return order

    def list_all(self) -> List[Order]:
        return self._orders.copy()  # Safe copy
```

**How OrderService Uses It (Doesn't Know HOW):**
```python
class OrderService:
    def __init__(self, order_repository: OrderRepository, item_repository: ItemRepository):
        self._order_repository = order_repository  # Only knows interface
    
    def create_order(self, order_create: OrderCreate) -> OrderResponse:
        order = self._order_repository.save(order_create)  # Calls interface method
        # Service doesn't care:
        # - Is it in-memory list? ✓
        # - Is it in a database? ✓
        # - Is it on a cloud service? ✓
        return OrderResponse(...)
```

**Benefits:**
- ✅ **Abstraction:** Business logic doesn't depend on storage technology
- ✅ **Encapsulation:** Storage details hidden from service
- ✅ **Testability:** Easy to inject mock repository with same interface

---

## Part 2: POST /orders Request Flow Trace

### Complete Request Trace

**User Request:** `POST /orders {"item_id": 1, "quantity": 2}`

---

### Step 1: HTTP Layer (main.py:48-52)

**File:** `app/main.py` (lines 48-52)

```python
@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, tags=["Orders"])
def create_order(order: OrderCreate, service: OrderService = Depends(get_order_service)):
    """Create a new order"""
    try:
        return service.create_order(order)  # ← Delegates to service
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

**What Happens:**

1. **Request Parsing** (Automatic by FastAPI/Pydantic)
   - JSON: `{"item_id": 1, "quantity": 2}`
   - Pydantic validates: quantity must be > 0 (from OrderCreate model)
   - Creates: `OrderCreate(item_id=1, quantity=2)` object

2. **Dependency Injection** (FastAPI Depends)
   - Calls: `get_order_service()` function
   - Returns: `_order_service` singleton instance
   - Injects as: `service` parameter

3. **Handler Execution**
   - Receives: `order = OrderCreate(item_id=1, quantity=2)`
   - Receives: `service = OrderService` instance
   - **Calls:** `service.create_order(order)` ← Passes to service layer

4. **Response Preparation**
   - Service returns: `OrderResponse` object
   - FastAPI converts to: JSON
   - Returns with: HTTP 201 Created status code

**Output (HTTP 201):**
```json
{
  "order_id": 1,
  "item_id": 1,
  "quantity": 2,
  "total": 100.0,
  "created_at": "2026-12-07T14:37:57.996+05:30"
}
```

---

### Step 2: Service Layer (service.py:49-68)

**File:** `app/service.py` (lines 49-68)

```python
def create_order(self, order_create: OrderCreate) -> OrderResponse:
    """Create a new order and calculate total price"""
    
    # 1. Validate item exists
    item = self._item_repository.get_by_id(order_create.item_id)  # ← Calls repository
    if not item:
        raise ValueError(f"Item with ID {order_create.item_id} not found")
    
    # 2. Business rule validation
    if order_create.quantity <= 0:
        raise ValueError("Quantity must be greater than zero")
    
    # 3. Persist order
    order = self._order_repository.save(order_create)  # ← Calls repository
    
    # 4. Calculate total (business logic)
    total = self.calculate_total(order_create.quantity, item.price)  # ← Calculation
    
    # 5. Transform to response
    return OrderResponse(
        order_id=order.order_id,
        item_id=order.item_id,
        quantity=order.quantity,
        total=total,
        created_at=order.created_at
    )
```

**What Happens:**

1. **Item Validation** (line 51-54)
   - Input: `order_create.item_id = 1`
   - Calls: `self._item_repository.get_by_id(1)` ← Goes to repository
   - Receives: `Item(id=1, name="Notebook", price=50.0, ...)`
   - Validates: Item exists (not None)

2. **Quantity Validation** (line 56-57)
   - Input: `order_create.quantity = 2`
   - Checks: `2 > 0` ✓ (passes)
   - If qty=0: Would raise ValueError → HTTP handler converts to 422

3. **Order Persistence** (line 59)
   - Input: `OrderCreate(item_id=1, quantity=2)`
   - Calls: `self._order_repository.save(order_create)` ← Goes to repository
   - Receives: `Order(order_id=1, item_id=1, quantity=2, created_at=...)`
   - Note: Repository assigned order_id=1 (sequential)

4. **Total Calculation** (line 62)
   - Input: `quantity=2, unit_price=50.0`
   - Calls: `self.calculate_total(2, 50.0)`
   - Calculation: `round(2 * 50.0, 2) = 100.0`
   - Returns: `100.0`

5. **Response Transformation** (line 64-69)
   - Creates: `OrderResponse` with all fields
   - Returns: `OrderResponse(order_id=1, item_id=1, quantity=2, total=100.0, created_at=...)`
   - Note: `total` is calculated on-the-fly (not stored in Order)

**Output:**
```
OrderResponse(order_id=1, item_id=1, quantity=2, total=100.0, created_at=...)
```

---

### Step 3: Repository Layer (repository.py:69-83)

**File:** `app/repository.py` (lines 69-83)

**Two Repository Calls:**

#### Call 1: Get Item (line 51 in service.py)

```python
def get_by_id(self, item_id: int) -> Optional[Item]:
    """Retrieve item by ID"""
    return self._items.get(item_id)  # ← From in-memory dict
```

**What Happens:**
- Input: `item_id = 1`
- Storage: `self._items = {1: Item(id=1, name="Notebook", price=50.0, ...)}`
- Returns: `Item(id=1, name="Notebook", price=50.0, ...)`
- Storage mechanism: Dictionary lookup (O(1) complexity)

#### Call 2: Save Order (line 59 in service.py)

```python
def save(self, order_create: OrderCreate) -> Order:
    """Save a new order with sequential order_id"""
    order = Order(
        order_id=self._order_id_counter,  # Sequential ID: 1
        item_id=order_create.item_id,     # 1
        quantity=order_create.quantity,   # 2
        created_at=datetime.now()         # Timestamp
    )
    self._orders.append(order)             # ← Add to list
    self._order_id_counter += 1            # ← Increment counter (1 → 2)
    return order
```

**What Happens:**
- Input: `OrderCreate(item_id=1, quantity=2)`
- Creates: `Order(order_id=1, item_id=1, quantity=2, created_at=...)`
- Storage: `self._orders = [Order(...)]` (append to list)
- Next ID: `self._order_id_counter = 2` (for next order)
- Returns: `Order(order_id=1, ...)`
- Storage mechanism: List append + counter

**State After Save:**
```python
self._orders = [
    Order(order_id=1, item_id=1, quantity=2, created_at=...),
    # More orders...
]
self._order_id_counter = 2  # Next order gets id=2
```

---

### Complete Flow Diagram

```
HTTP Request: POST /orders {item_id: 1, quantity: 2}
       ↓
[main.py:48-52] - HTTP Handler
   - Parses JSON → OrderCreate
   - Injects OrderService
   - Calls: service.create_order(order)
       ↓
[service.py:49-68] - Business Logic
   Step 1: Validate item exists
   - Calls: repository.get_by_id(1)
       ↓
       [repository.py:12-15] - ItemRepository
       - Looks up: self._items[1]
       - Returns: Item(id=1, name="Notebook", price=50.0)
       ↓
   Step 2: Validate quantity > 0
   - Checks: 2 > 0 ✓
       ↓
   Step 3: Save order
   - Calls: order_repository.save(order_create)
       ↓
       [repository.py:69-83] - InMemoryOrderRepository
       - Creates: Order(order_id=1, item_id=1, qty=2)
       - Stores: self._orders.append(order)
       - Increments: order_id_counter = 2
       - Returns: Order(order_id=1, ...)
       ↓
   Step 4: Calculate total
   - Calls: calculate_total(2, 50.0)
   - Returns: 100.0
       ↓
   Step 5: Transform to response
   - Returns: OrderResponse(order_id=1, item_id=1, qty=2, total=100.0)
       ↓
[main.py:48-52] - HTTP Handler
   - Receives: OrderResponse
   - Converts to JSON
   - Returns: HTTP 201 Created
       ↓
HTTP Response: 201 Created
{
  "order_id": 1,
  "item_id": 1,
  "quantity": 2,
  "total": 100.0,
  "created_at": "2026-12-07T14:37:57.996+05:30"
}
```

---

### Key Points in Flow

| Step | Location | Responsibility | Input | Output |
|------|----------|-----------------|-------|--------|
| 1 | HTTP Handler | Receive & parse | JSON | OrderCreate |
| 2 | Service | Validate item | item_id=1 | Item found |
| 3 | Service | Validate qty | qty=2 | Valid |
| 4 | Service | Persist | OrderCreate | Order(id=1) |
| 5 | Service | Calculate | qty=2, price=50 | total=100.0 |
| 6 | Service | Transform | Order | OrderResponse |
| 7 | HTTP Handler | Respond | OrderResponse | HTTP 201 |

---

## Part 3: Two Practical Benefits (Without Code Changes)

### Benefit 1: Testing Becomes Easy

**Scenario:** Test OrderService without touching HTTP or database

**Currently (with Protocol pattern):**
```python
# Test file can inject a mock repository
class MockOrderRepository:
    def save(self, order_create):
        return Order(order_id=999, ...)  # Fixed for testing
    
    def list_all(self):
        return [Order(...), Order(...)]

# Test OrderService with mock
def test_order_service():
    mock_repo = MockOrderRepository()
    item_repo = ItemRepository()
    service = OrderService(mock_repo, item_repo)
    
    result = service.create_order(OrderCreate(item_id=1, qty=2))
    assert result.order_id == 999  # Predictable
    assert result.total == 100.0
```

**Why this works:**
- OrderService depends on OrderRepository Protocol (abstraction)
- OrderService doesn't care if it's InMemoryOrderRepository or MockOrderRepository
- Same interface = can inject anything
- Tests are fast, isolated, deterministic

**Without this (tightly coupled):**
```python
# BAD: Service creates its own repository
class OrderService:
    def __init__(self):
        self._order_repository = InMemoryOrderRepository()  # ❌ Can't inject mock
```
- Tests would use real storage
- Tests would be slow and interdependent
- Can't control the data predictably

---

### Benefit 2: Swapping Implementations Has Zero Impact on Business Logic

**Scenario:** Tomorrow, you need to switch from in-memory storage to PostgreSQL

**Currently (with Repository pattern + DIP):**

**New PostgreSQL Repository:**
```python
# New file: postgresql_repository.py
class PostgreSQLOrderRepository:
    def save(self, order_create: OrderCreate) -> Order:
        # Execute: INSERT INTO orders (item_id, quantity) VALUES (?, ?)
        # Returns: Order with database-assigned order_id
        pass
    
    def list_all(self) -> List[Order]:
        # Execute: SELECT * FROM orders
        # Returns: List of orders from database
        pass
```

**Update main.py Only (2 lines):**
```python
# BEFORE:
_order_repository = InMemoryOrderRepository()

# AFTER:
_order_repository = PostgreSQLOrderRepository()

# OrderService, service.py, models.py, main.py handlers → NO CHANGES!
```

**Why this works:**
1. PostgreSQLOrderRepository implements OrderRepository Protocol
2. Same interface = OrderService doesn't need to change
3. All handlers use service.create_order() unchanged
4. HTTP layer, business logic, response format → all unchanged

**Code that DOES NOT NEED TO CHANGE:**
- service.py (100% untouched)
- main.py handlers (100% untouched)
- models.py (100% untouched)
- Tests for OrderService (100% untouched)

**What you change:**
- main.py: 1 line (the repository instantiation)
- Add new file: postgresql_repository.py

**Without Repository Pattern (tightly coupled):**
```python
# BAD: Service creates repository directly
class OrderService:
    def __init__(self):
        self._order_repository = InMemoryOrderRepository()  # ❌ Hardcoded
```

To switch to PostgreSQL, you'd need to:
- Modify service.py ✗
- Modify repository creation ✗
- Change database calls throughout service ✗
- Retest everything ✗
- Risk breaking business logic ✗

**Result:** With current design, you can swap databases in literally 1 line.

---

## Summary Table

| Principle/Pattern | Problem Solved | How Applied | Benefit |
|-------------------|---|---|---|
| **SRP** | Classes doing too much | Each layer has one responsibility (HTTP, Business, Storage) | Easy to modify, test, understand |
| **DIP** | Tight coupling to implementations | Depend on OrderRepository Protocol, not InMemoryOrderRepository | Easy to swap implementations |
| **Repository** | Business logic mixed with data access | Repository hides WHERE and HOW data is stored | Easy to change storage tech (memory→database) |

---

## Code References

**Single Responsibility:**
- HTTP: main.py (lines 48-52) - Only handles requests
- Service: service.py (lines 49-68) - Only handles business logic
- Repository: repository.py (lines 69-83) - Only handles storage

**Dependency Inversion:**
- Interface: repository.py (lines 56-62) - OrderRepository Protocol
- Implementation: repository.py (lines 65-83) - InMemoryOrderRepository
- Usage: service.py (line 40) - `def __init__(self, order_repository: OrderRepository, ...)`

**Repository Pattern:**
- Abstraction hides: storage mechanism, ID generation, persistence details
- Interface defines: save(), list_all() methods
- Implementation provides: in-memory list storage with counter
