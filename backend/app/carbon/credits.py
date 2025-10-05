# Carbon credits module for renewable energy trading
# Handles conversion of renewable energy to carbon credits

import logging
from typing import Dict, Any, Optional

from app.store import store

# Configure logger
logger = logging.getLogger(__name__)

# Constants for carbon calculations
CO2_AVOIDED_PER_KWH = 0.9  # kg of CO2 avoided per kWh of renewable energy
KG_CO2_PER_CREDIT = 5.0  # kg of CO2 per carbon credit
CREDIT_MARKET_PRICE = 0.01  # ₹ per credit (100 credits = ₹1)

def kwh_to_co2(kwh: float) -> float:
    """
    Convert renewable energy generation (kWh) to CO2 emissions avoided (kg)
    
    Args:
        kwh: Amount of renewable energy in kWh
        
    Returns:
        Equivalent CO2 emissions avoided in kg
    """
    co2_avoided = kwh * CO2_AVOIDED_PER_KWH
    return round(co2_avoided, 2)

def co2_to_credits(kg_co2: float) -> int:
    """
    Convert CO2 emissions avoided to carbon credits
    
    Args:
        kg_co2: Amount of CO2 emissions avoided in kg
        
    Returns:
        Number of carbon credits earned (integer)
    """
    credits = int(kg_co2 / KG_CO2_PER_CREDIT)
    return credits

def kwh_to_credits(kwh: float) -> int:
    """
    Directly convert renewable energy (kWh) to carbon credits
    
    Args:
        kwh: Amount of renewable energy in kWh
        
    Returns:
        Number of carbon credits earned
    """
    co2_avoided = kwh_to_co2(kwh)
    return co2_to_credits(co2_avoided)

def process_trade_credits(trade: Dict[str, Any]) -> None:
    """
    Process carbon credits for a completed trade
    
    Args:
        trade: Dictionary containing trade information
    """
    # Extract trade details
    seller = trade["seller"]
    trade_id = trade["trade_id"]
    kwh = trade["kwh"]
    
    # Calculate carbon credits
    co2_avoided = kwh_to_co2(kwh)
    credits_earned = co2_to_credits(co2_avoided)
    
    if credits_earned > 0:
        # Add credits to seller's account
        reason = f"Trade {trade_id[:8]}: {kwh} kWh sold, {co2_avoided} kg CO2 avoided"
        store.add_credits(seller, credits_earned, reason, trade_id)
        
        logger.info(f"Carbon credits: {seller} earned {credits_earned} credits for {kwh} kWh sold")
    
    return credits_earned

def calculate_market_value(credits: int) -> float:
    """
    Calculate the market value of carbon credits in currency
    
    Args:
        credits: Number of carbon credits
        
    Returns:
        Market value in ₹
    """
    return round(credits * CREDIT_MARKET_PRICE, 2)

def process_new_trade(trade: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process a new trade and add carbon credit information
    
    Args:
        trade: Dictionary containing trade information
        
    Returns:
        Updated trade dictionary with carbon credit information
    """
    # Make a copy of the trade to avoid modifying the original
    updated_trade = trade.copy()
    
    # Calculate CO2 and credits
    kwh = trade["kwh"]
    co2_avoided = kwh_to_co2(kwh)
    credits_earned = co2_to_credits(co2_avoided)
    
    # Add carbon information to the trade
    updated_trade["co2_avoided_kg"] = co2_avoided
    updated_trade["carbon_credits"] = credits_earned
    
    # Process the credits in the store
    process_trade_credits(trade)
    
    return updated_trade
