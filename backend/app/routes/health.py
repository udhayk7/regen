# Health check endpoint module for service status monitoring
from fastapi import APIRouter, status

router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Health check endpoint to verify if the service is running.
    Returns a simple JSON response with status and service name.
    """
    return {
        "status": "ok",
        "service": "microgrid-trade-sim"
    }
