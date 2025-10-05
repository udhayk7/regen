# Simulation API routes for controlling and accessing simulation data
import logging
from typing import Dict, List, Optional

from fastapi import APIRouter, Query, HTTPException, status

from app.sim.generator import simulator
from app.store import store

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/simulate", tags=["simulation"])

@router.get("/step")
async def step_simulation() -> Dict:
    """
    Advance the simulation by one step
    
    Returns:
        Dictionary with latest snapshot data for all nodes
    """
    try:
        # Step the simulation forward
        snapshots = simulator.step_simulation()
        
        # Store the snapshots
        store.push_snapshots(snapshots)
        
        # Return the snapshots organized by node
        result = {
            "tick": simulator.tick_count,
            "timestamp": snapshots[0]["timestamp"],
            "nodes": {s["node"]: s for s in snapshots}
        }
        
        return result
    except Exception as e:
        logger.error(f"Error in step_simulation: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Simulation error: {str(e)}"
        )

@router.get("/state")
async def get_simulation_state() -> Dict:
    """
    Get the current state of the simulation (latest snapshot for each node)
    
    Returns:
        Dictionary with latest snapshot for each node
    """
    try:
        latest_by_node = store.get_latest_by_nodes()
        
        # If no data yet, return empty result
        if not latest_by_node:
            return {
                "tick": 0,
                "nodes": {}
            }
        
        # Get timestamp from any snapshot (they should all be from same tick)
        timestamp = next(iter(latest_by_node.values()))["timestamp"]
        
        return {
            "tick": simulator.tick_count,
            "timestamp": timestamp,
            "nodes": latest_by_node
        }
    except Exception as e:
        logger.error(f"Error in get_simulation_state: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving simulation state: {str(e)}"
        )

@router.get("/history")
async def get_node_history(
    node: str = Query(..., description="Name of the node to get history for"),
    limit: int = Query(200, description="Maximum number of snapshots to return", ge=1, le=500)
) -> Dict:
    """
    Get historical data for a specific node
    
    Args:
        node: Name of the node
        limit: Maximum number of snapshots to return (1-500)
        
    Returns:
        Dictionary with node history data
    """
    try:
        # Verify node exists (simulator has the node definitions)
        if node not in simulator.NODES:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Node '{node}' not found"
            )
            
        # Get history for the node
        history = store.get_node_history(node, limit)
        
        return {
            "node": node,
            "count": len(history),
            "history": history
        }
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error in get_node_history: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving node history: {str(e)}"
        )
