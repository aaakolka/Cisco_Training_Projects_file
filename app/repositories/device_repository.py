from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
import uuid
from app.models import DeviceCreate, DeviceResponse, AlertResponse


class InMemoryDeviceRepository:
    def __init__(self):
        self._devices: Dict[str, Dict[str, Any]] = {}
        self._alerts: List[Dict[str, Any]] = []

    def add_device(self, device_create: DeviceCreate) -> DeviceResponse:
        device_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        device_data = {
            "device_id": device_id,
            "name": device_create.name,
            "device_type": device_create.device_type,
            "ip_address": device_create.ip_address,
            "status": "online",
            "created_at": now,
            "updated_at": now,
        }
        self._devices[device_id] = device_data
        return DeviceResponse(**device_data)

    def get_device(self, device_id: str) -> Optional[DeviceResponse]:
        if device_id in self._devices:
            device_data = self._devices[device_id]
            return DeviceResponse(**device_data)
        return None

    def list_devices(self) -> List[DeviceResponse]:
        return [
            DeviceResponse(**device_data)
            for device_data in self._devices.values()
        ]

    def update_status(self, device_id: str, status: str) -> Optional[DeviceResponse]:
        if device_id not in self._devices:
            return None

        device_data = self._devices[device_id]
        device_data["status"] = status
        device_data["updated_at"] = datetime.now(timezone.utc)
        
        return DeviceResponse(**device_data)

    def delete_device(self, device_id: str) -> bool:
        if device_id in self._devices:
            del self._devices[device_id]
            return True
        return False

    def save_alert(self, device_id: str, message: str) -> AlertResponse:
        now = datetime.now(timezone.utc)
        alert_data = {
            "device_id": device_id,
            "message": message,
            "timestamp": now,
        }
        self._alerts.append(alert_data)
        return AlertResponse(**alert_data)

    def list_alerts(self) -> List[AlertResponse]:
        return [AlertResponse(**alert_data) for alert_data in self._alerts]

    def clear_all(self) -> None:
        self._devices.clear()
        self._alerts.clear()


device_repository = InMemoryDeviceRepository()
