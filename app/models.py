from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float


class ItemCreate(ItemBase):
    pass


class Item(ItemBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None


class OrderBase(BaseModel):
    item_id: int
    quantity: int = Field(gt=0, description="Quantity must be greater than 0")


class OrderCreate(OrderBase):
    pass


class Order(OrderBase):
    order_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    order_id: int
    item_id: int
    quantity: int
    total: float
    created_at: datetime
