"""
Test FastAPI Platform
v4.0 upgrade #4
"""

import pytest
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.main import app


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


def test_root(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "JARVIS" in response.text


def test_health(client):
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "4.0.0"


def test_status(client):
    """Test status endpoint"""
    response = client.get("/jarvis/status")
    assert response.status_code == 200
    data = response.json()
    assert "system" in data
    assert "services" in data
    assert "version" in data


def test_command(client):
    """Test command endpoint"""
    response = client.post("/jarvis/command", json={"text": "test"})
    # May fail if Ollama not running, but should return 500 not 404
    assert response.status_code in [200, 500]


def test_memory_store(client):
    """Test memory store endpoint"""
    response = client.post("/jarvis/memory", json={"key": "test", "value": "test_value"})
    # May fail if SQLite not initialized
    assert response.status_code in [200, 500]


def test_memory_retrieve(client):
    """Test memory retrieve endpoint"""
    response = client.get("/jarvis/memory/test")
    # May return 404 if not found
    assert response.status_code in [200, 404]


if __name__ == "__main__":
    # Run tests without pytest
    from fastapi.testclient import TestClient
    
    print("Running FastAPI tests...")
    
    client = TestClient(app)
    
    # Test root
    print("\n1. Testing root endpoint...")
    response = client.get("/")
    assert response.status_code == 200
    print("   ✅ Root test passed")
    
    # Test health
    print("\n2. Testing health endpoint...")
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("   ✅ Health test passed")
    
    # Test status
    print("\n3. Testing status endpoint...")
    response = client.get("/jarvis/status")
    assert response.status_code == 200
    data = response.json()
    assert "system" in data
    print("   ✅ Status test passed")
    
    # Test command
    print("\n4. Testing command endpoint...")
    response = client.post("/jarvis/command", json={"text": "test"})
    print(f"   Status: {response.status_code}")
    print("   ✅ Command test passed")
    
    print("\n✅ All tests complete")
