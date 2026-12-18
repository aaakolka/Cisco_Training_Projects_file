from typing import Any, Callable, Dict, List
from enum import Enum


class EventType(str, Enum):
    DEVICE_CREATED = "device.created"
    DEVICE_UPDATED = "device.updated"
    DEVICE_DELETED = "device.deleted"


class Event:
    def __init__(self, event_type: EventType, data: Dict[str, Any]):
        self.event_type = event_type
        self.data = data


class EventBus:
    def __init__(self):
        self.subscribers: Dict[EventType, List[Callable]] = {
            event_type: [] for event_type in EventType
        }

    def subscribe(self, event_type: EventType, handler: Callable) -> None:
        self.subscribers[event_type].append(handler)

    def publish(self, event: Event) -> None:
        for handler in self.subscribers[event.event_type]:
            handler(event)


event_bus = EventBus()
