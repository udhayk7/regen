# End-to-end test for the Microgrid Trade Simulator
import sys
import os
import pytest
from fastapi.testclient import TestClient

# Add the parent directory to the path so 'app' can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app

client = TestClient(app)

def test_end_to_end_flow():
    """
    Test a complete flow from simulation to trading to carbon credits
    """
    # Step 1: Run a simulation step
    step_response = client.get("/simulate/step")
    assert step_response.status_code == 200
    snapshot = step_response.json()
    assert "nodes" in snapshot
    assert len(snapshot["nodes"]) >= 5  # Should have at least 5 nodes
    
    # Check if there's at least one node with surplus
    seller_exists = False
    for node_name, node_data in snapshot["nodes"].items():
        if node_data.get("surplus_kwh", 0) > 0:
            seller_exists = True
            break
    
    # If no seller exists, modify a node to have surplus
    if not seller_exists:
        # Force a step with a surplus for at least one node
        for _ in range(3):  # Try a few more simulation steps
            step_response = client.get("/simulate/step")
            snapshot = step_response.json()
            for node_name, node_data in snapshot["nodes"].items():
                if node_data.get("surplus_kwh", 0) > 0:
                    seller_exists = True
                    break
            if seller_exists:
                break
    
    assert seller_exists, "No node has surplus energy after multiple simulation steps"
    
    # Step 2: Execute a trade
    trade_response = client.post("/trade/run")
    assert trade_response.status_code == 200
    trade_result = trade_response.json()
    
    # Verify trades were executed
    assert "executed_trades" in trade_result
    assert "trades" in trade_result
    
    if trade_result["executed_trades"] > 0:
        # At least one trade was executed
        assert len(trade_result["trades"]) > 0
        
        # Remember the seller from the first trade
        first_trade = trade_result["trades"][0]
        seller_node = first_trade["seller"]
        
        # Step 3: Check carbon summary
        carbon_response = client.get("/carbon/summary")
        assert carbon_response.status_code == 200
        carbon_data = carbon_response.json()
        
        # Verify carbon data structure
        assert "nodes" in carbon_data
        assert "total_credits" in carbon_data
        assert "total_co2_avoided_kg" in carbon_data
        
        # Check that credits were awarded to seller
        seller_credits = 0
        for node_data in carbon_data["nodes"]:
            if node_data["node"] == seller_node:
                seller_credits = node_data["credits"]
                break
        
        # Seller should have received carbon credits
        assert seller_credits > 0, f"Seller {seller_node} did not receive carbon credits after trade"
    else:
        # If no trades were executed, this is not necessarily a failure
        # It could happen if there was insufficient supply or demand
        pytest.skip("No trades were executed, skipping carbon credit verification")

def test_carbon_marketplace_listing():
    """
    Test that carbon credits can be listed in the marketplace
    """
    # First ensure there are carbon credits by running a trade
    step_response = client.get("/simulate/step")
    trade_response = client.post("/trade/run")
    
    # Get carbon summary to find a node with credits
    carbon_response = client.get("/carbon/summary")
    carbon_data = carbon_response.json()
    
    # Find a node with credits
    seller_node = None
    seller_credits = 0
    
    for node_data in carbon_data.get("nodes", []):
        if node_data.get("credits", 0) > 0:
            seller_node = node_data["node"]
            seller_credits = node_data["credits"]
            break
    
    if not seller_node:
        pytest.skip("No node has carbon credits, skipping marketplace test")
        return
    
    # Create a sell order
    sell_data = {
        "node": seller_node,
        "credits": max(1, seller_credits // 2),  # Sell half of available credits
        "price_per_credit": 0.02
    }
    
    sell_response = client.post("/carbon/sell", json=sell_data)
    assert sell_response.status_code == 200
    sell_order = sell_response.json()
    
    # Verify order details
    assert sell_order["node"] == seller_node
    assert sell_order["credits"] == sell_data["credits"]
    assert sell_order["price_per_credit"] == sell_data["price_per_credit"]
    assert "total_price" in sell_order
    assert sell_order["status"] == "active"
    
    # Check marketplace
    marketplace_response = client.get("/carbon/marketplace")
    assert marketplace_response.status_code == 200
    marketplace = marketplace_response.json()
    
    # Verify the order appears in the marketplace
    assert "orders" in marketplace
    assert len(marketplace["orders"]) > 0
    
    # Find our order
    order_found = False
    for order in marketplace["orders"]:
        if order["node"] == seller_node and order["credits"] == sell_data["credits"]:
            order_found = True
            break
    
    assert order_found, "Sell order not found in marketplace"
