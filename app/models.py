from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Literal
from datetime import datetime
from ipaddress import IPv4Address, AddressValueError


class DeviceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    device_type: Literal["router", "switch", "server"]
    ip_address: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        name = v.strip()
        if not name:
            raise ValueError("Device name cannot be blank")
        return name

    @field_validator("ip_address", mode="before")
    @classmethod
    def validate_ipv4(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        if not isinstance(v, str):
            raise ValueError(f"Invalid IPv4 address: {v}")
        try:
            IPv4Address(v)
            return v
        except (AddressValueError, ValueError) as e:
            raise ValueError(f"Invalid IPv4 address: {v}") from e


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    device_id: str
    name: str
    device_type: Literal["router", "switch", "server"]
    ip_address: Optional[str] = None
    status: Literal["online", "offline"] = "online"
    created_at: datetime
    updated_at: datetime


class StatusUpdate(BaseModel):
    status: Literal["online", "offline"]


class AlertResponse(BaseModel):
    device_id: str
    message: str
    timestamp: datetime


class AlertCreate(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)

    @field_validator("message")
    @classmethod
    def validate_message(cls, v: str) -> str:
        message = v.strip()
        if not message:
            raise ValueError("Alert message cannot be blank")
        return message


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
>>>>>>> origin/main
