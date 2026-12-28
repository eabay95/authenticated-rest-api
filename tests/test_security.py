from datetime import timedelta

import jwt
import pytest

from jwt.exceptions import (
    InvalidTokenError,
    ExpiredSignatureError
)

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_hash_password():
    password = "StrongPassword123"
    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")


def test_verify_correct_password():
    password = "StrongPassword123"
    hashed = hash_password(password)

    assert verify_password(password, hashed)


def test_verify_incorrect_password():
    hashed = hash_password("StrongPassword123")

    assert not verify_password(
        "WrongPassword",
        hashed
    )


def test_unique_password_hashes():
    password = "StrongPassword123"

    assert hash_password(password) != hash_password(password)


def test_password_whitespace_preserved():
    password = " StrongPassword123 "
    hashed = hash_password(password)

    assert verify_password(password, hashed)
    assert not verify_password(password.strip(), hashed)


def test_create_access_token():
    token = create_access_token(user_id=1)

    assert isinstance(token, str)


def test_decode_access_token():
    token = create_access_token(user_id=42)

    assert decode_access_token(token) == 42


def test_expired_token():
    token = create_access_token(
        user_id=1,
        expires_delta=timedelta(seconds=-1)
    )

    with pytest.raises(ExpiredSignatureError):
        decode_access_token(token)


def test_invalid_token():
    with pytest.raises(InvalidTokenError):
        decode_access_token("invalid-token")


def test_invalid_signature():
    token = jwt.encode(
        {"sub": "1", "iat": 1700000000, "exp": 4102444800},
        "different-signing-key-for-testing-only",
        algorithm="HS256"
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


def test_invalid_user_id():
    token = create_access_token(user_id=-1)

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)