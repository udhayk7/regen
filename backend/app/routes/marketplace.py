from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import logging

from app.marketplace import market
from app.auth.users import get_user_by_username  # Assuming this function exists to validate users

# Configure logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(
    prefix="/marketplace",
    tags=["marketplace"],
    responses={404: {"description": "Not found"}},
)

# Define models
class SellOfferRequest(BaseModel):
    seller: str
    amount_kwh: float = Field(..., gt=0)
    price_per_kwh: float = Field(..., gt=0)

class BuyOrderRequest(BaseModel):
    buyer: str
    offer_id: str

class BuyRequestRequest(BaseModel):
    buyer: str
    offer_id: str
    requested_kwh: float = Field(..., gt=0)

class RequestResponseRequest(BaseModel):
    request_id: str
    action: str  # 'accept' or 'reject'

class TradeVerificationRequest(BaseModel):
    admin: str
    trade_id: str

# Endpoints
@router.post("/sell")
async def create_sell_offer(request: SellOfferRequest):
    """Create a new sell offer in the marketplace"""
    try:
        # In a real app, we would validate the user here
        offer = market.create_sell_offer(
            seller=request.seller,
            amount_kwh=request.amount_kwh,
            price_per_kwh=request.price_per_kwh
        )
        return offer
    except HTTPException as e:
        raise e
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating sell offer: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating sell offer: {str(e)}")

@router.get("/offers")
async def get_sell_offers():
    """Get all open sell offers"""
    return market.get_open_sell_offers()

@router.post("/buy")
async def buy_energy(request: BuyOrderRequest):
    """Execute a trade between a buyer and a sell offer"""
    try:
        # In a real app, we would validate the user here
        trade = market.execute_trade(
            buyer=request.buyer,
            offer_id=request.offer_id
        )
        return trade
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error executing trade: {e}")
        raise HTTPException(status_code=500, detail=f"Error executing trade: {str(e)}")

@router.post("/request")
async def request_to_buy(request: BuyRequestRequest):
    """Create a buy request for a specific offer"""
    try:
        # Validate the requested amount
        offer = market.get_sell_offer_by_id(request.offer_id)
        if not offer:
            raise HTTPException(status_code=404, detail=f"Offer with ID {request.offer_id} not found")
        
        if request.requested_kwh > offer["amount_kwh"]:
            raise HTTPException(
                status_code=400, 
                detail=f"Requested amount ({request.requested_kwh} kWh) exceeds available amount ({offer['amount_kwh']} kWh)"
            )
        
        # Create the buy request
        buy_request = market.create_buy_request(
            buyer=request.buyer,
            offer_id=request.offer_id,
            requested_kwh=request.requested_kwh
        )
        
        return buy_request
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error creating buy request: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating buy request: {str(e)}")

@router.get("/requests")
async def get_buy_requests(seller: Optional[str] = None):
    """Get buy requests, optionally filtered by seller"""
    try:
        if seller:
            return market.get_buy_requests_by_seller(seller)
        return market.get_all_buy_requests()
    except Exception as e:
        logger.error(f"Error fetching buy requests: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching buy requests: {str(e)}")

@router.post("/respond")
async def respond_to_request(request: RequestResponseRequest):
    """Respond to a buy request (accept or reject)"""
    try:
        if request.action not in ["accept", "reject"]:
            raise HTTPException(status_code=400, detail="Action must be either 'accept' or 'reject'")
        
        # Process the response
        if request.action == "accept":
            result = market.accept_buy_request(request.request_id)
        else:
            result = market.reject_buy_request(request.request_id)
        
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error responding to request: {e}")
        raise HTTPException(status_code=500, detail=f"Error responding to request: {str(e)}")

@router.get("/trades")
async def get_trades(username: Optional[str] = None):
    """Get all trades or trades for a specific user"""
    if username:
        return market.get_trades_by_user(username)
    return market.get_all_trades()

@router.post("/verify")
async def verify_trade(request: TradeVerificationRequest):
    """Verify a trade (admin only)"""
    try:
        # Check if user is admin
        # In a real app, we would use proper authentication
        if request.admin != "admin":
            raise HTTPException(status_code=403, detail="Only admins can verify trades")
        
        trade = market.verify_trade(
            admin=request.admin,
            trade_id=request.trade_id
        )
        return trade
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error verifying trade: {e}")
        raise HTTPException(status_code=500, detail=f"Error verifying trade: {str(e)}")

@router.get("/top_sellers")
async def get_top_sellers():
    """Get leaderboard data for top sellers and top green houses"""
    try:
        # Get top sellers by kWh sold
        top_sellers = market.get_top_sellers(limit=5)
        
        # Get top green houses by carbon credits
        top_green_houses = market.get_top_green_houses(limit=5)
        
        return {
            "topSellers": top_sellers,
            "topGreenHouses": top_green_houses
        }
    except Exception as e:
        logger.error(f"Error fetching leaderboard data: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching leaderboard data: {str(e)}")

@router.get("/leaderboard")
async def get_leaderboard():
    """Get comprehensive leaderboard data including top sellers and green efficiency"""
    try:
        # Get top sellers by kWh sold
        top_sellers = market.get_top_sellers(limit=10)
        
        # Get green efficiency data (CO2 saved)
        green_efficiency = market.get_green_efficiency_data(limit=10)
        
        return {
            "top_sellers": top_sellers,
            "green_efficiency": green_efficiency
        }
    except Exception as e:
        logger.error(f"Error fetching leaderboard data: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching leaderboard data: {str(e)}")

@router.get("/energy_status")
async def get_energy_status(username: Optional[str] = None):
    """Get energy status for all users or a specific user"""
    try:
        energy_data = market.get_energy_status()
        
        # If username is provided, return only that user's data
        if username:
            if username in energy_data:
                return {username: energy_data[username]}
            else:
                raise HTTPException(status_code=404, detail=f"User {username} not found")
        
        return energy_data
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error fetching energy status: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching energy status: {str(e)}")

# For testing purposes
@router.delete("/clear", include_in_schema=False)
async def clear_marketplace():
    """Clear all marketplace data (for testing)"""
    market.clear_marketplace()
    return {"status": "cleared"}