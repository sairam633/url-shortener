import pytest
from app.main import app
from urllib.parse import urlparse

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_shorten_valid_url(client):
    response = client.post('/api/shorten', json={"url": "https://example.com"})
    assert response.status_code == 201
    data = response.get_json()
    assert "short_code" in data
    assert "short_url" in data

def test_shorten_invalid_url(client):
    response = client.post('/api/shorten', json={"url": "not-a-url"})
    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid URL"

def test_redirect_short_url(client):
    # First, shorten a URL
    post_resp = client.post('/api/shorten', json={"url": "https://example.com"})
    short_code = post_resp.get_json()["short_code"]

    # Then, use the short URL
    response = client.get(f'/{short_code}', follow_redirects=False)
    assert response.status_code == 302
    assert urlparse(response.location).netloc == "example.com"

def test_redirect_not_found(client):
    response = client.get('/nope123')
    assert response.status_code == 404

def test_stats_endpoint(client):
    # Shorten a URL
    post_resp = client.post('/api/shorten', json={"url": "https://example.com"})
    short_code = post_resp.get_json()["short_code"]

    # Trigger some redirects
    for _ in range(3):
        client.get(f'/{short_code}')

    # Get stats
    stats_resp = client.get(f'/api/stats/{short_code}')
    data = stats_resp.get_json()

    assert stats_resp.status_code == 200
    assert data["url"] == "https://example.com"
    assert data["clicks"] == 3
    assert "created_at" in data
