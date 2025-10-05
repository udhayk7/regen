# Tests for trade advisor functionality
import sys
import os
import pytest
import numpy as np
from unittest.mock import patch, MagicMock

# Add the parent directory to the path so 'app' can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.advisor.advisor import TradeAdvisor
from app.store import SimulationStore

def test_moving_average_fallback():
    """
    Test the fallback to moving average when there's not enough data for ML
    """
    # Create a mock store for testing
    mock_store = MagicMock()
    
    # Set up mock history with a clear trend
    mock_history = [
        {"node": "TestNode", "surplus_kwh": 1.0},
        {"node": "TestNode", "surplus_kwh": 1.5},
        {"node": "TestNode", "surplus_kwh": 2.0},
        {"node": "TestNode", "surplus_kwh": 2.5},
        {"node": "TestNode", "surplus_kwh": 3.0}
    ]
    
    mock_store.get_node_history.return_value = mock_history
    mock_store.get_node_latest.return_value = mock_history[-1]
    
    # Create the advisor with the mock
    with patch('app.advisor.advisor.store', mock_store):
        advisor = TradeAdvisor()
        
        # Get moving average (should be (1.0+1.5+2.0+2.5+3.0)/5 = 2.0)
        avg = advisor._calculate_moving_average("TestNode")
        assert abs(avg - 2.0) < 0.01
        
        # Test the recommendation with a clearly positive trend
        recommendation = advisor.get_recommendation("TestNode")
        assert recommendation["suggestion"] == "sell"
        assert recommendation["recommended_kwh"] > 0

def test_linear_regression_prediction():
    """
    Test the linear regression prediction with a simulated trend
    """
    # Create a mock store for testing
    mock_store = MagicMock()
    
    # Set up mock history with a linear increasing trend
    timestamps = np.arange(10)
    surpluses = 0.5 * timestamps + 1.0  # Linear trend: y = 0.5x + 1
    
    mock_history = [
        {"node": "TestNode", "surplus_kwh": float(surplus)} 
        for surplus in surpluses
    ]
    
    mock_store.get_node_history.return_value = mock_history
    mock_store.get_node_latest.return_value = mock_history[-1]
    
    # Create the advisor with the mock
    with patch('app.advisor.advisor.store', mock_store):
        advisor = TradeAdvisor()
        
        # Train the model
        success = advisor._train_model("TestNode")
        assert success is True
        
        # Test prediction - should be around 6.0 (next value in sequence)
        # Linear trend: y = 0.5x + 1, at x=10 should be y=0.5*10+1=6
        prediction = advisor._predict_next_surplus("TestNode")
        assert abs(prediction - 6.0) < 0.5  # Allow some small error
        
        # Test recommendation - with an upward trend, should suggest selling
        recommendation = advisor.get_recommendation("TestNode")
        assert recommendation["suggestion"] == "sell"
        assert recommendation["confidence"] > 0.5

def test_advisor_api_integration(mocker):
    """
    Test the advisor API integration with a mock store
    """
    from fastapi.testclient import TestClient
    from app.main import app
    
    # Create a mock store with predictable data
    mock_store = MagicMock()
    mock_history = [
        {"node": "HomeA", "timestamp": "2025-10-04T12:00:00Z", "surplus_kwh": 1.0},
        {"node": "HomeA", "timestamp": "2025-10-04T12:15:00Z", "surplus_kwh": 1.2},
        {"node": "HomeA", "timestamp": "2025-10-04T12:30:00Z", "surplus_kwh": 1.4},
        {"node": "HomeA", "timestamp": "2025-10-04T12:45:00Z", "surplus_kwh": 1.6},
        {"node": "HomeA", "timestamp": "2025-10-04T13:00:00Z", "surplus_kwh": 1.8}
    ]
    
    # The latest snapshot should be a complete one with all required fields
    latest_snapshot = {
        "node": "HomeA", 
        "timestamp": "2025-10-04T13:00:00Z", 
        "generation_kwh": 5.0,
        "consumption_kwh": 3.2,
        "surplus_kwh": 1.8
    }
    
    mock_store.get_node_history.return_value = mock_history
    mock_store.get_node_latest.return_value = latest_snapshot
    mock_store.get_latest_by_nodes.return_value = {"HomeA": latest_snapshot}
    
    # Mock the advisor's recommendation
    mock_recommendation = {
        "node": "HomeA",
        "current_surplus_kwh": 1.8,
        "predicted_next_surplus_kwh": 2.0,
        "suggestion": "sell",
        "confidence": 0.8,
        "recommended_kwh": 1.8
    }
    
    mock_advisor = MagicMock()
    mock_advisor.get_recommendation.return_value = mock_recommendation
    
    # Apply the mocks
    mocker.patch('app.routes.advisor.store', mock_store)
    mocker.patch('app.routes.advisor.advisor', mock_advisor)
    
    # Test with the FastAPI test client
    client = TestClient(app)
    
    # Test the advisor endpoint
    response = client.get("/advisor?sensor_id=HomeA")
    assert response.status_code == 200
    data = response.json()
    
    # Verify the recommendation data
    assert data["node"] == "HomeA"
    assert data["suggestion"] == "sell"
    assert data["confidence"] == 0.8
    assert data["recommended_kwh"] == 1.8
