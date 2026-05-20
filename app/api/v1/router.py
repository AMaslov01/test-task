from fastapi import APIRouter

from app.api.v1.endpoints import analytics, devices, measurements, users

api_router = APIRouter()
api_router.include_router(users.router, tags=["users"])
api_router.include_router(devices.router, tags=["devices"])
api_router.include_router(measurements.router, tags=["measurements"])
api_router.include_router(analytics.router, tags=["analytics"])
