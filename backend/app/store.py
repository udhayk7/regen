# In-memory state store for simulation data
# Provides thread-safe storage for simulation snapshots and trade data

import logging
import threading
import datetime
from collections import deque
from typing import Dict, List, Optional, Any

# Configure logger
logger = logging.getLogger(__name__)

class SimulationStore:
    """
    Thread-safe in-memory store for simulation data
    Stores snapshots and trade information with size limits
    """
    
    def __init__(self, max_snapshots: int = 500, max_trades: int = 50):
        """
        Initialize the store with specified capacity
        
        Args:
            max_snapshots: Maximum number of snapshots to store
            max_trades: Maximum number of trades to store
        """
        self.max_snapshots = max_snapshots
        self.max_trades = max_trades
        
        # Use thread-safe containers
        self._lock = threading.RLock()
        self._snapshots = deque(maxlen=max_snapshots)
        self._trades = deque(maxlen=max_trades)
        
        # Store latest snapshot by node for quick access
        self._latest_by_node: Dict[str, Dict] = {}
        
        # Carbon credits storage
        self._carbon_credits: Dict[str, int] = {}  # Node -> total credits
        self._carbon_transactions = deque(maxlen=1000)  # Credit transactions history
        self._carbon_sell_orders = deque(maxlen=100)  # Sell orders in marketplace
        
        logger.info(f"Initialized SimulationStore with capacity for {max_snapshots} snapshots and {max_trades} trades")
    
    def push_snapshot(self, snapshot: Dict[str, Any]) -> None:
        """
        Add a new snapshot to the store
        
        Args:
            snapshot: Dictionary with snapshot data
        """
        with self._lock:
            # Add to snapshots collection
            self._snapshots.append(snapshot)
            
            # Update latest by node lookup
            node_name = snapshot["node"]
            self._latest_by_node[node_name] = snapshot
            
            logger.debug(f"Stored snapshot for node {node_name} at {snapshot['timestamp']}")
    
    def push_snapshots(self, snapshots: List[Dict[str, Any]]) -> None:
        """
        Add multiple snapshots at once
        
        Args:
            snapshots: List of snapshot dictionaries
        """
        with self._lock:
            for snapshot in snapshots:
                self.push_snapshot(snapshot)
            
            logger.info(f"Stored {len(snapshots)} snapshots")
    
    def get_latest_snapshots(self, n: int = 200) -> List[Dict[str, Any]]:
        """
        Get the n most recent snapshots
        
        Args:
            n: Number of snapshots to return (default 200)
            
        Returns:
            List of snapshot dictionaries, most recent first
        """
        with self._lock:
            # Convert to list and limit by n
            result = list(self._snapshots)[-n:]
            return result
    
    def get_node_latest(self, node: str) -> Optional[Dict[str, Any]]:
        """
        Get the latest snapshot for a specific node
        
        Args:
            node: Name of the node
            
        Returns:
            Latest snapshot for the node or None if not found
        """
        with self._lock:
            return self._latest_by_node.get(node)
    
    def get_latest_by_nodes(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all latest snapshots organized by node
        
        Returns:
            Dictionary with node names as keys and latest snapshots as values
        """
        with self._lock:
            # Return a copy to avoid thread safety issues
            return self._latest_by_node.copy()
    
    def get_node_history(self, node: str, limit: int = 200) -> List[Dict[str, Any]]:
        """
        Get historical snapshots for a specific node
        
        Args:
            node: Name of the node
            limit: Maximum number of snapshots to return
            
        Returns:
            List of snapshots for the specified node, most recent first
        """
        with self._lock:
            # Filter snapshots for the specified node
            node_snapshots = [s for s in self._snapshots if s["node"] == node]
            # Return the most recent ones up to the limit
            return node_snapshots[-limit:]
    
    def push_trade(self, trade: Dict[str, Any]) -> None:
        """
        Record a trade between nodes
        
        Args:
            trade: Dictionary with trade data containing seller, buyer, kwh, price, etc.
        """
        with self._lock:
            self._trades.append(trade)
            logger.info(f"Trade recorded: {trade['seller']} → {trade['buyer']}: {trade['kwh']} kWh at {trade['price']} ₹/kWh")
    
    def get_latest_trades(self, n: int = 50) -> List[Dict[str, Any]]:
        """
        Get the n most recent trades
        
        Args:
            n: Number of trades to return
            
        Returns:
            List of trade dictionaries, most recent first
        """
        with self._lock:
            result = list(self._trades)[-n:]
            return result
    
    def add_credits(self, node: str, credits: int, reason: str, trade_id: Optional[str] = None) -> None:
        """
        Add carbon credits to a node's account and record the transaction
        
        Args:
            node: Node name
            credits: Number of credits to add
            reason: Reason for adding credits
            trade_id: Optional trade ID reference
        """
        if credits <= 0:
            logger.warning(f"Attempted to add non-positive credits ({credits}) to {node}")
            return
            
        with self._lock:
            # Initialize if node doesn't exist
            if node not in self._carbon_credits:
                self._carbon_credits[node] = 0
                
            # Add credits
            self._carbon_credits[node] += credits
            
            # Record transaction
            timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
            transaction = {
                "timestamp": timestamp,
                "node": node,
                "credits": credits,
                "type": "earned",
                "reason": reason,
                "trade_id": trade_id
            }
            self._carbon_transactions.append(transaction)
            
            logger.info(f"Carbon credits: {node} earned {credits} credits - {reason}")
    
    def get_node_credits(self, node: str) -> int:
        """
        Get the current carbon credits balance for a node
        
        Args:
            node: Node name
            
        Returns:
            Number of carbon credits
        """
        with self._lock:
            return self._carbon_credits.get(node, 0)
    
    def get_all_credits(self) -> Dict[str, int]:
        """
        Get carbon credits for all nodes
        
        Returns:
            Dictionary of node names and their carbon credit balances
        """
        with self._lock:
            return self._carbon_credits.copy()
    
    def get_credit_transactions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get recent carbon credit transactions
        
        Args:
            limit: Maximum number of transactions to return
            
        Returns:
            List of transaction dictionaries
        """
        with self._lock:
            transactions = list(self._carbon_transactions)[-limit:]
            return transactions
    
    def post_sell_order(self, node: str, credits: int, price_per_credit: float) -> Dict[str, Any]:
        """
        Post a sell order for carbon credits to the marketplace
        
        Args:
            node: Node name
            credits: Number of credits to sell
            price_per_credit: Price per credit in currency
            
        Returns:
            The created sell order
        """
        with self._lock:
            # Check if node has enough credits
            available_credits = self._carbon_credits.get(node, 0)
            if available_credits < credits:
                raise ValueError(f"Not enough carbon credits. Available: {available_credits}, Requested: {credits}")
            
            # Create sell order
            timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
            order_id = f"order-{len(self._carbon_sell_orders) + 1}-{timestamp[-6:]}"
            
            order = {
                "order_id": order_id,
                "timestamp": timestamp,
                "node": node,
                "credits": credits,
                "price_per_credit": price_per_credit,
                "total_price": round(credits * price_per_credit, 2),
                "status": "active"
            }
            
            # Record the sell order
            self._carbon_sell_orders.append(order)
            
            # Deduct credits from node's balance
            self._carbon_credits[node] -= credits
            
            # Record transaction
            transaction = {
                "timestamp": timestamp,
                "node": node,
                "credits": credits,
                "type": "sell_order",
                "reason": f"Sell order {order_id}: {credits} credits at {price_per_credit} ₹/credit",
                "order_id": order_id
            }
            self._carbon_transactions.append(transaction)
            
            logger.info(f"Carbon marketplace: {node} listed {credits} credits at {price_per_credit} ₹/credit")
            return order
    
    def get_sell_orders(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """
        Get carbon credit sell orders
        
        Args:
            active_only: If True, returns only active orders
            
        Returns:
            List of sell orders
        """
        with self._lock:
            orders = list(self._carbon_sell_orders)
            if active_only:
                orders = [o for o in orders if o["status"] == "active"]
            return orders
    
    def clear(self) -> None:
        """
        Clear all data from the store
        """
        with self._lock:
            self._snapshots.clear()
            self._trades.clear()
            self._latest_by_node.clear()
            self._carbon_credits.clear()
            self._carbon_transactions.clear()
            self._carbon_sell_orders.clear()
            logger.warning("SimulationStore cleared")

# Create a singleton instance
store = SimulationStore()