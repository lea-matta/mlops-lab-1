import io

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

import src.food11.serve as serve


class FakeModel:
    def predict(self, x):
        assert x.shape == (1, 3, 128, 128)
        return [np.log([0.90] + [0.01] * 10)]


def fixture():
    from pathlib import Path
    path = Path("tests/fixtures/bread.jpg")
    if path.exists():
        return path.read_bytes()
    buf = io.BytesIO()
    Image.new("RGB", (128, 128), (120, 90, 45)).save(buf, format="JPEG")
    return buf.getvalue()


def test_health(monkeypatch):
    monkeypatch.setenv("SKIP_MODEL", "1")
    with TestClient(serve.app) as client:
        assert client.get("/health").json() == {"status": "ok"}


def test_predict_returns_valid_json(monkeypatch):
    monkeypatch.setenv("SKIP_MODEL", "1")
    with TestClient(serve.app) as client:
        monkeypatch.setattr(serve, "model", FakeModel())
        response = client.post("/predict", files={"file": ("bread.jpg", fixture(), "image/jpeg")})
    assert response.status_code == 200
    assert response.json()["category"] == "Bread"
    assert abs(response.json()["confidence"] - 0.90) < 1e-8


def test_model_missing(monkeypatch):
    monkeypatch.setenv("SKIP_MODEL", "1")
    with TestClient(serve.app) as client:
        assert client.post("/predict", files={"file": ("x.jpg", fixture())}).status_code == 503


def test_bad_image(monkeypatch):
    monkeypatch.setenv("SKIP_MODEL", "1")
    with TestClient(serve.app) as client:
        monkeypatch.setattr(serve, "model", FakeModel())
        assert client.post("/predict", files={"file": ("x.jpg", b"broken")}).status_code == 400
