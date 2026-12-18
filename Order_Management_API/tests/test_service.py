"""Tests for OrderService and ItemService"""
import pytest
from pydantic import ValidationError
from app.models import ItemCreate, OrderCreate
from app.repository import ItemRepository, InMemoryOrderRepository
from app.service import ItemService, OrderService


@pytest.fixture
def item_repository():
    """Create a fresh ItemRepository for each test"""
    return ItemRepository()


@pytest.fixture
def order_repository():
    """Create a fresh InMemoryOrderRepository for each test"""
    return InMemoryOrderRepository()


@pytest.fixture
def item_service(item_repository):
    """Create ItemService with injected repository"""
    return ItemService(item_repository)


@pytest.fixture
def order_service(order_repository, item_repository):
    """Create OrderService with injected repositories"""
    return OrderService(order_repository, item_repository)


class TestOrderServiceCalculateTotal:
    """Test the calculate_total method"""
    
    def test_calculate_total_simple(self, order_service):
        """Test simple calculation: 2 × 50 = 100.0"""
        total = order_service.calculate_total(quantity=2, unit_price=50.0)
        assert total == 100.0
    
    def test_calculate_total_multiple_items(self, order_service):
        """Test complex calculation: (2 × 50) + (1 × 20) = 120.0"""
        # First item: Notebook, 2 × 50
        notebook_total = order_service.calculate_total(quantity=2, unit_price=50.0)
        # Second item: Pen, 1 × 20
        pen_total = order_service.calculate_total(quantity=1, unit_price=20.0)
        # Combined total
        combined_total = round(notebook_total + pen_total, 2)
        assert combined_total == 120.0
    
    def test_calculate_total_rounding(self, order_service):
        """Test that total is rounded to two decimals"""
        total = order_service.calculate_total(quantity=3, unit_price=10.33)
        assert total == 30.99
        assert isinstance(total, float)


class TestOrderServiceCreateAndList:
    """Test order creation and listing with service layer"""
    
    def test_create_single_order(self, order_service, item_service):
        """Test creating and listing a single order"""
        # Create a Notebook item
        item_create = ItemCreate(name="Notebook", price=50.0)
        notebook = item_service.create_item(item_create)
        
        # Create an order for the notebook
        order_create = OrderCreate(item_id=notebook.id, quantity=2)
        order_response = order_service.create_order(order_create)
        
        # Verify order response
        assert order_response.order_id == 1
        assert order_response.item_id == notebook.id
        assert order_response.quantity == 2
        assert order_response.total == 100.0
    
    def test_create_multiple_orders_and_list(self, order_service, item_service):
        """Test creating multiple orders and verifying they all appear in list"""
        # Create items
        item_create_notebook = ItemCreate(name="Notebook", price=50.0)
        notebook = item_service.create_item(item_create_notebook)
        
        item_create_pen = ItemCreate(name="Pen", price=20.0)
        pen = item_service.create_item(item_create_pen)
        
        # Create orders
        order1_create = OrderCreate(item_id=notebook.id, quantity=2)
        order1 = order_service.create_order(order1_create)
        
        order2_create = OrderCreate(item_id=pen.id, quantity=1)
        order2 = order_service.create_order(order2_create)
        
        # List all orders
        all_orders = order_service.list_orders()
        
        # Verify both orders are in the list
        assert len(all_orders) == 2
        assert all_orders[0].order_id == 1
        assert all_orders[0].total == 100.0
        assert all_orders[1].order_id == 2
        assert all_orders[1].total == 20.0
        
        # Verify combined total
        combined_total = sum(order.total for order in all_orders)
        assert combined_total == 120.0
    
    def test_saved_order_persistence(self, order_service, item_service):
        """Test that an order saved through service persists and can be listed"""
        # Create and save an item
        item_create = ItemCreate(name="Notebook", price=50.0)
        item = item_service.create_item(item_create)
        
        # Create and save an order
        order_create = OrderCreate(item_id=item.id, quantity=2)
        created_order = order_service.create_order(order_create)
        
        # List orders and verify persistence
        orders = order_service.list_orders()
        
        assert len(orders) == 1
        assert orders[0].order_id == created_order.order_id
        assert orders[0].total == created_order.total
        assert orders[0].total == 100.0


class TestOrderServiceValidation:
    """Test validation and error handling"""
    
    def test_create_order_invalid_item(self, order_service):
        """Test that creating order with invalid item ID raises error"""
        order_create = OrderCreate(item_id=999, quantity=2)
        
        with pytest.raises(ValueError) as exc_info:
            order_service.create_order(order_create)
        
        assert "Item with ID 999 not found" in str(exc_info.value)
    
    def test_create_order_zero_quantity(self, order_service, item_service):
        """Test that zero quantity raises Pydantic validation error"""
        item_create = ItemCreate(name="Notebook", price=50.0)
        item = item_service.create_item(item_create)
        
        with pytest.raises(ValidationError) as exc_info:
            order_create = OrderCreate(item_id=item.id, quantity=0)
        
        assert "greater than 0" in str(exc_info.value)


class TestSequentialOrderIds:
    """Test that order IDs are sequential"""
    
    def test_sequential_order_ids(self, order_service, item_service):
        """Test that order IDs increment sequentially from 1"""
        item_create = ItemCreate(name="Notebook", price=50.0)
        item = item_service.create_item(item_create)
        
        order_ids = []
        for i in range(3):
            order_create = OrderCreate(item_id=item.id, quantity=1)
            order_response = order_service.create_order(order_create)
            order_ids.append(order_response.order_id)
        
        # Verify sequential IDs
        assert order_ids == [1, 2, 3]
