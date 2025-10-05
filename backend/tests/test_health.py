# Test module for health check endpoint
import sys
import os
import pytest
from fastapi.testclient import TestClient

# Add the parent directory to the path so 'app' can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app

client = TestClient(app)


def test_health_check_endpoint():
    """
    Test the health check endpoint returns expected response.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "microgrid-trade-sim"}


def test_root_health_check_endpoint():
    """
    Test the root level health check endpoint returns expected response.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "microgrid-trade-sim"}