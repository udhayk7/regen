# Trading engine module for energy marketplace
# Handles price computation and matching of buyers and sellers

import datetime
import logging
import uuid
from typing import Dict, List, Tuple, Any

from app.store import store
from app.carbon.credits import process_new_trade

# Configure logger
logger = logging.getLogger(__name__)

# Constants for pricing
BASE_PRICE = 10.0  # Base price in ₹/kWh
PRICE_ADJUSTMENT_FACTOR = 0.25  # Price adjustment per kWh imbalance
MIN_PRICE = 3.0  # Minimum allowed price in ₹/kWh
MAX_PRICE = 50.0  # Maximum allowed price in ₹/kWh

# Trading thresholds
SURPLUS_THRESHOLD = 0.1  # kWh - Minimum surplus to be a seller
DEFICIT_THRESHOLD = -0.1  # kWh - Maximum deficit to be a buyer

class TradingEngine:
    """
    Engine for computing energy prices and matching buyers with sellers
    """
    
    @staticmethod
    def compute_market_price(supply: float, demand: float) -> float:
        """
        Compute the current market price based on supply and demand balance
        
        Args:
            supply: Total supply in kWh
            demand: Total demand in kWh (positive value)
            
        Returns:
            Calculated price in ₹/kWh within allowed range
        """
        # Calculate imbalance (positive if demand > supply, negative if supply > demand)
        imbalance = demand - supply
        
        # Adjust price based on imbalance
        price = BASE_PRICE + (imbalance * PRICE_ADJUSTMENT_FACTOR)
        
        # Clamp to allowed range
        price = max(MIN_PRICE, min(MAX_PRICE, price))
        
        logger.info(f"Market price computed: {price:.2f} ₹/kWh (Supply: {supply:.2f} kWh, Demand: {demand:.2f} kWh)")
        return round(price, 2)
    
    @staticmethod
    def match_buyers_sellers(snapshots: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], float]:
        """
        Match buyers and sellers using a greedy algorithm
        
        Args:
            snapshots: List of node snapshots with energy data
            
        Returns:
            Tuple of (list of executed trades, current market price)
        """
        # Extract sellers and buyers from snapshots
        sellers = []
        buyers = []
        total_supply = 0.0
        total_demand = 0.0
        
        for snapshot in snapshots:
            surplus = snapshot["surplus_kwh"]
            node = snapshot["node"]
            
            if surplus >= SURPLUS_THRESHOLD:
                # Node is a seller
                sellers.append({
                    "node": node,
                    "available_kwh": surplus,
                    "snapshot": snapshot
                })
                total_supply += surplus
            elif surplus <= DEFICIT_THRESHOLD:
                # Node is a buyer (deficit is represented as negative surplus)
                deficit = abs(surplus)  # Convert to positive value for easier handling
                buyers.append({
                    "node": node,
                    "needed_kwh": deficit,
                    "snapshot": snapshot
                })
                total_demand += deficit
        
        # Compute the current market price based on overall supply and demand
        price = TradingEngine.compute_market_price(total_supply, total_demand)
        
        # If no trades possible, return empty list
        if not sellers or not buyers:
            logger.info("No trades possible: insufficient buyers or sellers")
            return [], price
        
        # Sort sellers by largest surplus (largest first)
        sellers.sort(key=lambda s: s["available_kwh"], reverse=True)
        
        # Sort buyers by largest deficit (largest first)
        buyers.sort(key=lambda b: b["needed_kwh"], reverse=True)
        
        # Match buyers and sellers
        trades = []
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        # Keep track of sellers and buyers that are already matched
        seller_idx = 0
        buyer_idx = 0
        
        while seller_idx < len(sellers) and buyer_idx < len(buyers):
            seller = sellers[seller_idx]
            buyer = buyers[buyer_idx]
            
            # Calculate how much energy can be traded
            trade_amount = min(seller["available_kwh"], buyer["needed_kwh"])
            
            if trade_amount >= 0.01:  # Minimum trade amount to avoid micro-transactions
                # Create trade record
                trade_id = str(uuid.uuid4())
                
                trade = {
                    "trade_id": trade_id,
                    "seller": seller["node"],
                    "buyer": buyer["node"],
                    "kwh": round(trade_amount, 2),
                    "price": price,
                    "timestamp": timestamp,
                    "total_amount": round(trade_amount * price, 2)  # Total amount in ₹
                }
                
                trades.append(trade)
                
                # Update available amounts
                seller["available_kwh"] -= trade_amount
                buyer["needed_kwh"] -= trade_amount
                
                # If seller has no more energy to sell, move to next seller
                if seller["available_kwh"] < 0.01:
                    seller_idx += 1
                
                # If buyer has fulfilled their need, move to next buyer
                if buyer["needed_kwh"] < 0.01:
                    buyer_idx += 1
            else:
                # No meaningful trade possible between current buyer and seller
                break
        
        # Log results
        logger.info(f"Matching completed: {len(trades)} trades executed for {sum(t['kwh'] for t in trades):.2f} kWh")
        
        return trades, price
    
    @staticmethod
    def execute_trades(trades: List[Dict[str, Any]]) -> None:
        """
        Execute trades and persist them to the store
        
        Args:
            trades: List of trade records
        """
        for trade in trades:
            # Process carbon credits for this trade
            updated_trade = process_new_trade(trade)
            
            # Store the trade with carbon information
            store.push_trade(updated_trade)


# Create a singleton instance
trading_engine = TradingEngine()
