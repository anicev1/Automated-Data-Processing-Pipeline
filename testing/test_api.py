import sys
import os

# add the project folder to the path, so the import works
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from Api.main import app

client = TestClient(app)

def test_get_cities():
    response = client.get("/cities")
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_get_single_city():
    response = client.get("/cities/zurich")
    assert response.status_code == 200
    assert response.json()["city"] == "Zurich"

def test_city_not_found():
    # this city does not exist in the data
    response = client.get("/cities/atlantis")
    assert response.status_code == 404

def test_get_summary():
    response = client.get("/summary")
    assert response.status_code == 200
    assert "hottest_city" in response.json()