from __future__ import annotations

from app.core.security import create_access_token, decode_token, hash_password, verify_password


def test_password_hash_roundtrip():
    h = hash_password("hunter2hunter2")
    assert verify_password("hunter2hunter2", h)
    assert not verify_password("wrong", h)


def test_jwt_roundtrip():
    tok = create_access_token("user@example.com", extra={"role": "admin"})
    payload = decode_token(tok)
    assert payload["sub"] == "user@example.com"
    assert payload["role"] == "admin"


def test_invalid_token_rejected():
    import pytest

    with pytest.raises(ValueError):
        decode_token("not-a-token")
