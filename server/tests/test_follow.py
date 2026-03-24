from unittest.mock import patch

import pytest

from app.models.follower import Follower
from app.models.maker import Maker


def _mock_verify(token):
    """Mock JWT verification to return a test follower_id."""
    return "u_test123"


@pytest.fixture
async def setup_follow_data(db):
    """Create a test follower and maker."""
    follower = Follower(
        follower_id="u_test123",
        auth_provider="google",
        auth_sub="google_123",
        display_name="Test User",
    )
    maker = Maker(
        maker_id="test-maker",
        site_url="https://test.com",
        site_token="dummy",
        name="Test Maker",
        listing=True,
    )
    db.add(follower)
    db.add(maker)
    await db.commit()
    return follower, maker


@pytest.mark.asyncio
async def test_follow_and_unfollow(client, db, setup_follow_data):
    follower, maker = setup_follow_data
    headers = {"Authorization": "Bearer test_token"}

    with patch("app.middleware.auth.verify_session_token", _mock_verify):
        # Follow
        resp = await client.post("/api/v1/follow/test-maker", headers=headers)
        assert resp.status_code == 200
        assert resp.json()["ok"] is True

        # Check status
        resp = await client.get("/api/v1/follow/test-maker/status", headers=headers)
        assert resp.json()["following"] is True

        # List follows
        resp = await client.get("/api/v1/follow", headers=headers)
        assert "test-maker" in resp.json()["maker_ids"]

        # Unfollow
        resp = await client.delete("/api/v1/follow/test-maker", headers=headers)
        assert resp.status_code == 200
        assert resp.json()["ok"] is True

        # Verify unfollowed
        resp = await client.get("/api/v1/follow/test-maker/status", headers=headers)
        assert resp.json()["following"] is False


@pytest.mark.asyncio
async def test_follow_nonexistent_maker(client, db, setup_follow_data):
    headers = {"Authorization": "Bearer test_token"}

    with patch("app.middleware.auth.verify_session_token", _mock_verify):
        resp = await client.post("/api/v1/follow/nonexistent", headers=headers)
        assert resp.status_code == 404
