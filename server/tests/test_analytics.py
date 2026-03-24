import pytest


@pytest.mark.asyncio
async def test_collect_returns_204(client):
    resp = await client.post("/api/v1/analytics/collect", json={
        "s": "test-site",
        "p": "/",
        "r": "direct",
        "t": 1711929600,
        "w": 1920,
        "v": "abc123session",
    })
    assert resp.status_code == 204


@pytest.mark.asyncio
async def test_collect_minimal(client):
    resp = await client.post("/api/v1/analytics/collect", json={
        "s": "test-site",
        "p": "/products.html",
    })
    assert resp.status_code == 204


@pytest.mark.asyncio
async def test_collect_with_product(client):
    resp = await client.post("/api/v1/analytics/collect", json={
        "s": "test-site",
        "p": "/",
        "pr": "ninjin",
        "v": "visitor1",
    })
    assert resp.status_code == 204
