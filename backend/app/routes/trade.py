# Trade API routes for energy trading functionality
import logging
from typing import Dict, List, Optional

from fastapi import APIRouter, Query, HTTPException, status

from app.trading.engine import trading_engine
from app.store import store

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/trade", tags=["trade"])

@router.post("/run")
async def execute_trading() -> Dict:
    """
    Run the trading engine to match buyers and sellers based on latest snapshots
    
    Returns:
        Dictionary with executed trades and current market price
    """
    try:
        # Get the latest snapshots for all nodes
        all_nodes = store.get_latest_by_nodes()
        
        # Convert to list of snapshots
        snapshots = list(all_nodes.values())
        
        if not snapshots:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No simulation data available. Run simulation steps first."
            )
        
        # Match buyers and sellers
        trades, price = trading_engine.match_buyers_sellers(snapshots)
        
        # Persist trades to store
        trading_engine.execute_trades(trades)
        
        return {
            "executed_trades": len(trades),
            "trades": trades,
            "market_price": price,
            "total_energy_traded": sum(trade["kwh"] for trade in trades) if trades else 0
        }
    except Exception as e:
        logger.error(f"Error in execute_trading: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Trading execution error: {str(e)}"
        )

@router.get("/history")
async def get_trade_history(
    limit: int = Query(50, description="Maximum number of trades to return", ge=1, le=100)
) -> Dict:
    """
    Get historical trade data
    
    Args:
        limit: Maximum number of trades to return (1-100)
        
    Returns:
        Dictionary with trade history data
    """
    try:
        # Get recent trades from store
        trades = store.get_latest_trades(limit)
        
        # Calculate summary statistics
        total_energy = sum(trade["kwh"] for trade in trades) if trades else 0
        avg_price = sum(trade["price"] for trade in trades) / len(trades) if trades else 0
        
        return {
            "count": len(trades),
            "total_energy_kwh": round(total_energy, 2),
            "average_price": round(avg_price, 2) if avg_price else 0,
            "trades": trades
        }
    except Exception as e:
        logger.error(f"Error in get_trade_history: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving trade history: {str(e)}"
        )
