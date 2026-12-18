from fastapi import APIRouter, HTTPException, status
from typing import List
from app.models import (
    AlertCreate,
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    StatusUpdate,
)
from app.services.device_service import DeviceService
from app.repositories.device_repository import device_repository
from app.events import event_bus

router = APIRouter(prefix="/devices", tags=["devices"])
service = DeviceService(device_repository, event_bus)


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(device_create: DeviceCreate) -> DeviceResponse:
    return service.create_device(device_create)


@router.get("", response_model=List[DeviceResponse])
def list_devices() -> List[DeviceResponse]:
    return service.list_devices()


# Alert endpoints (must come before /{device_id} to avoid conflict)
@router.get("/alerts", response_model=List[AlertResponse])
def list_alerts() -> List[AlertResponse]:
    return service.list_alerts()


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str) -> DeviceResponse:
    device = service.get_device(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device with id {device_id} not found",
        )
    return device


@router.put("/{device_id}/status", response_model=DeviceResponse)
def update_device_status(device_id: str, status_update: StatusUpdate) -> DeviceResponse:
    device = service.update_device_status(device_id, status_update)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device with id {device_id} not found",
        )
    return device


@router.post("/{device_id}/alerts", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
def create_alert(device_id: str, alert_data: AlertCreate) -> AlertResponse:
    device = service.get_device(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device with id {device_id} not found",
        )
    return service.save_alert(device_id, alert_data.message)


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: str) -> None:
    success = service.delete_device(device_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device with id {device_id} not found",
        )



