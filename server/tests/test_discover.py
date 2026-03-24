import pytest

from app.models.maker import Maker


@pytest.mark.asyncio
async def test_discover_empty(client):
    resp = await client.get("/api/v1/discover")
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert data["makers"] == []


@pytest.mark.asyncio
async def test_discover_returns_listed_makers(client, db):
    maker = Maker(
        maker_id="test-maker",
        site_url="https://example.com",
        site_token="dummy",
        name="Test Maker",
        listing=True,
        region="tokushima",
        category="farm",
    )
    db.add(maker)
    await db.commit()

    resp = await client.get("/api/v1/discover")
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert len(data["makers"]) == 1
    assert data["makers"][0]["maker_id"] == "test-maker"


@pytest.mark.asyncio
async def test_discover_excludes_unlisted(client, db):
    maker = Maker(
        maker_id="hidden",
        site_url="https://hidden.com",
        site_token="dummy",
        name="Hidden",
        listing=False,
    )
    db.add(maker)
    await db.commit()

    resp = await client.get("/api/v1/discover")
    assert resp.status_code == 200
    assert resp.json()["makers"] == []


@pytest.mark.asyncio
async def test_discover_filter_region(client, db):
    db.add(Maker(maker_id="m1", site_url="https://a.com", site_token="d", name="A", listing=True, region="tokushima"))
    db.add(Maker(maker_id="m2", site_url="https://b.com", site_token="d", name="B", listing=True, region="osaka"))
    await db.commit()

    resp = await client.get("/api/v1/discover", params={"region": "tokushima"})
    data = resp.json()
    assert len(data["makers"]) == 1
    assert data["makers"][0]["maker_id"] == "m1"
