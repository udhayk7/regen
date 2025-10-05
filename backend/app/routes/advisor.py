# Trade advisor API routes
import logging
from typing import Dict, Optional

from fastapi import APIRouter, HTTPException, status, Query

from app.advisor.advisor import advisor
from app.store import store

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/advisor", tags=["advisor"])


@router.get("")
async def get_recommendation(sensor_id: str = Query(..., description="Node ID to get recommendation for")) -> Dict:
    """
    Get trading recommendation for a specific node
    
    Args:
        sensor_id: ID of the node to get recommendation for
        
    Returns:
        Dictionary with trading recommendation
    """
    try:
        # Check if node exists
        if not store.get_node_latest(sensor_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No data found for node '{sensor_id}'"
            )
        
        # Get recommendation
        recommendation = advisor.get_recommendation(sensor_id)
        
        return recommendation
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error in get_recommendation: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating recommendation: {str(e)}"
        )


@router.get("/all")
async def get_all_recommendations() -> Dict:
    """
    Get trading recommendations for all nodes
    
    Returns:
        Dictionary with recommendations for all nodes
    """
    try:
        # Get all nodes
        nodes = store.get_latest_by_nodes()
        
        # Get recommendations for each node
        recommendations = {}
        for node_id in nodes:
            try:
                recommendation = advisor.get_recommendation(node_id)
                recommendations[node_id] = recommendation
            except Exception as e:
                logger.error(f"Error getting recommendation for {node_id}: {str(e)}")
                recommendations[node_id] = {
                    "node": node_id,
                    "error": str(e),
                    "suggestion": "wait",
                    "confidence": 0.0,
                    "recommended_kwh": 0.0
                }
        
        return {
            "count": len(recommendations),
            "recommendations": recommendations
        }
    except Exception as e:
        logger.error(f"Error in get_all_recommendations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating recommendations: {str(e)}"
        )
