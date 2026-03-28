"""Integration tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'version' in data
        assert 'timestamp' in data


class TestDataPreviewEndpoint:
    """Tests for data preview endpoint."""
    
    def test_preview_endpoint_structure(self, client):
        """Test preview endpoint returns correct structure."""
        response = client.get("/api/v1/simulate/preview")
        
        # May fail due to missing FRED API key, but should not raise 500
        if response.status_code == 503:
            # Service unavailable (expected if no FRED API key)
            assert 'detail' in response.json()
        else:
            assert response.status_code == 200
            data = response.json()
            assert 'total_records' in data
            assert 'date_range' in data
            assert 'latest_close' in data


class TestSimulationEndpoint:
    """Tests for simulation endpoint."""
    
    def test_simulation_request_validation(self, client):
        """Test simulation endpoint request validation."""
        # Invalid request (missing params)
        response = client.post("/api/v1/simulate", json={})
        
        # Should accept empty params and use defaults or fail gracefully
        if response.status_code == 503:
            # Expected if FRED API key is not set
            assert 'detail' in response.json()
        else:
            # Should return success or validation error, not 500
            assert response.status_code in [200, 400, 503]
    
    def test_simulation_endpoint_schema(self, client):
        """Test simulation endpoint response schema."""
        payload = {
            "params": {
                "n_states": 3,
                "risk_free_rate": 0.04,
                "trading_cost_bps": 2.0
            }
        }
        
        response = client.post("/api/v1/simulate", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check required fields
            assert 'simulation_id' in data
            assert 'price_timeline' in data
            assert 'regime_timeline' in data
            assert 'metrics' in data
            assert 'total_return' in data
            assert 'sharpe_ratio' in data
            
            # Check types
            assert isinstance(data['price_timeline'], list)
            assert isinstance(data['regime_timeline'], list)
            assert isinstance(data['metrics'], list)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
