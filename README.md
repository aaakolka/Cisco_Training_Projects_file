# Device Management API

A modular FastAPI application for managing devices with clean separation of concerns.

## Project Structure

```
app/
├── __init__.py
├── main.py              # FastAPI application entry point
├── models.py            # Pydantic data models
├── events.py            # Event bus and event types
├── routes/
│   ├── __init__.py
│   └── devices.py       # API endpoint definitions
├── services/
│   ├── __init__.py
│   └── device_service.py    # Business logic layer
└── repositories/
    ├── __init__.py
    └── device_repository.py # Data access layer (in-memory)
```

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`

   - API documentation: `http://localhost:8000/docs`
   - Alternative docs: `http://localhost:8000/redoc`

## API Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /devices` - Create a new device
- `GET /devices` - List all devices
- `GET /devices/{device_id}` - Get a specific device
- `PUT /devices/{device_id}/status` - Update a device's status
- `DELETE /devices/{device_id}` - Delete a device
- `POST /devices/{device_id}/alerts` - Create an alert
- `GET /devices/alerts` - List all alerts

## Example Usage

Create a device:
```bash
curl -X POST http://localhost:8000/devices \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Router-1",
    "device_type": "router",
    "ip_address": "192.168.1.1"
  }'
```

List all devices:
```bash
curl http://localhost:8000/devices
```

## Testing

Run tests with pytest:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=app
```

## Architecture

- **Routes**: HTTP request handling and validation
- **Services**: Business logic and event publishing
- **Repositories**: Data access layer (currently in-memory)
- **Events**: Event-driven communication between layers
- **Models**: Pydantic schemas for request/response validation

No database, SQLAlchemy, or Docker - just pure Python with FastAPI.
