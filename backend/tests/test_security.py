import jwt
import pytest

from app.security import create_access_token, decode_access_token, hash_password, verify_password, new_refresh_token, refresh_token_digest


def test_password_hash_and_validation():
    encoded = hash_password("a secure passphrase")
    assert verify_password("a secure passphrase", encoded)
    assert not verify_password("wrong password", encoded)
    with pytest.raises(ValueError):
        hash_password("short")


def test_access_token_rejects_wrong_secret_and_type():
    secret = "x" * 32
    token = create_access_token(42, secret)
    assert decode_access_token(token, secret) == 42
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token, "y" * 32)
    refresh = jwt.encode({"sub": "42", "iat": 1, "exp": 4102444800, "type": "refresh"}, secret, algorithm="HS256")
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(refresh, secret)


def test_refresh_tokens_are_random_and_only_digests_are_stored():
    token, digest = new_refresh_token()
    other, _ = new_refresh_token()
    assert token != other
    assert digest == refresh_token_digest(token)
    assert token != digest
