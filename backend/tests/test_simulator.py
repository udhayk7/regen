# Tests for the energy simulator and related endpoints
import sys
import os
import pytest
from fastapi.testclient import TestClient

# Add the parent directory to the path so 'app' can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.sim.generator import EnergySimulator
from app.store import SimulationStore
from app.main import app

client = TestClient(app)

def test_step_returns_5_nodes():
    """
    Test that the simulator step returns data for all 5 nodes
    """
    # Create a simulator instance with a known seed
    sim = EnergySimulator(seed=42)
    
    # Step the simulation
    snapshots = sim.step_simulation()
    
    # Check that we have 5 nodes
    assert len(snapshots) == 5
    
    # Check that all expected nodes are present
    node_names = [s["node"] for s in snapshots]
    expected_nodes = ["HomeA", "HomeB", "HomeC", "Shop1", "EVStation"]
    for expected in expected_nodes:
        assert expected in node_names
    
    # Check that each snapshot has the required fields
    for snapshot in snapshots:
        assert "timestamp" in snapshot
        assert "node" in snapshot
        assert "generation_kwh" in snapshot
        assert "consumption_kwh" in snapshot
        assert "surplus_kwh" in snapshot
        
        # Check that surplus is correctly calculated
        assert round(snapshot["surplus_kwh"], 2) == round(
            snapshot["generation_kwh"] - snapshot["consumption_kwh"], 2
        )

def test_history_length():
    """
    Test that the store properly maintains history within limits
    """
    # Create a store with small capacity for testing
    store = SimulationStore(max_snapshots=10)
    
    # Create a simulator
    sim = EnergySimulator(seed=42)
    
    # Run several simulation steps
    for _ in range(15):  # More than store capacity
        snapshots = sim.step_simulation()
        store.push_snapshots(snapshots)
    
    # Check history length doesn't exceed max capacity
    all_snapshots = store.get_latest_snapshots(1000)  # Try to get more than exists
    assert len(all_snapshots) == 10  # Limited by store capacity
    
    # Check node history
    node_history = store.get_node_history("HomeA", 1000)
    # Should be limited to 2 snapshots per node (10 total snapshots / 5 nodes)
    assert len(node_history) <= 3

def test_api_step_endpoint():
    """
    Test the /simulate/step API endpoint
    """
    response = client.get("/simulate/step")
    assert response.status_code == 200
    
    data = response.json()
    assert "tick" in data
    assert "timestamp" in data
    assert "nodes" in data
    
    # Check that all 5 nodes are present
    assert len(data["nodes"]) == 5
    assert "HomeA" in data["nodes"]
    assert "HomeB" in data["nodes"]
    assert "HomeC" in data["nodes"]
    assert "Shop1" in data["nodes"]
    assert "EVStation" in data["nodes"]

def test_api_state_endpoint():
    """
    Test the /simulate/state API endpoint
    """
    # First step the simulation
    client.get("/simulate/step")
    
    # Now get the state
    response = client.get("/simulate/state")
    assert response.status_code == 200
    
    data = response.json()
    assert "tick" in data
    assert "timestamp" in data
    assert "nodes" in data
    assert len(data["nodes"]) == 5

def test_api_history_endpoint():
    """
    Test the /simulate/history API endpoint
    """
    # Step the simulation multiple times
    for _ in range(3):
        client.get("/simulate/step")
    
    # Get history for a specific node
    response = client.get("/simulate/history?node=HomeA&limit=5")
    assert response.status_code == 200
    
    data = response.json()
    assert data["node"] == "HomeA"
    assert "count" in data
    assert "history" in data
    assert len(data["history"]) > 0
    assert len(data["history"]) <= 5  # Respect the limit

def test_api_history_invalid_node():
    """
    Test the /simulate/history API endpoint with an invalid node
    """
    response = client.get("/simulate/history?node=NonExistentNode&limit=5")
    assert response.status_code == 404
