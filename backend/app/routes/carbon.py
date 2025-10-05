# Carbon credit API routes
import logging
from typing import Dict, List, Optional, Any

from fastapi import APIRouter, HTTPException, status, Body
from pydantic import BaseModel, Field, validator

from app.carbon.credits import CREDIT_MARKET_PRICE, calculate_market_value
from app.store import store

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/carbon", tags=["carbon"])


class SellOrderRequest(BaseModel):
    """Request model for selling carbon credits"""
    node: str = Field(..., description="Node selling the credits")
    credits: int = Field(..., description="Number of credits to sell", gt=0)
    price_per_credit: float = Field(..., description="Price per credit", gt=0)
    
    @validator('credits')
    def credits_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('credits must be greater than 0')
        return v
    
    @validator('price_per_credit')
    def price_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('price_per_credit must be greater than 0')
        return v


@router.get("/summary")
async def carbon_summary() -> Dict:
    """
    Get summary of carbon credits for all nodes
    
    Returns:
        Dictionary with carbon credit information
    """
    try:
        # Get all credits
        credits_by_node = store.get_all_credits()
        
        # Calculate totals
        total_credits = sum(credits_by_node.values())
        total_co2_avoided = total_credits * 5.0  # Each credit is 5kg CO2
        
        # Get sell orders to show market activity
        sell_orders = store.get_sell_orders()
        
        return {
            "nodes": [
                {"node": node, "credits": credits, "market_value": calculate_market_value(credits)}
                for node, credits in credits_by_node.items()
            ],
            "total_credits": total_credits,
            "total_co2_avoided_kg": total_co2_avoided,
            "credit_market_price": CREDIT_MARKET_PRICE,
            "marketplace": {
                "active_orders": len(sell_orders),
                "credits_for_sale": sum(order["credits"] for order in sell_orders)
            }
        }
    except Exception as e:
        logger.error(f"Error in carbon_summary: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving carbon summary: {str(e)}"
        )


@router.post("/sell")
async def sell_carbon_credits(order: SellOrderRequest) -> Dict:
    """
    Post a sell order for carbon credits to the marketplace
    
    Args:
        order: The sell order details
        
    Returns:
        The created sell order
    """
    try:
        # Validate that the node exists and has enough credits
        node_credits = store.get_node_credits(order.node)
        if node_credits < order.credits:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough carbon credits. Available: {node_credits}, Requested: {order.credits}"
            )
        
        # Create the sell order
        result = store.post_sell_order(
            node=order.node,
            credits=order.credits,
            price_per_credit=order.price_per_credit
        )
        
        return result
    except ValueError as e:
        logger.error(f"Invalid sell order: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error in sell_carbon_credits: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error posting carbon sell order: {str(e)}"
        )


@router.get("/transactions")
async def carbon_transactions(limit: int = 20) -> Dict:
    """
    Get carbon credit transaction history
    
    Args:
        limit: Maximum number of transactions to return
        
    Returns:
        Dictionary with transaction history
    """
    try:
        transactions = store.get_credit_transactions(limit)
        
        return {
            "count": len(transactions),
            "transactions": transactions
        }
    except Exception as e:
        logger.error(f"Error in carbon_transactions: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving carbon transactions: {str(e)}"
        )


@router.get("/marketplace")
async def carbon_marketplace() -> Dict:
    """
    Get carbon credit marketplace data
    
    Returns:
        Dictionary with marketplace orders
    """
    try:
        orders = store.get_sell_orders()
        
        return {
            "count": len(orders),
            "credit_market_price": CREDIT_MARKET_PRICE,
            "orders": orders
        }
    except Exception as e:
        logger.error(f"Error in carbon_marketplace: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving carbon marketplace: {str(e)}"
        )
