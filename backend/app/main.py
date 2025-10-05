# Main FastAPI application entry point
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS, API_DESCRIPTION, API_TITLE, API_VERSION
from app.routes import api_router

# Create FastAPI application
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
)

# Configure CORS - updated to be more permissive
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Log requests middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"Request: {request.method} {request.url.path}")
    response = await call_next(request)
    return response

# Include API router
app.include_router(api_router)

# Add health check endpoint at root level
@app.get("/health")
async def root_health_check():
    """
    Health check endpoint at root level for service status monitoring
    """
    return {
        "status": "ok",
        "service": "microgrid-trade-sim"
    }
