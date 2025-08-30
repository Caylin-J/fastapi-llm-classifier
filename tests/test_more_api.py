import os
os.environ["PROVIDER"] = "mock"
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_classify_negative():
    payload = {"task": "imdb_sentiment", "text": "This was a terrible movie"}
    r = client.post("/classify", json=payload)
    assert r.status_code == 200
    assert r.json()["label"] == "negative"


def test_amazon_category_other_fallback():
    payload = {"task": "amazon_category", "text": "An obscure gadget with no clear category"}
    r = client.post("/classify", json=payload)
    assert r.status_code == 200
    assert r.json()["label"] in {"electronics", "books", "clothing", "home", "other"}


def test_validation_error_empty_text():
    payload = {"task": "imdb_sentiment", "text": ""}
    r = client.post("/classify", json=payload)
    assert r.status_code == 422


def test_amazon_category_electronics_keyword():
    payload = {"task": "amazon_category", "text": "This phone is great"}
    r = client.post("/classify", json=payload)
    assert r.status_code == 200
    j = r.json()
    assert j["label"] == "electronics"
    assert "explanation" in j and isinstance(j["explanation"], str)
    assert "confidence" in j and 0.0 <= j["confidence"] <= 1.0


def test_confidence_bounds_sentiment():
    payload = {"task": "imdb_sentiment", "text": "awesome and excellent cinematography"}
    r = client.post("/classify", json=payload)
    assert r.status_code == 200
    j = r.json()
    assert j["label"] == "positive"
    assert 0.0 <= j["confidence"] <= 1.0
