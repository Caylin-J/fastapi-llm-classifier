import os
os.environ["PROVIDER"] = "mock"
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_classify_positive():
    payload = {"task": "imdb_sentiment", "text": "I love this film"}
    r = client.post("/classify", json=payload)
    assert r.status_code == 200
    assert r.json()["label"] == "positive"

def test_classify_unknown_task():
    payload = {"task": "unknown", "text": "hello"}
    r = client.post("/classify", json=payload)
    assert r.status_code == 400
