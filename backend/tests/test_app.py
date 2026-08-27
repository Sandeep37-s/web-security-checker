import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.security.url_validator import validate_and_normalize_url

client = TestClient(app)


def test_health_endpoint():
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'


def test_rejects_localhost_url():
    with pytest.raises(ValueError):
        validate_and_normalize_url('http://localhost:8000')


def test_rejects_private_ip_address():
    with pytest.raises(ValueError):
        validate_and_normalize_url('http://127.0.0.1')


def test_scan_example_site():
    response = client.post('/api/scan', json={'url': 'https://example.com'})
    assert response.status_code == 200
    data = response.json()
    assert 'score' in data
    assert 'checks' in data
    assert 'status_code' in data
    assert 'response_time_ms' in data
