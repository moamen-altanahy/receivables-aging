"""The page's own assets: the compiled TypeScript it loads, and the tag that loads it."""
from fastapi.testclient import TestClient

from app import main
from app.ui import PAGE

client = TestClient(main.app)


def test_the_page_loads_the_compiled_module():
    assert "<script type='module' src='/static/app.js'></script>" in PAGE


def test_the_page_has_no_inline_script_left():
    assert "<script>" not in PAGE


def test_the_module_is_served_as_javascript():
    response = client.get("/static/app.js")
    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    body = response.text
    assert len(body) > 100
    assert "./aging.js" in body and "./order.js" in body


def test_every_module_the_page_needs_is_served():
    for name in ("aging.js", "actions.js", "order.js", "format.js", "badge.js"):
        assert client.get(f"/static/{name}").status_code == 200, name
