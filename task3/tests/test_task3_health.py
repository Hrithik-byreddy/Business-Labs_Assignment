from task3.app import app


def test_health_route_exists():
    assert any(getattr(route, "path", "") == "/health" for route in app.routes)
