from typing import Optional, List
from app.models import DeviceCreate, DeviceResponse, StatusUpdate, AlertResponse
from app.repositories.device_repository import device_repository
from app.events import EventBus, EventType, Event


class DeviceService:
    def __init__(self, repository, event_bus: EventBus):
        self.repository = repository
        self.event_bus = event_bus

    def create_device(self, device_create: DeviceCreate) -> DeviceResponse:
        device = self.repository.add_device(device_create)
        self.event_bus.publish(Event(EventType.DEVICE_CREATED, {
            "device_id": device.device_id,
            "name": device.name,
            "device_type": device.device_type
        }))
        return device

    def get_device(self, device_id: str) -> Optional[DeviceResponse]:
        return self.repository.get_device(device_id)

    def list_devices(self) -> List[DeviceResponse]:
        return self.repository.list_devices()

    def update_device_status(self, device_id: str, status_update: StatusUpdate) -> Optional[DeviceResponse]:
        device = self.repository.update_status(device_id, status_update.status)
        if device:
            self.event_bus.publish(Event(EventType.DEVICE_UPDATED, {
                "device_id": device.device_id,
                "status": device.status
            }))
        return device

    def delete_device(self, device_id: str) -> bool:
        device = self.repository.get_device(device_id)
        if device:
            self.repository.delete_device(device_id)
            self.event_bus.publish(Event(EventType.DEVICE_DELETED, {"device_id": device_id}))
            return True
        return False

    def save_alert(self, device_id: str, message: str) -> AlertResponse:
        return self.repository.save_alert(device_id, message)

    def list_alerts(self) -> List[AlertResponse]:
        return self.repository.list_alerts()


