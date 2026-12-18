# POST /orders - Request Flow Trace (Visual)

## Complete Flow Visualization

```
╔════════════════════════════════════════════════════════════════════════════╗
║                     USER REQUEST: POST /orders                             ║
║           {item_id: 1, quantity: 2}                                        ║
╚════════════════════════════════════════════════════════════════════════════╝
                                    ↓
                    ╔═══════════════════════════════════════╗
                    ║    HTTP LAYER (main.py:48-52)        ║
                    ║  "What is the HTTP contract?"        ║
                    ╚═══════════════════════════════════════╝
                                    ↓
                    ┌─────────────────────────────────────┐
                    │ 1. Parse JSON → Pydantic validation │
                    │    Input: {item_id: 1, quantity: 2} │
                    │    Validates: quantity > 0 ✓        │
                    │    Creates: OrderCreate(...) object │
                    └─────────────────────────────────────┘
                                    ↓
                    ┌─────────────────────────────────────┐
                    │ 2. Dependency Injection             │
                    │    Calls: get_order_service()       │
                    │    Gets: _order_service singleton   │
                    │    Injects: service parameter       │
                    └─────────────────────────────────────┘
                                    ↓
                    ┌─────────────────────────────────────┐
                    │ 3. Call Service Layer               │
                    │    Calls: service.create_order(...) │
                    └─────────────────────────────────────┘
                                    ↓
                    ╔═══════════════════════════════════════╗
                    ║  SERVICE LAYER (service.py:49-68)    ║
                    ║  "What is the business logic?"       ║
                    ╚═══════════════════════════════════════╝
                                    ↓
                    ┌─────────────────────────────────────┐
                    │ 2a. Validate Item Exists            │
                    │     Calls: item_repository.get(1)   │
                    │     ↓ Goes to Repository Layer      │
                    └─────────────────────────────────────┘
                           │
                           ↓
                    ╔═══════════════════════════════════════╗
                    ║  REPOSITORY LAYER (repository.py)    ║
                    ║  "Where is the data?"                ║
                    ╚═══════════════════════════════════════╝
                           │
                    ┌──────────────────────────────────────┐
                    │ ItemRepository.get_by_id(1)          │
                    │   Lookup: self._items[1]             │
                    │   Return: Item(id=1, name="Notebook",│
                    │            price=50.0, ...)          │
                    └──────────────────────────────────────┘
                           │
                           ↓ Returns to Service
                           │
                    ┌─────────────────────────────────────┐
                    │ 2b. Quantity Validation             │
                    │     Checks: 2 > 0 ✓                 │
                    │     Result: Valid                    │
                    └─────────────────────────────────────┘
                                    ↓
                    ┌─────────────────────────────────────┐
                    │ 2c. Save Order                      │
                    │     Calls: order_repository.save(..)│
                    │     ↓ Goes to Repository Layer      │
                    └─────────────────────────────────────┘
                           │
                           ↓
                    ╔═══════════════════════════════════════╗
                    ║  REPOSITORY LAYER - Save Order      ║
                    ╚═══════════════════════════════════════╝
                           │
                    ┌──────────────────────────────────────┐
                    │ InMemoryOrderRepository.save()       │
                    │   Create: Order(                     │
                    │     order_id=1,  (from counter)      │
                    │     item_id=1,                       │
                    │     quantity=2,                      │
                    │     created_at=...                   │
                    │   )                                  │
                    │   Store: self._orders.append(order)  │
                    │   Increment: _counter = 2            │
                    │   Return: Order(order_id=1, ...)     │
                    └──────────────────────────────────────┘
                           │
                           ↓ Returns to Service
                           │
                    ┌─────────────────────────────────────┐
                    │ 2d. Calculate Total                 │
                    │     Formula: quantity × price        │
                    │     Calc: 2 × 50.0 = 100.0           │
                    │     Result: 100.0                    │
                    └─────────────────────────────────────┘
                                    ↓
                    ┌─────────────────────────────────────┐
                    │ 2e. Transform to Response           │
                    │     Creates: OrderResponse(          │
                    │       order_id=1,                    │
                    │       item_id=1,                     │
                    │       quantity=2,                    │
                    │       total=100.0,                   │
                    │       created_at=...                 │
                    │     )                                │
                    │     Returns: OrderResponse           │
                    └─────────────────────────────────────┘
                                    ↓
                    ╔═══════════════════════════════════════╗
                    ║    HTTP LAYER (Response)             ║
                    ║  "Format the HTTP response"          ║
                    ╚═══════════════════════════════════════╝
                                    ↓
                    ┌─────────────────────────────────────┐
                    │ 4. Format Response                  │
                    │    Input: OrderResponse object       │
                    │    Convert: Python → JSON            │
                    │    Status: HTTP 201 Created          │
                    └─────────────────────────────────────┘
                                    ↓
╔════════════════════════════════════════════════════════════════════════════╗
║                         USER RESPONSE: HTTP 201                            ║
║  {                                                                          ║
║    "order_id": 1,                                                          ║
║    "item_id": 1,                                                           ║
║    "quantity": 2,                                                          ║
║    "total": 100.0,                                                         ║
║    "created_at": "2026-12-07T14:37:57.996+05:30"                          ║
║  }                                                                          ║
╚════════════════════════════════════════════════════════════════════════════╝
```

---

## Layer Responsibility Breakdown

```
┌──────────────────────────────────────────────────────────────┐
│                     HTTP LAYER (main.py)                     │
│  Responsibility: Handle HTTP Requests & Responses             │
├──────────────────────────────────────────────────────────────┤
│  DOES:                           DOES NOT:                   │
│  ✓ Parse JSON                    ✗ Calculate totals          │
│  ✓ Validate via Pydantic         ✗ Access storage directly   │
│  ✓ Inject dependencies           ✗ Apply business rules      │
│  ✓ Call service layer            ✗ Generate IDs              │
│  ✓ Format HTTP response          ✗ Coordinate objects        │
│  ✓ Return status codes           ✗ Access data directly      │
└──────────────────────────────────────────────────────────────┘
                              ↓↑
                    (depends on abstraction)
                              ↓↑
┌──────────────────────────────────────────────────────────────┐
│                   SERVICE LAYER (service.py)                 │
│  Responsibility: Implement Business Logic                    │
├──────────────────────────────────────────────────────────────┤
│  DOES:                           DOES NOT:                   │
│  ✓ Validate business rules       ✗ Handle HTTP              │
│  ✓ Calculate totals              ✗ Store data directly      │
│  ✓ Coordinate repositories       ✗ Return HTTP responses    │
│  ✓ Transform data models         ✗ Parse JSON               │
│  ✓ Check item existence          ✗ Generate response bodies │
│  ✓ Apply domain logic            ✗ Know WHERE data stored   │
└──────────────────────────────────────────────────────────────┘
                              ↓↑
                    (depends on abstraction)
                              ↓↑
┌──────────────────────────────────────────────────────────────┐
│                REPOSITORY LAYER (repository.py)              │
│  Responsibility: Manage Data Persistence                     │
├──────────────────────────────────────────────────────────────┤
│  DOES:                           DOES NOT:                   │
│  ✓ Store data (in-memory list)   ✗ Calculate anything       │
│  ✓ Retrieve data                 ✗ Handle HTTP              │
│  ✓ Generate sequential IDs       ✗ Apply business rules     │
│  ✓ Provide access interface      ✗ Know about HTTP          │
│  ✓ Encapsulate storage details   ✗ Transform to responses   │
│  ✓ Manage in-memory state        ✗ Validate business logic  │
└──────────────────────────────────────────────────────────────┘
```

---

## Dependency Inversion in Action

```
BEFORE (Tight Coupling - Bad Design):
═════════════════════════════════════════════════════════════

OrderService
    │
    └─→ DEPENDS ON CONCRETE CLASS
        │
        └─→ InMemoryOrderRepository (hardcoded)
            │
            └─→ self._orders = []
                self._id_counter = 1

Problems:
  ✗ Can't test with mock (can't inject)
  ✗ Can't swap to database (must change service)
  ✗ Tightly coupled to implementation details


AFTER (Loose Coupling - Good Design):
═════════════════════════════════════════════════════════════

OrderService
    │
    └─→ DEPENDS ON PROTOCOL (Abstraction)
        │
        └─→ OrderRepository (Interface)
            │
            ├─→ InMemoryOrderRepository (memory)
            │   └─→ self._orders = []
            │
            ├─→ PostgreSQLOrderRepository (database)
            │   └─→ self.db.query("INSERT...")
            │
            └─→ MockOrderRepository (testing)
                └─→ self.orders = {1: Order(...)}

Benefits:
  ✓ Can inject any implementation
  ✓ Easy to test with mocks
  ✓ Can swap to database in 1 line
  ✓ Service stays unchanged
```

---

## Repository Pattern - What Gets Abstracted

```
SERVICE LAYER (OrderService)
  │
  └─→ "I need to save an order"
       │
       └─→ CALLS: order_repository.save(order)
            │
            └─→ DOESN'T CARE:
                ✓ Is it in-memory list? OK
                ✓ Is it in PostgreSQL? OK
                ✓ Is it in MongoDB? OK
                ✓ Is it on AWS S3? OK
                └─→ Just needs same interface


REPOSITORY INTERFACE (What Service knows):
════════════════════════════════════════════════════════════
class OrderRepository(Protocol):
    def save(order: OrderCreate) -> Order:
        """Save order, return with assigned ID"""
        ...
    
    def list_all() -> List[Order]:
        """Get all orders"""
        ...


IMPLEMENTATIONS (What Service doesn't know):
════════════════════════════════════════════════════════════

InMemoryOrderRepository:
  def save(order):
    self._order_id_counter += 1
    order.order_id = self._order_id_counter
    self._orders.append(order)  # List storage
    return order

PostgreSQLOrderRepository:
  def save(order):
    sql = "INSERT INTO orders (item_id, qty) VALUES (?, ?)"
    result = self.db.execute(sql, (order.item_id, order.qty))
    order.order_id = result.lastrowid
    return order  # Database storage

CloudOrderRepository:
  def save(order):
    response = self.api.post("/orders", json=order.dict())
    order.order_id = response.json()["id"]
    return order  # Cloud API storage


SERVICE WORKS WITH ANY IMPLEMENTATION:
════════════════════════════════════════════════════════════
class OrderService:
    def __init__(self, order_repository: OrderRepository):
        self._order_repository = order_repository  # Type is protocol!
    
    def create_order(self, order_create):
        order = self._order_repository.save(order_create)  # Calls interface method
        # Same code works for all implementations ↑
```

---

## Benefit 1: Easy Testing

```
CURRENT DESIGN (Protocol + DIP):
═════════════════════════════════════════════════════════════

# Test file can inject mock:
class MockOrderRepository:
    def save(self, order_create):
        return Order(order_id=999, ...)  # Always returns fixed ID
    
    def list_all(self):
        return [Order(...), Order(...)]

# Test OrderService with mock:
def test_order_calculation():
    mock_repo = MockOrderRepository()
    item_repo = ItemRepository()
    service = OrderService(mock_repo, item_repo)  # Inject mock!
    
    result = service.create_order(OrderCreate(item_id=1, qty=2))
    assert result.order_id == 999  # Predictable
    assert result.total == 100.0
    # No side effects, fast test!

Advantages:
  ✓ Tests are fast (no real storage)
  ✓ Tests are predictable (mock returns fixed data)
  ✓ Tests are isolated (don't interfere with each other)
  ✓ No database needed
  ✓ Can test edge cases easily


WITHOUT THIS DESIGN (Tight Coupling):
═════════════════════════════════════════════════════════════

class OrderService:
    def __init__(self):
        self._order_repository = InMemoryOrderRepository()  # ✗ Hardcoded

# Test must use real storage:
def test_order_calculation():
    service = OrderService()  # Creates real repository
    
    result = service.create_order(OrderCreate(item_id=1, qty=2))
    assert result.order_id == 1
    # What if ID was 2 from previous test? Tests interfere!
    # Can't control state, slow, unpredictable

Problems:
  ✗ Tests are slow (real storage)
  ✗ Tests are unpredictable (state from other tests)
  ✗ Tests interfere with each other
  ✗ Database needed for tests
  ✗ Hard to test error cases
```

---

## Benefit 2: Swapping Implementations

```
SCENARIO: Switch from In-Memory to PostgreSQL
════════════════════════════════════════════════════════════

CURRENT DESIGN (Repository Pattern):
─────────────────────────────────────────────────────────

Step 1: Create PostgreSQLOrderRepository (New file):
  class PostgreSQLOrderRepository:
      def save(self, order_create):
          sql = "INSERT INTO orders (item_id, quantity) VALUES (?, ?)"
          cursor = self.db.execute(sql)
          order_id = cursor.lastrowid
          return Order(order_id=order_id, ...)
      
      def list_all(self):
          cursor = self.db.execute("SELECT * FROM orders")
          return [Order(...) for row in cursor]

Step 2: Update main.py (1 LINE ONLY):
  
  # BEFORE:
  _order_repository = InMemoryOrderRepository()
  
  # AFTER:
  _order_repository = PostgreSQLOrderRepository()

Step 3: That's it! Everything else works:
  - service.py: 0 changes ✓
  - models.py: 0 changes ✓
  - HTTP handlers: 0 changes ✓
  - Tests: 0 changes ✓

Code Changes Required: 1 line in main.py

Result: Database switch with ZERO risk!


WITHOUT THIS DESIGN (No Repository Pattern):
─────────────────────────────────────────────────────────

class OrderService:
    def create_order(self, order_create):
        # Hardcoded repository calls:
        order = self._orders.append(...)  # ✗ Direct list access
        self._order_id_counter += 1       # ✗ Direct counter
        # ...

If you need database, you must:
  ✗ Rewrite service.py (many changes)
  ✗ Replace self._orders.append() with SQL
  ✗ Replace self._order_id_counter with DB sequence
  ✗ Rewrite business logic layer
  ✗ Retesting entire service
  ✗ Risk breaking existing code

Code Changes Required: 20+ lines, 5+ methods

Result: High risk of breaking things!
```

---

## Three Principles Working Together

```
SRP (Single Responsibility Principle)
══════════════════════════════════════════════════════════════
Each layer handles ONE job:

HTTP Layer: "Make HTTP work"
  - Only changes when: HTTP contract changes
  - Independent: Can rewrite handlers without touching service

Service Layer: "Implement business logic"
  - Only changes when: Business rules change
  - Independent: Can modify calculations without touching HTTP

Repository Layer: "Manage storage"
  - Only changes when: Storage technology changes
  - Independent: Can swap databases without touching service

Result: Changes in one layer don't ripple to others


DIP (Dependency Inversion Principle)
══════════════════════════════════════════════════════════════
Layers depend on abstractions, not concrete implementations:

Service doesn't know if repository is:
  → InMemoryOrderRepository
  → PostgreSQLOrderRepository
  → MockOrderRepository

Same code works with any!

Result: Easy to inject, easy to test, easy to swap


Repository Pattern
══════════════════════════════════════════════════════════════
Hides WHERE and HOW data is stored

Service doesn't care if data is in:
  → In-memory list
  → SQL database
  → NoSQL database
  → Cloud API

Same interface = same code works

Result: Swap storage in 1 line, 0 risk


Combined Effect
══════════════════════════════════════════════════════════════

You can:
  ✓ Change HTTP without touching service or repo
  ✓ Change business logic without touching HTTP or repo
  ✓ Change storage without touching service or HTTP
  ✓ Test service with mocks, no real storage needed
  ✓ Swap databases in 1 line, 0 code changes in service
  ✓ Scale with confidence (clear boundaries, low risk)
```
