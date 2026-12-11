from task1.app import app


def test_health_schema():
    route = next(route for route in app.routes if getattr(route, "path", "") == "/health")
    assert route is not None
