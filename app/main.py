from fastapi import FastAPI, HTTPException, status, Depends
from app.models import ItemCreate, Item, ItemUpdate, OrderCreate, OrderResponse
from app.service import ItemService, OrderService
from app.repository import ItemRepository, OrderRepository, InMemoryOrderRepository

app = FastAPI(
    title="Order API",
    description="A simple Order API with Item management",
    version="1.0.0"
)

# Shared singleton instances
_item_repository = ItemRepository()
_order_repository = InMemoryOrderRepository()
_item_service = ItemService(_item_repository)
_order_service = OrderService(_order_repository, _item_repository)


# Dependency functions - return singleton instances
def get_order_service() -> OrderService:
    """Dependency: provides shared OrderService instance"""
    return _order_service


def get_item_service() -> ItemService:
    """Dependency: provides shared ItemService instance"""
    return _item_service


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


@app.post("/items", response_model=Item, status_code=status.HTTP_201_CREATED, tags=["Items"])
def create_item(item: ItemCreate, service: ItemService = Depends(get_item_service)):
    """Create a new item"""
    try:
        return service.create_item(item)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/items", response_model=list[Item], tags=["Items"])
def get_all_items(service: ItemService = Depends(get_item_service)):
    """Retrieve all items"""
    return service.get_all_items()


@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, tags=["Orders"])
def create_order(order: OrderCreate, service: OrderService = Depends(get_order_service)):
    """Create a new order"""
    try:
        return service.create_order(order)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/orders", response_model=list[OrderResponse], status_code=status.HTTP_200_OK, tags=["Orders"])
def get_all_orders(service: OrderService = Depends(get_order_service)):
    """Retrieve all orders"""
    return service.list_orders()
