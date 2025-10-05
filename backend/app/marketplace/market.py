import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging
from fastapi import HTTPException

# Configure logging
logger = logging.getLogger(__name__)

# In-memory storage for marketplace data
SELL_OFFERS: List[Dict[str, Any]] = []
BUY_ORDERS: List[Dict[str, Any]] = []
BUY_REQUESTS: List[Dict[str, Any]] = []
VERIFIED_TRADES: List[Dict[str, Any]] = []

# New in-memory data structure to store user energy profiles
USER_ENERGY = {
  "homeA": {"generated": 5.0, "consumed": 3.5, "available": 1.5},
  "homeB": {"generated": 4.0, "consumed": 3.8, "available": 0.2},
  "homeC": {"generated": 6.0, "consumed": 4.2, "available": 1.8},
  "shop1": {"generated": 0.0, "consumed": 5.5, "available": -5.5},
  "evstation": {"generated": 0.0, "consumed": 4.0, "available": -4.0}
}

def generate_id() -> str:
    """Generate a unique ID for marketplace items"""
    return str(uuid.uuid4())

def get_current_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.utcnow().isoformat() + "Z"

def create_sell_offer(seller: str, amount_kwh: float, price_per_kwh: float) -> Dict[str, Any]:
    """Create a new sell offer in the marketplace"""
    # Validate inputs
    if amount_kwh <= 0:
        raise ValueError("Amount must be greater than zero")
    if price_per_kwh <= 0:
        raise ValueError("Price must be greater than zero")
    
    # Check if seller exists in USER_ENERGY
    if seller not in USER_ENERGY:
        # Initialize user if not present
        USER_ENERGY[seller] = {"generated": amount_kwh, "consumed": 0, "available": amount_kwh}
    
    # Check if seller has enough energy to sell
    if amount_kwh > USER_ENERGY[seller]["available"]:
        available = USER_ENERGY[seller]["available"]
        raise HTTPException(
            status_code=400, 
            detail=f"Not enough energy to sell. You only have {available} kWh available."
        )
    
    offer = {
        "id": generate_id(),
        "seller": seller,
        "amount_kwh": round(amount_kwh, 2),
        "price_per_kwh": round(price_per_kwh, 2),
        "timestamp": get_current_timestamp(),
        "status": "open"
    }
    
    # Reduce available energy for seller
    USER_ENERGY[seller]["available"] -= amount_kwh
    
    SELL_OFFERS.append(offer)
    logger.info(f"New sell offer created: {offer['id']} by {seller} for {amount_kwh} kWh")
    
    # Add remaining_kwh field in response
    offer["remaining_kwh"] = round(USER_ENERGY[seller]["available"], 2)
    
    return offer

def get_open_sell_offers() -> List[Dict[str, Any]]:
    """Get all open sell offers"""
    return [offer for offer in SELL_OFFERS if offer["status"] == "open"]

def get_sell_offer_by_id(offer_id: str) -> Optional[Dict[str, Any]]:
    """Get a specific sell offer by ID"""
    for offer in SELL_OFFERS:
        if offer["id"] == offer_id:
            return offer
    return None

def create_buy_order(buyer: str, amount_kwh: float, price_limit: float) -> Dict[str, Any]:
    """Create a new buy order in the marketplace"""
    # Validate inputs
    if amount_kwh <= 0:
        raise ValueError("Amount must be greater than zero")
    if price_limit <= 0:
        raise ValueError("Price limit must be greater than zero")
    
    order = {
        "id": generate_id(),
        "buyer": buyer,
        "amount_kwh": round(amount_kwh, 2),
        "price_limit": round(price_limit, 2),
        "timestamp": get_current_timestamp(),
        "status": "open"
    }
    
    BUY_ORDERS.append(order)
    logger.info(f"New buy order created: {order['id']} by {buyer} for {amount_kwh} kWh")
    return order

def create_buy_request(buyer: str, offer_id: str, requested_kwh: float) -> Dict[str, Any]:
    """Create a new buy request for a specific offer"""
    # Find the sell offer
    offer = get_sell_offer_by_id(offer_id)
    if not offer:
        raise HTTPException(status_code=404, detail=f"Sell offer with ID {offer_id} not found")
    
    # Check if offer is still open
    if offer["status"] != "open":
        raise HTTPException(status_code=400, detail=f"Sell offer with ID {offer_id} is not open")
    
    # Validate requested amount
    if requested_kwh <= 0:
        raise ValueError("Requested amount must be greater than zero")
    
    if requested_kwh > offer["amount_kwh"]:
        raise ValueError(f"Requested amount ({requested_kwh} kWh) exceeds available amount ({offer['amount_kwh']} kWh)")
    
    # Create the request
    request = {
        "id": generate_id(),
        "buyer": buyer,
        "seller": offer["seller"],
        "offer_id": offer_id,
        "original_amount_kwh": offer["amount_kwh"],
        "requested_kwh": round(requested_kwh, 2),
        "price_per_kwh": offer["price_per_kwh"],
        "timestamp": get_current_timestamp(),
        "status": "pending"
    }
    
    BUY_REQUESTS.append(request)
    logger.info(f"New buy request created: {request['id']} by {buyer} for {requested_kwh} kWh from {offer['seller']}")
    return request

def get_all_buy_requests() -> List[Dict[str, Any]]:
    """Get all buy requests"""
    return [req for req in BUY_REQUESTS if req["status"] == "pending"]

def get_buy_requests_by_seller(seller: str) -> List[Dict[str, Any]]:
    """Get all pending buy requests for a specific seller"""
    return [req for req in BUY_REQUESTS if req["seller"] == seller and req["status"] == "pending"]

def get_buy_request_by_id(request_id: str) -> Optional[Dict[str, Any]]:
    """Get a specific buy request by ID"""
    for req in BUY_REQUESTS:
        if req["id"] == request_id:
            return req
    return None

def accept_buy_request(request_id: str) -> Dict[str, Any]:
    """Accept a buy request and execute the trade"""
    # Find the request
    request = get_buy_request_by_id(request_id)
    if not request:
        raise HTTPException(status_code=404, detail=f"Buy request with ID {request_id} not found")
    
    # Check if request is still pending
    if request["status"] != "pending":
        raise HTTPException(status_code=400, detail=f"Buy request with ID {request_id} is not pending")
    
    # Find the sell offer
    offer = get_sell_offer_by_id(request["offer_id"])
    if not offer:
        raise HTTPException(status_code=404, detail=f"Sell offer with ID {request['offer_id']} not found")
    
    # Check if offer is still open
    if offer["status"] != "open":
        raise HTTPException(status_code=400, detail=f"Sell offer with ID {request['offer_id']} is not open")
    
    # Check if requested amount is still available
    if request["requested_kwh"] > offer["amount_kwh"]:
        raise HTTPException(
            status_code=400, 
            detail=f"Requested amount ({request['requested_kwh']} kWh) exceeds available amount ({offer['amount_kwh']} kWh)"
        )
    
    # Execute the trade
    trade = {
        "id": generate_id(),
        "seller": request["seller"],
        "buyer": request["buyer"],
        "amount_kwh": request["requested_kwh"],
        "price_per_kwh": request["price_per_kwh"],
        "total_price": round(request["requested_kwh"] * request["price_per_kwh"], 2),
        "timestamp": get_current_timestamp(),
        "verified": False,
        "request_id": request_id,
        "offer_id": request["offer_id"]
    }
    
    # Update the sell offer
    if request["requested_kwh"] >= offer["amount_kwh"]:
        # If all energy is purchased, close the offer
        offer["status"] = "closed"
    else:
        # Otherwise, reduce the available amount
        offer["amount_kwh"] -= request["requested_kwh"]
    
    # Update the request status
    request["status"] = "accepted"
    
    # Update USER_ENERGY for both seller and buyer
    requested_kwh = request["requested_kwh"]
    seller = request["seller"]
    buyer = request["buyer"]
    
    # Initialize buyer if not present
    if buyer not in USER_ENERGY:
        USER_ENERGY[buyer] = {"generated": 0, "consumed": 0, "available": 0}
    
    # Transfer energy from seller to buyer
    USER_ENERGY[buyer]["available"] += requested_kwh
    
    # Calculate CO₂ saved and credits
    co2_saved = requested_kwh * 0.9  # 0.9 kg CO2 per kWh
    credits = round(co2_saved / 5, 2)  # 5 kg CO2 = 1 credit
    
    # Add CO2 and credits info to trade
    trade["co2_saved"] = round(co2_saved, 2)
    trade["credits_earned"] = credits
    
    # Check if buyer now has energy surplus
    energy_surplus = False
    if USER_ENERGY[buyer]["available"] > 0:
        energy_surplus = True
        trade["energy_surplus"] = True
    
    # Add the trade to verified trades
    VERIFIED_TRADES.append(trade)
    
    logger.info(f"Buy request {request_id} accepted: Trade {trade['id']} executed between {request['buyer']} and {request['seller']}")
    return trade

def reject_buy_request(request_id: str) -> Dict[str, Any]:
    """Reject a buy request"""
    # Find the request
    request = get_buy_request_by_id(request_id)
    if not request:
        raise HTTPException(status_code=404, detail=f"Buy request with ID {request_id} not found")
    
    # Check if request is still pending
    if request["status"] != "pending":
        raise HTTPException(status_code=400, detail=f"Buy request with ID {request_id} is not pending")
    
    # Update the request status
    request["status"] = "rejected"
    request["rejected_at"] = get_current_timestamp()
    
    logger.info(f"Buy request {request_id} rejected by {request['seller']}")
    return request

def execute_trade(buyer: str, offer_id: str) -> Dict[str, Any]:
    """Execute a trade between a buyer and a sell offer"""
    # Find the sell offer
    offer = get_sell_offer_by_id(offer_id)
    if not offer:
        raise HTTPException(status_code=404, detail=f"Sell offer with ID {offer_id} not found")
    
    # Check if offer is still open
    if offer["status"] != "open":
        raise HTTPException(status_code=400, detail=f"Sell offer with ID {offer_id} is not open")
    
    # Create the trade
    trade = {
        "id": generate_id(),
        "seller": offer["seller"],
        "buyer": buyer,
        "amount_kwh": offer["amount_kwh"],
        "price_per_kwh": offer["price_per_kwh"],
        "total_price": round(offer["amount_kwh"] * offer["price_per_kwh"], 2),
        "timestamp": get_current_timestamp(),
        "verified": False,
        "offer_id": offer_id
    }
    
    # Mark the sell offer as closed
    offer["status"] = "closed"
    
    # Update USER_ENERGY for buyer
    amount_kwh = offer["amount_kwh"]
    seller = offer["seller"]
    
    # Initialize buyer if not present
    if buyer not in USER_ENERGY:
        USER_ENERGY[buyer] = {"generated": 0, "consumed": 0, "available": 0}
    
    # Transfer energy to buyer
    USER_ENERGY[buyer]["available"] += amount_kwh
    
    # Calculate CO₂ saved and credits
    co2_saved = amount_kwh * 0.9  # 0.9 kg CO2 per kWh
    credits = round(co2_saved / 5, 2)  # 5 kg CO2 = 1 credit
    
    # Add CO2 and credits info to trade
    trade["co2_saved"] = round(co2_saved, 2)
    trade["credits_earned"] = credits
    
    # Check if buyer now has energy surplus
    energy_surplus = False
    if USER_ENERGY[buyer]["available"] > 0:
        energy_surplus = True
        trade["energy_surplus"] = True
    
    # Add the trade to verified trades
    VERIFIED_TRADES.append(trade)
    
    logger.info(f"Trade executed: {trade['id']} between {buyer} and {offer['seller']}")
    return trade

def verify_trade(admin: str, trade_id: str) -> Dict[str, Any]:
    """Verify a trade (admin only)"""
    # Find the trade
    for trade in VERIFIED_TRADES:
        if trade["id"] == trade_id:
            # Check if already verified
            if trade["verified"]:
                raise HTTPException(status_code=400, detail=f"Trade {trade_id} is already verified")
            
            # Mark as verified
            trade["verified"] = True
            trade["verified_by"] = admin
            trade["verification_time"] = get_current_timestamp()
            
            logger.info(f"Trade {trade_id} verified by admin {admin}")
            return trade
    
    # If we get here, trade was not found
    raise HTTPException(status_code=404, detail=f"Trade with ID {trade_id} not found")

def get_all_trades() -> List[Dict[str, Any]]:
    """Get all trades"""
    return VERIFIED_TRADES

def get_trades_by_user(username: str) -> List[Dict[str, Any]]:
    """Get all trades involving a specific user"""
    return [
        trade for trade in VERIFIED_TRADES 
        if trade["seller"] == username or trade["buyer"] == username
    ]

def get_energy_status() -> Dict[str, Any]:
    """Get energy status for all users"""
    return USER_ENERGY

def get_top_sellers(limit: int = 5) -> List[Dict[str, Any]]:
    """Get top sellers by kWh sold"""
    # Group trades by seller and calculate total kWh sold and earnings
    seller_stats = {}
    
    for trade in VERIFIED_TRADES:
        seller = trade["seller"]
        amount_kwh = trade["amount_kwh"]
        earnings = trade["total_price"]
        
        if seller not in seller_stats:
            seller_stats[seller] = {"user": seller, "total_kwh_sold": 0, "total_earnings": 0}
        
        seller_stats[seller]["total_kwh_sold"] += amount_kwh
        seller_stats[seller]["total_earnings"] += earnings
    
    # Convert to list and sort by total kWh sold
    sellers_list = list(seller_stats.values())
    sellers_list.sort(key=lambda x: x["total_kwh_sold"], reverse=True)
    
    # Return top N sellers
    return sellers_list[:limit]

def get_top_green_houses(limit: int = 5) -> List[Dict[str, Any]]:
    """Get top green houses by carbon credits"""
    # For demo purposes, we'll simulate carbon credits based on trades
    # In a real app, this would come from a carbon credits database
    
    # Calculate carbon credits for each seller (1 kWh = 0.9 kg CO2 avoided = 0.18 credits)
    green_stats = {}
    
    for trade in VERIFIED_TRADES:
        seller = trade["seller"]
        amount_kwh = trade["amount_kwh"]
        co2_avoided = amount_kwh * 0.9  # 0.9 kg CO2 per kWh
        credits = co2_avoided * 0.2  # 0.2 credits per kg CO2 (5 kg CO2 = 1 credit)
        
        if seller not in green_stats:
            green_stats[seller] = {"node": seller, "carbon_credits": 0, "co2_avoided": 0}
        
        green_stats[seller]["carbon_credits"] += round(credits)
        green_stats[seller]["co2_avoided"] += co2_avoided
    
    # Convert to list and sort by carbon credits
    green_list = list(green_stats.values())
    green_list.sort(key=lambda x: x["carbon_credits"], reverse=True)
    
    # Return top N green houses
    return green_list[:limit]

def get_green_efficiency_data(limit: int = 10) -> List[Dict[str, Any]]:
    """Get green efficiency data (CO2 saved per user)"""
    # Calculate CO2 savings for each user
    green_data = {}
    
    for trade in VERIFIED_TRADES:
        seller = trade["seller"]
        amount_kwh = trade["amount_kwh"]
        co2_saved = amount_kwh * 0.9  # 0.9 kg CO2 per kWh
        
        if seller not in green_data:
            green_data[seller] = {
                "user": seller,
                "co2_saved": 0,
                "total_kwh": 0,
                "efficiency_score": 0
            }
        
        green_data[seller]["co2_saved"] += co2_saved
        green_data[seller]["total_kwh"] += amount_kwh
    
    # Calculate efficiency score (CO2 saved per kWh)
    for user in green_data.values():
        if user["total_kwh"] > 0:
            user["efficiency_score"] = round(user["co2_saved"] / user["total_kwh"], 2)
    
    # Convert to list and sort by CO2 saved
    green_list = list(green_data.values())
    green_list.sort(key=lambda x: x["co2_saved"], reverse=True)
    
    # Return top N users
    return green_list[:limit]

# For testing purposes
def clear_marketplace():
    """Clear all marketplace data (for testing)"""
    SELL_OFFERS.clear()
    BUY_ORDERS.clear()
    BUY_REQUESTS.clear()
    VERIFIED_TRADES.clear()
    
    # Reset USER_ENERGY to initial values
    global USER_ENERGY
    USER_ENERGY = {
      "homeA": {"generated": 5.0, "consumed": 3.5, "available": 1.5},
      "homeB": {"generated": 4.0, "consumed": 3.8, "available": 0.2},
      "homeC": {"generated": 6.0, "consumed": 4.2, "available": 1.8},
      "shop1": {"generated": 0.0, "consumed": 5.5, "available": -5.5},
      "evstation": {"generated": 0.0, "consumed": 4.0, "available": -4.0}
    }