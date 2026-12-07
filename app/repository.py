from typing import List, Optional, Protocol
from datetime import datetime
from app.models import Item, ItemCreate, ItemUpdate, Order, OrderCreate


class ItemRepository:
    """In-memory repository for items"""
    
    def __init__(self):
        self._items: dict[int, Item] = {}
        self._id_counter = 1

    def create(self, item_create: ItemCreate) -> Item:
        """Create a new item and store in memory"""
        item = Item(
            id=self._id_counter,
            name=item_create.name,
            description=item_create.description,
            price=item_create.price,
            created_at=datetime.now()
        )
        self._items[self._id_counter] = item
        self._id_counter += 1
        return item

    def get_by_id(self, item_id: int) -> Optional[Item]:
        """Retrieve item by ID"""
        return self._items.get(item_id)

    def get_all(self) -> List[Item]:
        """Retrieve all items"""
        return list(self._items.values())

    def update(self, item_id: int, item_update: ItemUpdate) -> Optional[Item]:
        """Update an existing item"""
        item = self._items.get(item_id)
        if not item:
            return None
        
        if item_update.name is not None:
            item.name = item_update.name
        if item_update.description is not None:
            item.description = item_update.description
        if item_update.price is not None:
            item.price = item_update.price
        
        return item

    def delete(self, item_id: int) -> bool:
        """Delete an item by ID"""
        if item_id in self._items:
            del self._items[item_id]
            return True
        return False


class OrderRepository(Protocol):
    """Protocol (interface) for order repositories"""
    
    def save(self, order_create: OrderCreate) -> Order:
        """Save a new order and return it with assigned order_id"""
        ...
    
    def list_all(self) -> List[Order]:
        """Retrieve all orders"""
        ...


class InMemoryOrderRepository:
    """In-memory repository for orders using a list"""
    
    def __init__(self):
        self._orders: List[Order] = []
        self._order_id_counter = 1

    def save(self, order_create: OrderCreate) -> Order:
        """Save a new order with sequential order_id"""
        order = Order(
            order_id=self._order_id_counter,
            item_id=order_create.item_id,
            quantity=order_create.quantity,
            created_at=datetime.now()
        )
        self._orders.append(order)
        self._order_id_counter += 1
        return order

    def list_all(self) -> List[Order]:
        """Retrieve all orders"""
        return self._orders.copy()
