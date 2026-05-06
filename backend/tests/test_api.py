"""FastAPI 路由冒烟测试（无需真实抓取）。"""

from fastapi.testclient import TestClient

from backend.main import app


def test_get_news_empty_ok():
    client = TestClient(app)
    r = client.get("/api/news")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert data["total"] >= 0


def test_get_hot_ok():
    client = TestClient(app)
    r = client.get("/api/news/hot", params={"top_n": 5})
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data["items"], list)
    assert len(data["items"]) <= 5


def test_sources_shape():
    client = TestClient(app)
    r = client.get("/api/sources")
    assert r.status_code == 200
    data = r.json()
    assert "sources" in data
    assert isinstance(data["sources"], list)
    assert "total_articles" in data
