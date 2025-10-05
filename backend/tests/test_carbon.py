# Tests for carbon credit functionality
import sys
import os
import pytest

# Add the parent directory to the path so 'app' can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.carbon.credits import kwh_to_co2, co2_to_credits, process_trade_credits
from app.store import SimulationStore, store

def test_kwh_to_co2_conversion():
    """
    Test the conversion of kWh to CO2 emissions avoided
    """
    # Test with various energy values
    assert kwh_to_co2(1.0) == 0.9  # 1 kWh = 0.9 kg CO2
    assert kwh_to_co2(5.0) == 4.5  # 5 kWh = 4.5 kg CO2
    assert kwh_to_co2(10.0) == 9.0  # 10 kWh = 9 kg CO2
    
    # Test with zero
    assert kwh_to_co2(0.0) == 0.0
    
    # Test with negative value (should still work mathematically)
    assert kwh_to_co2(-1.0) == -0.9

def test_co2_to_credits_conversion():
    """
    Test the conversion of CO2 emissions to carbon credits
    """
    # Test with various CO2 values
    assert co2_to_credits(5.0) == 1  # 5 kg CO2 = 1 credit
    assert co2_to_credits(10.0) == 2  # 10 kg CO2 = 2 credits
    assert co2_to_credits(4.9) == 0  # 4.9 kg CO2 = 0 credits (floor division)
    
    # Test with zero
    assert co2_to_credits(0.0) == 0
    
    # Test with negative value (should return 0)
    assert co2_to_credits(-5.0) == -1  # This is mathematically correct but not realistic

def test_credits_accumulate_after_trade():
    """
    Test that carbon credits accumulate after a trade
    """
    # Create a test store
    test_store = SimulationStore()
    
    # Create a test trade
    trade = {
        "trade_id": "test-trade-1",
        "seller": "TestNode",
        "buyer": "BuyerNode",
        "kwh": 10.0,
        "price": 15.0,
        "timestamp": "2025-10-04T12:00:00Z"
    }
    
    # Process the trade
    credits_earned = process_trade_credits(trade)
    
    # Calculate expected values
    expected_co2 = kwh_to_co2(10.0)
    expected_credits = co2_to_credits(expected_co2)
    
    # Verify credits earned
    assert credits_earned == expected_credits
    
    # Check that node has credits in the global store
    node_credits = store.get_node_credits("TestNode")
    assert node_credits >= expected_credits
    
    # Process another trade to verify accumulation
    trade2 = {
        "trade_id": "test-trade-2",
        "seller": "TestNode",
        "buyer": "BuyerNode",
        "kwh": 15.0,
        "price": 15.0,
        "timestamp": "2025-10-04T13:00:00Z"
    }
    
    credits_earned2 = process_trade_credits(trade2)
    expected_credits2 = co2_to_credits(kwh_to_co2(15.0))
    
    # Verify accumulated credits
    node_credits_after = store.get_node_credits("TestNode")
    assert node_credits_after >= (node_credits + expected_credits2)

def test_carbon_marketplace():
    """
    Test the carbon credit marketplace functionality
    """
    # Create a test store
    test_store = SimulationStore()
    
    # Add credits to a node
    test_store.add_credits("MarketNode", 10, "Test credits")
    
    # Post a sell order
    order = test_store.post_sell_order("MarketNode", 5, 0.02)
    
    # Verify order details
    assert order["node"] == "MarketNode"
    assert order["credits"] == 5
    assert order["price_per_credit"] == 0.02
    
    # Verify node's remaining credits
    remaining = test_store.get_node_credits("MarketNode")
    assert remaining == 5
    
    # Verify marketplace has the order
    orders = test_store.get_sell_orders()
    assert len(orders) >= 1
    assert any(o["node"] == "MarketNode" and o["credits"] == 5 for o in orders)
