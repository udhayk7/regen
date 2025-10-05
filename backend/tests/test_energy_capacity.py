import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.marketplace import market

client = TestClient(app)

def setup_function():
    """Clear marketplace data before each test"""
    market.clear_marketplace()

def test_energy_status_endpoint():
    """Test the energy status endpoint"""
    response = client.get("/marketplace/energy_status")
    assert response.status_code == 200
    data = response.json()
    
    # Check if homeA has the expected values
    assert "homeA" in data
    assert data["homeA"]["generated"] == 5.0
    assert data["homeA"]["consumed"] == 3.5
    assert data["homeA"]["available"] == 1.5

def test_energy_validation_on_sell():
    """Test that selling validates against available energy"""
    # Try to sell more energy than available
    response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 2.0, "price_per_kwh": 10.0}
    )
    assert response.status_code == 400
    assert "Not enough energy" in response.json()["detail"]
    
    # Sell an acceptable amount
    response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 1.0, "price_per_kwh": 10.0}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["remaining_kwh"] == 0.5
    
    # Check energy status after selling
    response = client.get("/marketplace/energy_status")
    assert response.status_code == 200
    data = response.json()
    assert data["homeA"]["available"] == 0.5

def test_energy_transfer_on_trade():
    """Test that energy is transferred during trade"""
    # First create a sell offer
    response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 1.0, "price_per_kwh": 10.0}
    )
    assert response.status_code == 200
    offer_id = response.json()["id"]
    
    # Execute a trade
    response = client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": offer_id}
    )
    assert response.status_code == 200
    
    # Check energy status after trade
    response = client.get("/marketplace/energy_status")
    assert response.status_code == 200
    data = response.json()
    
    # HomeA's available energy should be 0.5 (1.5 - 1.0)
    assert data["homeA"]["available"] == 0.5
    
    # Shop1's available energy should be -4.5 (-5.5 + 1.0)
    assert data["shop1"]["available"] == -4.5

def test_energy_transfer_on_request_accept():
    """Test that energy is transferred when a buy request is accepted"""
    # First create a sell offer
    response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 1.0, "price_per_kwh": 10.0}
    )
    assert response.status_code == 200
    offer_id = response.json()["id"]
    
    # Create a buy request for part of the offer
    response = client.post(
        "/marketplace/request",
        json={"buyer": "shop1", "offer_id": offer_id, "requested_kwh": 0.5}
    )
    assert response.status_code == 200
    request_id = response.json()["id"]
    
    # Accept the request
    response = client.post(
        "/marketplace/respond",
        json={"request_id": request_id, "action": "accept"}
    )
    assert response.status_code == 200
    trade = response.json()
    
    # Check that CO2 and credits are calculated correctly
    assert "co2_saved" in trade
    assert trade["co2_saved"] == 0.45  # 0.5 kWh * 0.9
    assert "credits_earned" in trade
    assert trade["credits_earned"] == 0.09  # 0.45 kg CO2 / 5
    
    # Check energy status after accepting request
    response = client.get("/marketplace/energy_status")
    assert response.status_code == 200
    data = response.json()
    
    # HomeA's available energy should be 0.5 (1.5 - 1.0 from offer creation)
    assert data["homeA"]["available"] == 0.5
    
    # Shop1's available energy should be -5.0 (-5.5 + 0.5)
    assert data["shop1"]["available"] == -5.0

def test_energy_surplus_detection():
    """Test that energy surplus is detected when buyer's available energy becomes positive"""
    # First create a sell offer
    response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 1.0, "price_per_kwh": 10.0}
    )
    assert response.status_code == 200
    offer_id = response.json()["id"]
    
    # Execute a trade with a buyer who will have surplus after trade
    # Create a new buyer with just enough negative energy that this trade will make them positive
    market.USER_ENERGY["newbuyer"] = {"generated": 0, "consumed": 0.5, "available": -0.5}
    
    response = client.post(
        "/marketplace/buy",
        json={"buyer": "newbuyer", "offer_id": offer_id}
    )
    assert response.status_code == 200
    trade = response.json()
    
    # Check that energy surplus is detected
    assert "energy_surplus" in trade
    assert trade["energy_surplus"] is True
    
    # Check energy status after trade
    response = client.get("/marketplace/energy_status")
    assert response.status_code == 200
    data = response.json()
    
    # newbuyer's available energy should be 0.5 (-0.5 + 1.0)
    assert data["newbuyer"]["available"] == 0.5
