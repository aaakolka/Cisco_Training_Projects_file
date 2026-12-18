from fastapi import FastAPI
from app.routes.devices import router as devices_router

app = FastAPI(
    title="Device Management API",
    description="A simple device management API",
    version="1.0.0",
)

app.include_router(devices_router)


@app.get("/")
def root():
    return {"message": "Welcome to Device Management API"}


@app.get("/health")
def health():
    return {"status": "healthy"}
