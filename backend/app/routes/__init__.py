# Routes package initializer
# Import and expose all routes here for easy import in main.py

from fastapi import APIRouter

from app.routes.health import router as health_router
from app.routes.simulate import router as simulate_router
from app.routes.trade import router as trade_router
from app.routes.carbon import router as carbon_router
from app.routes.advisor import router as advisor_router
from app.routes.auth import router as auth_router
from app.routes.marketplace import router as marketplace_router

# Create main API router
api_router = APIRouter()

# Include all route modules
api_router.include_router(health_router, tags=["health"])
api_router.include_router(simulate_router)
api_router.include_router(trade_router)
api_router.include_router(carbon_router)
api_router.include_router(advisor_router)
api_router.include_router(auth_router)
api_router.include_router(marketplace_router)