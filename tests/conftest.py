import os
import secrets

import pytest

# Isolate test configuration before importing the app.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = secrets.token_hex(32)

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import main
from app.database import get_db


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    monkeypatch.setattr(main, "engine", engine)

    main.app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(main.app) as test_client:
            yield test_client

    finally:
        main.app.dependency_overrides.pop(get_db, None)
        engine.dispose()


@pytest.fixture
def account_factory(client):

    def create_account(username="elias"):
        password = "StrongPassword123!"

        registration = client.post(
            "/auth/register",
            json={
                "username": username,
                "email": f"{username}@example.com",
                "password": password
            }
        )

        assert registration.status_code == 201

        login = client.post(
            "/auth/login",
            json={
                "username": username,
                "password": password
            }
        )

        assert login.status_code == 200

        token = login.json()["access_token"]

        headers = {
            "Authorization": f"Bearer {token}"
        }

        return registration.json(), headers

    return create_account