import pytest
from pydantic import ValidationError

from app.schemas import (
    UserCreate,
    TaskCreate,
    TaskUpdate
)


def test_valid_user():
    user = UserCreate(
        username="elias",
        email="elias@example.com",
        password="StrongPassword123"
    )

    assert user.username == "elias"


def test_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            username="elias",
            email="invalid-email",
            password="StrongPassword123"
        )


def test_short_username():
    with pytest.raises(ValidationError):
        UserCreate(
            username="ab",
            email="elias@example.com",
            password="StrongPassword123"
        )


def test_short_password():
    with pytest.raises(ValidationError):
        UserCreate(
            username="elias",
            email="elias@example.com",
            password="short"
        )


def test_invalid_username_characters():
    with pytest.raises(ValidationError):
        UserCreate(
            username="elias!",
            email="elias@example.com",
            password="StrongPassword123"
        )


def test_valid_task():
    task = TaskCreate(
        title="Study FastAPI"
    )

    assert task.title == "Study FastAPI"
    assert task.completed is False


def test_empty_task_title():
    with pytest.raises(ValidationError):
        TaskCreate(title="")


def test_whitespace_task_title():
    with pytest.raises(ValidationError):
        TaskCreate(title="   ")


def test_long_task_title():
    with pytest.raises(ValidationError):
        TaskCreate(title="a" * 201)


def test_task_update():
    task = TaskUpdate(
        title="Updated task",
        completed=True
    )

    assert task.completed is True


def test_update_requires_title():
    with pytest.raises(ValidationError):
        TaskUpdate(completed=True)