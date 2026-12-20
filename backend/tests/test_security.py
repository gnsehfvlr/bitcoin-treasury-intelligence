from fastapi import FastAPI
from fastapi.testclient import TestClient
from fastapi.middleware.cors import CORSMiddleware

from app.security import RateLimitMiddleware, SlidingWindowLimiter


def test_rate_limit_enforces_window_per_client():
    limiter = SlidingWindowLimiter(limit=2, window_seconds=60)
    assert limiter.allow("client-a", now=100)
    assert limiter.allow("client-a", now=101)
    assert not limiter.allow("client-a", now=102)
    assert limiter.allow("client-b", now=102)
    assert limiter.allow("client-a", now=160)


def test_rate_limit_response_has_cors_and_retry_header():
    app = FastAPI()
    app.add_middleware(RateLimitMiddleware, limit=2)
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"])

    @app.get("/check")
    def check():
        return {"ok": True}

    with TestClient(app) as client:
        headers = {"Origin": "http://localhost:3000"}
        assert client.get("/check", headers=headers).status_code == 200
        assert client.get("/check", headers=headers).status_code == 200
        limited = client.get("/check", headers=headers)
        assert limited.status_code == 429
        assert limited.headers["Retry-After"] == "60"
        assert limited.headers["Access-Control-Allow-Origin"] == "http://localhost:3000"
