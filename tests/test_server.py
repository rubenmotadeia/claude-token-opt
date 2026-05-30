from fastapi.testclient import TestClient

from claude_token_opt.server import app

client = TestClient(app)


def test_index_returns_html():
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "claude-token-opt" in r.text


def test_count_tokens():
    r = client.post("/api/count", json={"text": "Hello world"})
    assert r.status_code == 200
    data = r.json()
    assert "tokens" in data
    assert data["tokens"] > 0


def test_count_empty():
    r = client.post("/api/count", json={"text": ""})
    assert r.status_code == 200
    assert r.json()["tokens"] == 0


def test_optimize_basic():
    r = client.post("/api/optimize", json={
        "text": "Please just simply explain in order to help me understand.",
    })
    assert r.status_code == 200
    data = r.json()
    assert "result" in data
    assert "stats" in data
    assert data["stats"]["saved"] > 0
    assert data["stats"]["percent_saved"] > 0


def test_optimize_with_options():
    r = client.post("/api/optimize", json={
        "text": "Some text here.\n",
        "strip_comments": True,
        "minify_code": True,
        "convert_json": False,
    })
    assert r.status_code == 200
    assert "result" in r.json()


def test_toon_valid_json():
    r = client.post("/api/toon", json={
        "json_string": '{"name": "Alice", "age": 30}',
    })
    assert r.status_code == 200
    data = r.json()
    assert "result" in data
    assert "stats" in data
    assert data["stats"]["saved"] > 0


def test_toon_invalid_json():
    r = client.post("/api/toon", json={
        "json_string": "not valid {{{",
    })
    assert r.status_code == 400
    assert "error" in r.json()


def test_analyze_basic():
    r = client.post("/api/analyze", json={
        "text": "# Section A\nSome content here.\n\n# Section B\nMore content.\n",
    })
    assert r.status_code == 200
    data = r.json()
    assert "total_tokens" in data
    assert "sections" in data
    assert len(data["sections"]) >= 2
    assert "recommendations" in data


def test_optimize_no_text():
    r = client.post("/api/optimize", json={"text": ""})
    assert r.status_code == 200
    assert r.json()["stats"]["saved"] == 0
