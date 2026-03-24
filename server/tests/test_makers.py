import pytest

from app.models.maker import Maker


@pytest.mark.asyncio
async def test_get_maker_not_found(client):
    resp = await client.get("/api/v1/makers/nonexistent")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_maker(client, db):
    maker = Maker(
        maker_id="awa-farm",
        site_url="https://awa-farm.aiseed.jp",
        site_token="dummy",
        name="阿波ファーム",
        description="有機野菜",
        region="tokushima",
        category="farm",
    )
    db.add(maker)
    await db.commit()

    resp = await client.get("/api/v1/makers/awa-farm")
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert data["maker_id"] == "awa-farm"
    assert data["name"] == "阿波ファーム"
    assert data["follower_count"] == 0
    assert data["products"] == []


@pytest.mark.asyncio
async def test_list_makers_only_listed(client, db):
    db.add(Maker(maker_id="m1", site_url="https://a.com", site_token="d", name="Listed", listing=True))
    db.add(Maker(maker_id="m2", site_url="https://b.com", site_token="d", name="Unlisted", listing=False))
    await db.commit()

    resp = await client.get("/api/v1/makers")
    data = resp.json()
    assert data["ok"] is True
    assert len(data["makers"]) == 1
    assert data["makers"][0]["name"] == "Listed"
