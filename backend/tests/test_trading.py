# Tests for the trading engine and related endpoints
import sys
import os
import pytest
from fastapi.testclient import TestClient

# Add the parent directory to the path so 'app' can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.trading.engine import TradingEngine
from app.sim.generator import EnergySimulator
from app.store import store
from app.main import app

client = TestClient(app)

def test_compute_price_variation():
    """
    Test that price computation correctly adjusts based on supply and demand
    """
    # Equal supply and demand -> should give base price
    price1 = TradingEngine.compute_market_price(supply=10.0, demand=10.0)
    assert price1 == 10.0  # Base price
    
    # More demand than supply -> price should increase
    price2 = TradingEngine.compute_market_price(supply=10.0, demand=20.0)
    assert price2 > 10.0
    
    # More supply than demand -> price should decrease
    price3 = TradingEngine.compute_market_price(supply=20.0, demand=10.0)
    assert price3 < 10.0
    
    # Extreme demand -> price should be capped at MAX_PRICE
    price4 = TradingEngine.compute_market_price(supply=10.0, demand=1000.0)
    assert price4 == 50.0  # MAX_PRICE
    
    # Extreme supply -> price should be capped at MIN_PRICE
    price5 = TradingEngine.compute_market_price(supply=1000.0, demand=10.0)
    assert price5 == 3.0  # MIN_PRICE

def test_matching_results_consistency():
    """
    Test that trade matching produces consistent results and trade energy matches supply/demand
    """
    # Create test snapshots with known surpluses/deficits
    snapshots = [
        {
            "timestamp": "2025-10-04T12:00:00Z",
            "node": "HomeA",
            "generation_kwh": 8.0,
            "consumption_kwh": 4.0,
            "surplus_kwh": 4.0  # Seller
        },
        {
            "timestamp": "2025-10-04T12:00:00Z",
            "node": "HomeB",
            "generation_kwh": 5.0,
            "consumption_kwh": 2.0,
            "surplus_kwh": 3.0  # Seller
        },
        {
            "timestamp": "2025-10-04T12:00:00Z",
            "node": "HomeC",
            "generation_kwh": 1.0,
            "consumption_kwh": 4.0,
            "surplus_kwh": -3.0  # Buyer
        },
        {
            "timestamp": "2025-10-04T12:00:00Z",
            "node": "Shop1",
            "generation_kwh": 2.0,
            "consumption_kwh": 6.0,
            "surplus_kwh": -4.0  # Buyer
        },
        {
            "timestamp": "2025-10-04T12:00:00Z",
            "node": "EVStation",
            "generation_kwh": 0.5,
            "consumption_kwh": 0.6,
            "surplus_kwh": -0.1  # Not enough deficit to be a buyer
        }
    ]
    
    # Calculate total sellable energy
    total_supply = sum(s["surplus_kwh"] for s in snapshots if s["surplus_kwh"] >= 0.1)
    
    # Calculate total buyable energy
    total_demand = sum(abs(s["surplus_kwh"]) for s in snapshots if s["surplus_kwh"] <= -0.1)
    
    # Execute matching
    trades, price = TradingEngine.match_buyers_sellers(snapshots)
    
    # Verify matching results
    assert len(trades) > 0
    
    # Calculate total traded energy
    total_traded = sum(trade["kwh"] for trade in trades)
    
    # Total traded should be the minimum of supply and demand
    expected_traded = min(total_supply, total_demand)
    assert abs(total_traded - expected_traded) < 0.01  # Allow for small rounding differences

def test_api_trade_run_endpoint():
    """
    Test the /trade/run API endpoint
    """
    # First run a simulation step to have data
    client.get("/simulate/step")
    
    # Now run trading
    response = client.post("/trade/run")
    assert response.status_code == 200
    
    data = response.json()
    assert "executed_trades" in data
    assert "market_price" in data
    assert "total_energy_traded" in data
    
    # Check that trades were recorded in the store
    response = client.get("/trade/history?limit=10")
    assert response.status_code == 200
    history = response.json()
    assert "trades" in history
    
    # If trades were executed, they should appear in history
    if data["executed_trades"] > 0:
        assert len(history["trades"]) > 0
