from unittest.mock import patch

import pytest


@pytest.mark.asyncio
async def test_signin_invalid_provider(client):
    resp = await client.post("/api/v1/auth/signin", json={
        "provider": "facebook",
        "id_token": "dummy",
    })
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_signin_google(client):
    mock_claims = {
        "sub": "google_12345",
        "email": "test@example.com",
        "name": "Test User",
        "picture": None,
    }

    with patch("app.routes.auth.verify_google_token", return_value=mock_claims):
        resp = await client.post("/api/v1/auth/signin", json={
            "provider": "google",
            "id_token": "mock_token",
        })

    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert data["user"]["display_name"] == "Test User"
    assert data["user"]["is_new"] is True
    assert "session_token" in data


@pytest.mark.asyncio
async def test_signin_returns_existing_user(client):
    mock_claims = {
        "sub": "google_same",
        "email": "same@example.com",
        "name": "Same User",
        "picture": None,
    }

    with patch("app.routes.auth.verify_google_token", return_value=mock_claims):
        # First sign-in
        resp1 = await client.post("/api/v1/auth/signin", json={
            "provider": "google",
            "id_token": "mock_token",
        })
        assert resp1.json()["user"]["is_new"] is True

        # Second sign-in same user
        resp2 = await client.post("/api/v1/auth/signin", json={
            "provider": "google",
            "id_token": "mock_token",
        })
        assert resp2.json()["user"]["is_new"] is False
        assert resp2.json()["user"]["follower_id"] == resp1.json()["user"]["follower_id"]
