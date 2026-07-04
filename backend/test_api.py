from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_trending():
    response = client.get("/recommendations/trending")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_read_products():
    response = client.get("/products")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_read_categories():
    response = client.get("/categories")
    assert response.status_code == 200
