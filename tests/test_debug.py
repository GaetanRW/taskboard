"""Tests for the debug router after the Bandit triage (see docs/scan-triage.md)."""

import hashlib


def test_etag_returns_md5_cache_key(client):
    response = client.get("/debug/etag", params={"text": "hello"})
    assert response.status_code == 200
    assert response.json() == {"etag": hashlib.md5(b"hello").hexdigest()}


def test_debug_requires_api_key(anonymous_client):
    response = anonymous_client.get("/debug/etag", params={"text": "hello"})
    assert response.status_code == 401


def test_dangerous_debug_endpoints_are_removed(client):
    assert client.get("/debug/ping", params={"host": "example.com"}).status_code == 404
    assert client.get("/debug/calc", params={"expression": "1+1"}).status_code == 404
    assert client.get("/debug/admin", params={"token": "x"}).status_code == 404
