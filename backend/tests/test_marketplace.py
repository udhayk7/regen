import sys
import os
import pytest
from fastapi.testclient import TestClient

# Add the parent directory to the path so 'app' can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app
from app.marketplace import market

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_marketplace():
    """Clear marketplace data before and after each test"""
    market.clear_marketplace()
    yield
    market.clear_marketplace()

def test_create_sell_offer():
    """Test creating a sell offer"""
    response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 5.5, "price_per_kwh": 12.75}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["seller"] == "homeA"
    assert data["amount_kwh"] == 5.5
    assert data["price_per_kwh"] == 12.75
    assert data["status"] == "open"
    assert "id" in data
    assert "timestamp" in data

def test_get_sell_offers():
    """Test getting all sell offers"""
    # Create a few offers
    client.post("/marketplace/sell", json={"seller": "homeA", "amount_kwh": 5, "price_per_kwh": 12})
    client.post("/marketplace/sell", json={"seller": "homeB", "amount_kwh": 3, "price_per_kwh": 11})
    
    response = client.get("/marketplace/offers")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["seller"] == "homeA"
    assert data[1]["seller"] == "homeB"

def test_buy_energy():
    """Test buying energy from a sell offer"""
    # Create a sell offer
    sell_response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 5, "price_per_kwh": 12}
    )
    offer_id = sell_response.json()["id"]
    
    # Buy the energy
    buy_response = client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": offer_id}
    )
    
    assert buy_response.status_code == 200
    trade = buy_response.json()
    assert trade["seller"] == "homeA"
    assert trade["buyer"] == "shop1"
    assert trade["amount_kwh"] == 5
    assert trade["price_per_kwh"] == 12
    assert trade["total_price"] == 60  # 5 kWh * 12 per kWh
    assert trade["verified"] == False
    
    # Check that the offer is now closed
    offers_response = client.get("/marketplace/offers")
    assert len(offers_response.json()) == 0

def test_verify_trade():
    """Test verifying a trade as admin"""
    # Create a sell offer
    sell_response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 5, "price_per_kwh": 12}
    )
    offer_id = sell_response.json()["id"]
    
    # Buy the energy
    buy_response = client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": offer_id}
    )
    trade_id = buy_response.json()["id"]
    
    # Verify the trade as admin
    verify_response = client.post(
        "/marketplace/verify",
        json={"admin": "admin", "trade_id": trade_id}
    )
    
    assert verify_response.status_code == 200
    verified_trade = verify_response.json()
    assert verified_trade["verified"] == True
    assert verified_trade["verified_by"] == "admin"
    assert "verification_time" in verified_trade

def test_non_admin_cannot_verify():
    """Test that non-admin users cannot verify trades"""
    # Create a sell offer
    sell_response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 5, "price_per_kwh": 12}
    )
    offer_id = sell_response.json()["id"]
    
    # Buy the energy
    buy_response = client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": offer_id}
    )
    trade_id = buy_response.json()["id"]
    
    # Try to verify as non-admin
    verify_response = client.post(
        "/marketplace/verify",
        json={"admin": "homeA", "trade_id": trade_id}
    )
    
    assert verify_response.status_code == 403
    assert "Only admins can verify trades" in verify_response.json()["detail"]

def test_buy_nonexistent_offer():
    """Test buying an offer that doesn't exist"""
    response = client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": "nonexistent-id"}
    )
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]

def test_buy_closed_offer():
    """Test buying an offer that's already closed"""
    # Create a sell offer
    sell_response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 5, "price_per_kwh": 12}
    )
    offer_id = sell_response.json()["id"]
    
    # Buy the energy
    client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": offer_id}
    )
    
    # Try to buy it again
    second_buy_response = client.post(
        "/marketplace/buy",
        json={"buyer": "homeB", "offer_id": offer_id}
    )
    
    assert second_buy_response.status_code == 400
    assert "not open" in second_buy_response.json()["detail"]

def test_get_trades():
    """Test getting all trades"""
    # Create a sell offer
    sell_response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 5, "price_per_kwh": 12}
    )
    offer_id = sell_response.json()["id"]
    
    # Buy the energy
    client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": offer_id}
    )
    
    # Get all trades
    trades_response = client.get("/marketplace/trades")
    assert trades_response.status_code == 200
    trades = trades_response.json()
    assert len(trades) == 1
    assert trades[0]["seller"] == "homeA"
    assert trades[0]["buyer"] == "shop1"

def test_get_trades_by_user():
    """Test getting trades for a specific user"""
    # Create two sell offers from different sellers
    sell1_response = client.post(
        "/marketplace/sell",
        json={"seller": "homeA", "amount_kwh": 5, "price_per_kwh": 12}
    )
    sell2_response = client.post(
        "/marketplace/sell",
        json={"seller": "homeB", "amount_kwh": 3, "price_per_kwh": 11}
    )
    
    # Buy both offers
    client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": sell1_response.json()["id"]}
    )
    client.post(
        "/marketplace/buy",
        json={"buyer": "shop1", "offer_id": sell2_response.json()["id"]}
    )
    
    # Get trades for homeA
    homeA_trades = client.get("/marketplace/trades?username=homeA")
    assert homeA_trades.status_code == 200
    assert len(homeA_trades.json()) == 1
    assert homeA_trades.json()[0]["seller"] == "homeA"
    
    # Get trades for shop1
    shop1_trades = client.get("/marketplace/trades?username=shop1")
    assert shop1_trades.status_code == 200
    assert len(shop1_trades.json()) == 2
