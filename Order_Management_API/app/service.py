from typing import List, Optional
from app.models import Item, ItemCreate, ItemUpdate, OrderCreate, OrderResponse
from app.repository import ItemRepository, OrderRepository


class ItemService:
    """Business logic layer for item operations"""
    
    def __init__(self, item_repository: ItemRepository):
        self._repository = item_repository

    def create_item(self, item_create: ItemCreate) -> Item:
        """Create a new item with validation"""
        if item_create.price < 0:
            raise ValueError("Price cannot be negative")
        return self._repository.create(item_create)

    def get_item(self, item_id: int) -> Optional[Item]:
        """Retrieve a single item by ID"""
        return self._repository.get_by_id(item_id)

    def get_all_items(self) -> List[Item]:
        """Retrieve all items"""
        return self._repository.get_all()

    def update_item(self, item_id: int, item_update: ItemUpdate) -> Optional[Item]:
        """Update an item with validation"""
        if item_update.price is not None and item_update.price < 0:
            raise ValueError("Price cannot be negative")
        return self._repository.update(item_id, item_update)

    def delete_item(self, item_id: int) -> bool:
        """Delete an item by ID"""
        return self._repository.delete(item_id)


class OrderService:
    """Business logic layer for order operations with price calculations"""
    
    def __init__(self, order_repository: OrderRepository, item_repository: ItemRepository):
        self._order_repository = order_repository
        self._item_repository = item_repository

    def calculate_total(self, quantity: int, unit_price: float) -> float:
        """Calculate order total as sum(quantity × unit_price), rounded to two decimals"""
        return round(quantity * unit_price, 2)

    def create_order(self, order_create: OrderCreate) -> OrderResponse:
        """Create a new order and calculate total price"""
        item = self._item_repository.get_by_id(order_create.item_id)
        if not item:
            raise ValueError(f"Item with ID {order_create.item_id} not found")
        
        if order_create.quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        
        order = self._order_repository.save(order_create)
        total = self.calculate_total(order_create.quantity, item.price)
        
        return OrderResponse(
            order_id=order.order_id,
            item_id=order.item_id,
            quantity=order.quantity,
            total=total,
            created_at=order.created_at
        )

    def list_orders(self) -> List[OrderResponse]:
        """Retrieve all orders with calculated totals"""
        orders = self._order_repository.list_all()
        order_responses = []
        
        for order in orders:
            item = self._item_repository.get_by_id(order.item_id)
            if item:
                total = self.calculate_total(order.quantity, item.price)
                order_responses.append(OrderResponse(
                    order_id=order.order_id,
                    item_id=order.item_id,
                    quantity=order.quantity,
                    total=total,
                    created_at=order.created_at
                ))
        
        return order_responses
